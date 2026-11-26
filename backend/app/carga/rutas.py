"""Rutas de los archivos recibidos (RF-01)."""

from app.carga.modelos import ArchivoRecibido


def quitar_carpeta_raiz(archivos: list[ArchivoRecibido]) -> tuple[str, list[ArchivoRecibido]]:
    """Quita el primer segmento común de las rutas.

    Al cargar una carpeta, el navegador envía cada ruta como
    "proyecto/app/...". Sin quitar ese segmento no se encontraría
    composer.json en la raíz. Devuelve el nombre de la carpeta (R1-01)
    y los archivos con la ruta ya corregida.
    """
    rutas = [a.ruta.replace("\\", "/") for a in archivos]
    primeros = {r.split("/", 1)[0] for r in rutas}
    if len(primeros) != 1 or any("/" not in r for r in rutas):
        return "", [ArchivoRecibido(r, a.contenido) for r, a in zip(rutas, archivos)]
    raiz = primeros.pop()
    return raiz, [ArchivoRecibido(r.split("/", 1)[1], a.contenido) for r, a in zip(rutas, archivos)]


def es_ruta_segura(ruta: str) -> bool:
    """Rechaza rutas que podrían escribir fuera de la carpeta temporal.

    No es parte del análisis manual: protege la carpeta temporal (RNF-07).
    """
    ruta = ruta.replace("\\", "/")
    unidad = len(ruta) > 1 and ruta[0].isalpha() and ruta[1] == ":" and ruta[2:3] in ("", "/")
    if not ruta or ruta.startswith("/") or unidad:
        return False
    return all(parte not in ("", ".", "..") for parte in ruta.split("/"))
