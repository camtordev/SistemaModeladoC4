"""Servicios web del historial, las versiones y las descargas (Tabla 35)."""

from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.historial import repositorio
from app.historial.conexion import obtener_sesion
from app.historial.edicion import editar_diagrama

router = APIRouter()
Tipo = Literal["contexto", "contenedor"]


class CodigoEditado(BaseModel):
    """Cuerpo de POST .../versiones: el código PlantUML editado (RF-16)."""

    codigo: str


def _version(v) -> dict:
    """Una versión de diagrama en el formato de la Tabla 35 (RF-18)."""
    return {"numero": v.numero, "origen": v.origen, "fecha": v.fecha.isoformat(), "codigo": v.codigo, "svg": v.svg}


@router.get("/analisis")
def listar(request: Request) -> list[dict]:
    """RF-19: historial de análisis."""
    with obtener_sesion(request.app.state.motor) as sesion:
        return [
            {
                "id": a.id,
                "nombre_proyecto": a.nombre_proyecto,
                "fecha": a.fecha.isoformat(),
                "version_laravel": a.version_laravel,
                "elementos": len(a.elementos),
            }
            for a in repositorio.listar_analisis(sesion)
        ]


@router.get("/analisis/{analisis_id}")
def detalle(analisis_id: int, request: Request) -> dict:
    """RF-11, RF-13 y RF-14: resumen, elementos con su evidencia y la última
    versión de cada diagrama."""
    with obtener_sesion(request.app.state.motor) as sesion:
        a = repositorio.obtener_analisis(sesion, analisis_id)
        if a is None:
            raise HTTPException(404, "Análisis no encontrado.")
        return {
            "id": a.id,
            "nombre_proyecto": a.nombre_proyecto,
            "fecha": a.fecha.isoformat(),
            "version_laravel": a.version_laravel,
            "version_php": a.version_php,
            "archivos_analizados": a.archivos_analizados,
            "version_reglas": a.version_reglas,
            "advertencias": a.advertencias,
            "no_analizables": a.no_analizables,
            "elementos": [
                {
                    c: getattr(e, c)
                    for c in (
                        "nivel",
                        "tipo",
                        "nombre",
                        "tecnologia",
                        "variante",
                        "servicios",
                        "opcional",
                        "direccion",
                        "regla",
                        "evidencia",
                    )
                }
                for e in a.elementos
            ],
            "diagramas": {d.tipo: _version(d.versiones[-1]) for d in a.diagramas},
        }


@router.get("/analisis/{analisis_id}/diagramas/{tipo}/versiones")
def versiones(analisis_id: int, tipo: Tipo, request: Request) -> list[dict]:
    """RF-18: versiones de un diagrama."""
    with obtener_sesion(request.app.state.motor) as sesion:
        lista = repositorio.listar_versiones(sesion, analisis_id, tipo)
        if lista is None:
            raise HTTPException(404, "Diagrama no encontrado.")
        return [_version(v) for v in lista]


@router.post("/analisis/{analisis_id}/diagramas/{tipo}/versiones")
def nueva_version(analisis_id: int, tipo: Tipo, cuerpo: CodigoEditado, request: Request):
    """RF-16 y RF-17: guarda el código editado si es válido; si no, devuelve
    el error y conserva la versión anterior."""
    with obtener_sesion(request.app.state.motor) as sesion:
        if repositorio.listar_versiones(sesion, analisis_id, tipo) is None:
            raise HTTPException(404, "Diagrama no encontrado.")
        conversion, numero = editar_diagrama(
            sesion, analisis_id, tipo, cuerpo.codigo, request.app.state.config.url_generador
        )
    if conversion.error:
        return JSONResponse(status_code=422, content={"error": conversion.error, "linea": conversion.linea})
    return JSONResponse(status_code=201, content={"numero": numero, "svg": conversion.svg})


def _descarga(analisis_id: int, tipo: str, numero: int, request: Request, campo: str, tipo_mime: str) -> Response:
    """Entrega el SVG o el código PlantUML de una versión como archivo (RF-15)."""
    with obtener_sesion(request.app.state.motor) as sesion:
        version = repositorio.obtener_version(sesion, analisis_id, tipo, numero)
        if version is None:
            raise HTTPException(404, "Versión no encontrada.")
        contenido = getattr(version, campo)
    extension = "svg" if campo == "svg" else "puml"
    return Response(
        contenido,
        media_type=tipo_mime,
        headers={"Content-Disposition": f'attachment; filename="{tipo}-{analisis_id}-v{numero}.{extension}"'},
    )


@router.get("/analisis/{analisis_id}/diagramas/{tipo}/versiones/{numero}/svg")
def descargar_svg(analisis_id: int, tipo: Tipo, numero: int, request: Request) -> Response:
    """RF-15: descarga del diagrama en SVG."""
    return _descarga(analisis_id, tipo, numero, request, "svg", "image/svg+xml")


@router.get("/analisis/{analisis_id}/diagramas/{tipo}/versiones/{numero}/puml")
def descargar_puml(analisis_id: int, tipo: Tipo, numero: int, request: Request) -> Response:
    """RF-15: descarga del código PlantUML."""
    return _descarga(analisis_id, tipo, numero, request, "codigo", "text/plain; charset=utf-8")
