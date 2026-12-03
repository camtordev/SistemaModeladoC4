"""Genera, una sola vez, los datos de entrada de las pruebas de C3.

Carga cada proyecto con el módulo de carga (C1), lo analiza con el
analizador (C2) y guarda el resultado en pruebas/proyectos/<nombre>.json.
Así las pruebas de identificación no necesitan los repositorios.

Uso: python -m pruebas.proyectos.generar <carpeta del proyecto> <nombre> [url del analizador]
"""

import json
import sys
from dataclasses import asdict
from pathlib import Path

from app.carga.modelos import ArchivoRecibido
from app.carga.seleccion import es_analizable
from app.carga.servicio import cargar_proyecto
from app.carga.temporal import eliminar_carpeta
from app.codigo.cliente import analizar_codigo
from app.config import Configuracion
from app.identificacion.hechos import leer_textos

DESTINO = Path(__file__).parent


def generar(carpeta: Path, nombre: str, url: str, temporal: Path) -> Path:
    archivos = []
    for ruta in sorted(carpeta.rglob("*")):
        relativa = ruta.relative_to(carpeta).as_posix()
        if ruta.is_file() and not relativa.startswith(".git/") and es_analizable(relativa):
            archivos.append(ArchivoRecibido(f"{carpeta.name}/{relativa}", ruta.read_bytes()))
    proyecto = cargar_proyecto(archivos, Configuracion(carpeta_temporal=temporal))
    try:
        analisis = analizar_codigo(proyecto, url)
        textos = leer_textos(proyecto.carpeta, proyecto.archivos)
    finally:
        eliminar_carpeta(proyecto.carpeta)
    datos = asdict(proyecto) | {"carpeta": ""}
    salida = DESTINO / f"{nombre}.json"
    salida.write_text(json.dumps({"proyecto": datos, "analisis": analisis, "textos": textos}, ensure_ascii=False))
    return salida


if __name__ == "__main__":
    url = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:8081"
    print(generar(Path(sys.argv[1]), sys.argv[2], url, Path("/tmp/pruebas-c4")))
