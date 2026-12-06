"""Edición del código PlantUML de un diagrama (RF-16, RF-17)."""

from sqlalchemy.orm import Session

from app.diagramas.generador import Conversion, convertir_svg
from app.historial.repositorio import guardar_version


def editar_diagrama(
    sesion: Session, analisis_id: int, tipo: str, codigo: str, url_generador: str
) -> tuple[Conversion, int | None]:
    """Vuelve a generar el diagrama desde el código editado. Si el código
    tiene errores, informa el error y no guarda nada, de modo que se conserva
    la versión anterior (RF-17). Si es válido, guarda una nueva versión."""
    conversion = convertir_svg(codigo, url_generador)
    if conversion.error:
        return conversion, None
    return conversion, guardar_version(sesion, analisis_id, tipo, codigo, conversion.svg).numero
