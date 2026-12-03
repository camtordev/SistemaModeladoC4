"""Muestra el resultado de las reglas para un proyecto de prueba."""

import json
import sys
from pathlib import Path

from app.config import RUTA_REGLAS
from app.identificacion.hechos import Hechos, cargar_reglas
from app.identificacion.servicio import identificar


def hechos_de(nombre: str) -> Hechos:
    datos = json.loads((Path(__file__).parent / f"{nombre}.json").read_text())
    p, t = datos["proyecto"], datos["textos"]
    return Hechos(
        p["nombre_carpeta"],
        p["composer"],
        p["entorno"],
        datos["analisis"]["archivos"],
        cargar_reglas(RUTA_REGLAS),
        t["package"],
        t["vite"],
        t["blade_config"],
    )


if __name__ == "__main__":
    for e in identificar(hechos_de(sys.argv[1])).elementos:
        print(
            e.nivel,
            e.etiqueta(),
            "|",
            e.tipo,
            e.direccion if e.tipo == "externo" else "",
            "|",
            ",".join(e.reglas),
            "|",
            "; ".join(ev.texto() for ev in e.evidencia[:2]),
        )
