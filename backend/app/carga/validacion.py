"""Validaciones del proyecto (RF-01 y RF-02), antes de guardar archivos."""

from app.carga.modelos import ArchivoRecibido, ProyectoRechazado

EXTENSIONES_COMPRIMIDAS = (".zip", ".rar", ".7z", ".tar", ".gz", ".tgz", ".bz2", ".xz")


def rechazar_comprimidos(archivos: list[ArchivoRecibido]) -> None:
    """RF-01: el proyecto se carga como carpeta. Un archivo comprimido
    enviado solo, sin carpeta, se rechaza."""
    for archivo in archivos:
        ruta = archivo.ruta.replace("\\", "/")
        if "/" not in ruta and ruta.lower().endswith(EXTENSIONES_COMPRIMIDAS):
            raise ProyectoRechazado(
                f"Se recibió el archivo comprimido {ruta}. Cargue la carpeta del proyecto sin comprimir."
            )


def validar_contiene_php(analizables: list[ArchivoRecibido]) -> None:
    """RF-02: sin archivos PHP no hay nada que analizar."""
    if not any(a.ruta.lower().endswith(".php") for a in analizables):
        raise ProyectoRechazado("La carpeta no contiene archivos PHP.")


def validar_tamano(analizables: list[ArchivoRecibido], maximo: int) -> None:
    """RF-02: los archivos analizables no superan el máximo (50 MB)."""
    total = sum(len(a.contenido) for a in analizables)
    if total > maximo:
        mb = maximo // (1024 * 1024)
        raise ProyectoRechazado(
            f"Los archivos analizables ocupan {total / (1024 * 1024):.1f} MB y el máximo es {mb} MB."
        )
