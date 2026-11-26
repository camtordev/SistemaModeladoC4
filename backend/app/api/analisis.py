"""Servicio POST /analisis (Tabla 35)."""

from fastapi import APIRouter, FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from app.carga.modelos import ArchivoRecibido, ProyectoRechazado
from app.carga.rutas import quitar_carpeta_raiz
from app.carga.seleccion import es_analizable
from app.carga.servicio import cargar_proyecto
from app.carga.temporal import eliminar_carpeta
from app.codigo.cliente import analizar_codigo
from app.config import RUTA_REGLAS, Configuracion
from app.diagramas.generador import convertir_svg
from app.diagramas.plantuml import generar_contenedor, generar_contexto
from app.historial.conexion import obtener_sesion
from app.historial.repositorio import guardar_analisis
from app.identificacion.hechos import cargar_reglas, construir_hechos, leer_textos
from app.identificacion.servicio import identificar

router = APIRouter()


async def _leer_analizables(subidos: list[UploadFile]) -> list[ArchivoRecibido]:
    """Lee solo el contenido de los archivos analizables (RF-04).

    Los demás se registran con su ruta y sin contenido, de modo que se cuentan
    como descartados sin cargarlos en memoria. Con la interfaz no ocurre, porque
    filtra antes de enviar, pero la API puede recibir cualquier carpeta."""
    nombres = [ArchivoRecibido(f.filename or "", b"") for f in subidos]
    _, sin_raiz = quitar_carpeta_raiz(nombres)
    recibidos = []
    for archivo, interno in zip(subidos, sin_raiz):
        contenido = await archivo.read() if es_analizable(interno.ruta) else b""
        recibidos.append(ArchivoRecibido(archivo.filename or "", contenido))
    return recibidos


@router.post("/analisis")
async def crear_analisis(request: Request) -> dict:
    """Recibe los archivos de la carpeta (campo "archivos") y los carga.

    El formulario se lee con un límite propio de archivos (4.4.2). El resto del
    análisis es bloqueante (analizador, PlantUML, base de datos), por lo que se
    ejecuta en otro hilo y el servidor sigue atendiendo otras solicitudes."""
    config: Configuracion = request.app.state.config
    formulario = await request.form(max_files=config.maximo_archivos)
    subidos = [f for f in formulario.getlist("archivos") if isinstance(f, UploadFile)]
    recibidos = await _leer_analizables(subidos)
    return await run_in_threadpool(_analizar, request.app, recibidos)


def _analizar(app: FastAPI, recibidos: list[ArchivoRecibido]) -> dict:
    """Pasos 2 a 9 de la Tabla 30. La carpeta temporal se elimina al terminar,
    haya error o no (RNF-07)."""
    config: Configuracion = app.state.config
    try:
        proyecto = cargar_proyecto(recibidos, config)
    except ProyectoRechazado as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    try:
        analisis = analizar_codigo(proyecto, config.url_analizador)
        hechos = construir_hechos(
            proyecto, analisis, leer_textos(proyecto.carpeta, proyecto.archivos), cargar_reglas(RUTA_REGLAS)
        )
        resultado = identificar(hechos)
        diagramas = {}
        for tipo, generar in (("contexto", generar_contexto), ("contenedor", generar_contenedor)):
            codigo = generar(resultado)
            conversion = convertir_svg(codigo, config.url_generador)
            if conversion.error:
                raise HTTPException(500, f"El diagrama de {tipo} generado no es válido: {conversion.error}")
            diagramas[tipo] = {"puml": codigo, "svg": conversion.svg}
        resumen = {
            "nombre_proyecto": resultado.elementos[0].nombre,
            "version_laravel": proyecto.version_laravel,
            "version_php": proyecto.version_php,
            "archivos_analizados": len(proyecto.archivos),
            "advertencias": proyecto.advertencias,
            "no_analizables": analisis.get("no_analizables", []),
        }
        with obtener_sesion(app.state.motor) as sesion:
            analisis_id = guardar_analisis(sesion, resumen, resultado, diagramas)
        return {"id": analisis_id, **resumen, "archivos_descartados": proyecto.descartados}
    finally:
        eliminar_carpeta(proyecto.carpeta)
