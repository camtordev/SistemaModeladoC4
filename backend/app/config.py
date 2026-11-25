"""Límites y rutas del sistema."""

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

RUTA_REGLAS = Path(__file__).resolve().parent.parent / "reglas" / "reglas.json"


@dataclass(frozen=True)
class Configuracion:
    """Valores fijos del sistema.

    - url_analizador y url_generador: direcciones del analizador y del
      servidor de PlantUML (4.4.7); url_base_datos, la de PostgreSQL (C5).
    - tamano_maximo: 50 MB de archivos analizables (RF-02).
    - maximo_archivos: límite propio del formulario, porque Starlette acepta
      1000 archivos por defecto y un proyecto como Coolify los supera (4.4.2).
    - claves: claves del entorno que se leen y sus nombres anteriores
      (Anexo C, Tabla C.3), tomadas del archivo de reglas (RNF-11).
    """

    carpeta_temporal: Path = field(
        default_factory=lambda: Path(os.environ.get("CARPETA_TEMPORAL", "/tmp/modelador-c4"))
    )
    url_analizador: str = field(default_factory=lambda: os.environ.get("URL_ANALIZADOR", "http://analizador:8080"))
    url_generador: str = field(default_factory=lambda: os.environ.get("URL_GENERADOR", "http://generador:8080"))
    url_base_datos: str = field(
        default_factory=lambda: os.environ.get(
            "URL_BASE_DATOS", "postgresql+psycopg://modelador:modelador@base_de_datos:5432/modelador"
        )
    )
    tamano_maximo: int = 50 * 1024 * 1024
    maximo_archivos: int = 20000
    claves: dict = field(default_factory=lambda: json.loads(RUTA_REGLAS.read_text(encoding="utf-8"))["claves"])
