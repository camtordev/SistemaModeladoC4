"""Carpeta temporal compartida con el analizador (4.4.1, RNF-07)."""

import shutil
import uuid
from pathlib import Path

from app.carga.rutas import es_ruta_segura


def crear_carpeta(base: Path) -> Path:
    """Crea una carpeta con nombre único para el análisis."""
    carpeta = base / uuid.uuid4().hex
    carpeta.mkdir(parents=True)
    return carpeta


def guardar_archivo(carpeta: Path, ruta: str, contenido: bytes) -> None:
    """Escribe un archivo dentro de la carpeta, nunca fuera de ella."""
    if not es_ruta_segura(ruta):
        raise ValueError(f"Ruta no permitida: {ruta}")
    destino = (carpeta / ruta).resolve()
    if not destino.is_relative_to(carpeta.resolve()):
        raise ValueError(f"Ruta no permitida: {ruta}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(contenido)


def eliminar_carpeta(carpeta: Path) -> None:
    """RNF-07: borra la carpeta y su contenido; no falla si ya no existe."""
    shutil.rmtree(carpeta, ignore_errors=True)
