"""Orden de la carga (pasos 2 a 5 de la Tabla 30)."""

from app.carga import entorno, seleccion, temporal, validacion, versiones
from app.carga.modelos import ArchivoRecibido, ProyectoCargado, ProyectoRechazado
from app.carga.rutas import es_ruta_segura, quitar_carpeta_raiz
from app.config import Configuracion

ARCHIVOS_ENTORNO = (".env", ".env.example")


def cargar_proyecto(recibidos: list[ArchivoRecibido], config: Configuracion) -> ProyectoCargado:
    """Valida el proyecto y guarda sus archivos analizables.

    El orden importa: todo se valida antes de escribir en disco (RF-02), y
    .env y .env.example se leen en memoria y no se guardan (RNF-07).
    Si algo falla después de crear la carpeta, la carpeta se elimina.
    """
    validacion.rechazar_comprimidos(recibidos)
    nombre, archivos = quitar_carpeta_raiz(recibidos)
    inseguras = [a.ruta for a in archivos if not es_ruta_segura(a.ruta)]
    if inseguras:
        raise ProyectoRechazado(f"Ruta de archivo no permitida: {inseguras[0]}")
    analizables, descartados = seleccion.seleccionar(archivos)
    validacion.validar_contiene_php(analizables)
    validacion.validar_tamano(analizables, config.tamano_maximo)

    composer, advertencias = versiones.leer_composer(analizables)
    laravel, php, avisos = versiones.verificar_versiones(composer)
    textos = {a.ruta: a.contenido.decode("utf-8", "replace") for a in analizables if a.ruta in ARCHIVOS_ENTORNO}
    variables = entorno.combinar_entorno(
        entorno.leer_claves(textos.get(".env", ""), config.claves),
        entorno.leer_claves(textos.get(".env.example", ""), config.claves),
    )

    carpeta = temporal.crear_carpeta(config.carpeta_temporal)
    try:
        guardados = []
        for archivo in analizables:
            if archivo.ruta not in ARCHIVOS_ENTORNO:
                temporal.guardar_archivo(carpeta, archivo.ruta, archivo.contenido)
                guardados.append(archivo.ruta)
    except Exception:
        temporal.eliminar_carpeta(carpeta)
        raise
    return ProyectoCargado(
        nombre_carpeta=nombre,
        carpeta=carpeta,
        archivos=guardados,
        composer=composer,
        version_laravel=laravel,
        version_php=php,
        entorno=variables,
        advertencias=advertencias + avisos,
        descartados=descartados,
    )
