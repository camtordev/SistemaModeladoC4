"""Datos que produce el módulo de carga (contrato C1 -> C2 y C3)."""

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ArchivoRecibido:
    """Un archivo enviado desde el navegador: su ruta relativa y su contenido."""

    ruta: str
    contenido: bytes


@dataclass
class ProyectoCargado:
    """Proyecto validado y guardado en la carpeta temporal.

    nombre_carpeta: nombre de la carpeta cargada, último recurso de R1-01.
    composer: contenido de composer.json (R1-01, R1-04, R2-01).
    entorno: claves de la Tabla C.3 leídas de .env y .env.example (R0).
    """

    nombre_carpeta: str
    carpeta: Path
    archivos: list[str]
    composer: dict
    version_laravel: str | None
    version_php: str | None
    entorno: dict
    advertencias: list[str] = field(default_factory=list)
    descartados: int = 0


class ProyectoRechazado(Exception):
    """El proyecto no cumple RF-01 o RF-02; el mensaje explica el motivo."""
