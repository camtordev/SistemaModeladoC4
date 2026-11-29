"""Llamada del backend al analizador (paso 6 de la Tabla 30, 4.4.7)."""

import httpx

from app.carga.modelos import ProyectoCargado
from app.errores import ServicioNoDisponible


def analizar_codigo(proyecto: ProyectoCargado, url: str) -> dict:
    """Envía al analizador la carpeta temporal y los archivos PHP.

    Las vistas Blade no se envían: no contienen código PHP que deba
    interpretarse y el módulo de identificación las lee como texto (4.4.3).
    El analizador lee los archivos de la carpeta compartida, por lo que no
    se transmiten dos veces (4.4.1).
    """
    archivos_php = [r for r in proyecto.archivos if r.endswith(".php") and not r.endswith(".blade.php")]
    try:
        respuesta = httpx.post(
            f"{url}/analizar", json={"carpeta": str(proyecto.carpeta), "archivos": archivos_php}, timeout=600
        )
        respuesta.raise_for_status()
        return respuesta.json()
    except (httpx.HTTPError, ValueError) as error:
        raise ServicioNoDisponible(f"El analizador de código no respondió correctamente: {error}") from error
