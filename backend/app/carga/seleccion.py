"""Selección de los archivos analizables (RF-04).

Los archivos que se conservan son las fuentes del diccionario de datos
del análisis manual (Anexo C, Tabla C.2): composer.json, .env,
.env.example, package.json, la configuración de Vite, las clases PHP,
los archivos de config/*.php y las vistas Blade.
"""

from app.carga.modelos import ArchivoRecibido

ARCHIVOS_RAIZ = {"composer.json", "package.json", ".env", ".env.example"}
CARPETAS_EXCLUIDAS = {"vendor", "node_modules", "tests"}


def esta_en_carpeta_excluida(ruta: str) -> bool:
    """vendor y node_modules son dependencias y tests son pruebas, en
    cualquier nivel. storage y bootstrap/cache contienen archivos generados,
    como vistas compiladas, pero solo en la raíz del proyecto: una carpeta
    app/Services/Storage es código propio. No distingue mayúsculas."""
    minuscula = ruta.lower()
    partes = minuscula.split("/")[:-1]
    if any(p in CARPETAS_EXCLUIDAS for p in partes):
        return True
    return minuscula.startswith(("storage/", "bootstrap/cache/"))


def es_analizable(ruta: str) -> bool:
    """PHP en cualquier carpeta (incluye .blade.php, R1-06); los demás
    archivos de la Tabla C.2 solo en la raíz del proyecto."""
    if esta_en_carpeta_excluida(ruta):
        return False
    if ruta.lower().endswith(".php"):
        return True
    if "/" in ruta:
        return False
    return ruta in ARCHIVOS_RAIZ or ruta.startswith("vite.config.")


def seleccionar(archivos: list[ArchivoRecibido]) -> tuple[list[ArchivoRecibido], int]:
    """Devuelve los archivos analizables y la cantidad de descartados."""
    analizables = [a for a in archivos if es_analizable(a.ruta)]
    return analizables, len(archivos) - len(analizables)
