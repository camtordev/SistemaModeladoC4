"""Conversión del código PlantUML en SVG con el servidor de PlantUML (4.4.7)."""

from dataclasses import dataclass

import httpx

from app.errores import ServicioNoDisponible


@dataclass
class Conversion:
    """SVG generado o, si el código tiene errores, el mensaje y su línea (RF-17)."""

    svg: str | None
    error: str | None = None
    linea: int | None = None


def convertir_svg(codigo: str, url: str) -> Conversion:
    """Envía el código a POST /svg. Con un error de sintaxis, el servidor
    responde 400 y lo describe en las cabeceras X-PlantUML-Diagram-Error y
    X-PlantUML-Diagram-Error-Line (DiagramResponse.java, plantuml-server)."""
    try:
        respuesta = httpx.post(
            f"{url}/svg",
            content=codigo.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
            timeout=120,
        )
        error = respuesta.headers.get("X-PlantUML-Diagram-Error")
        if error:
            linea = respuesta.headers.get("X-PlantUML-Diagram-Error-Line")
            return Conversion(None, error, int(linea) if linea and linea.isdigit() else None)
        respuesta.raise_for_status()
    except httpx.HTTPError as error:
        raise ServicioNoDisponible(f"El servidor de PlantUML no respondió correctamente: {error}") from error
    return Conversion(respuesta.text)
