"""Versiones declaradas en composer.json (RF-03).

El sistema analiza Laravel 12 con la sintaxis de PHP 8.4 (RNF-03). Si el
proyecto declara otra cosa, se analiza igual y se registra una advertencia.
"""

import json
import re

from app.carga.modelos import ArchivoRecibido

OPERADOR = re.compile(r"^(\^|~|>=|<=|>|<|==|=|!=)?\s*v?(\d+)(?:\.(\d+|\*))?(?:\.(\d+|\*))?")

# Versiones que se prueban contra la restricción: cualquier 12.x de Laravel
# y cualquier 8.4.x de PHP.
CANDIDATOS_LARAVEL = [(12, m, p) for m in range(100) for p in (0, 99)]
CANDIDATOS_PHP = [(8, 4, p) for p in range(100)]


def leer_composer(archivos: list[ArchivoRecibido]) -> tuple[dict, list[str]]:
    """Devuelve el contenido de composer.json de la raíz y las advertencias."""
    for archivo in archivos:
        if archivo.ruta == "composer.json":
            try:
                return json.loads(archivo.contenido.decode("utf-8")), []
            except (ValueError, UnicodeDecodeError):
                return {}, ["composer.json no se pudo leer: no es un JSON válido."]
    return {}, ["No se encontró composer.json en la raíz del proyecto."]


def cumple_condicion(condicion: str, version: tuple) -> bool | None:
    """Evalúa una condición de Composer (^12.0, ~8.2, >=8.2, 12.*, 12.1.0).
    Devuelve None si la condición tiene una forma que no se reconoce."""
    if condicion in ("*", ""):
        return True
    m = OPERADOR.match(condicion)
    if not m:
        return None
    op, mayor, menor, parche = m.group(1) or "=", int(m.group(2)), m.group(3), m.group(4)
    if menor == "*" or (op == "=" and menor is None):
        return version[0] == mayor and (menor in (None, "*") or version[1] == int(menor))
    base = (mayor, int(menor or 0), int(parche) if parche not in (None, "*") else 0)
    if op == "^":
        tope = (mayor + 1, 0, 0) if mayor > 0 else (0, base[1] + 1, 0)
        return base <= version < tope
    if op == "~":
        tope = (mayor + 1, 0, 0) if menor is None or parche is None else (mayor, base[1] + 1, 0)
        return base <= version < tope
    comparar = {
        ">=": version >= base,
        "<=": version <= base,
        ">": version > base,
        "<": version < base,
        "!=": version != base,
        "=": version == base,
        "==": version == base,
    }
    return comparar[op]


def restriccion_admite(restriccion: str, candidatos: list[tuple]) -> bool | None:
    """Una restricción admite la versión si algún candidato cumple todas las
    condiciones de alguna alternativa (separadas por | o ||). None si no se
    pudo interpretar."""
    desconocida = False
    mencionadas = [tuple(int(n or 0) for n in m) for m in re.findall(r"(\d+)\.(\d+)(?:\.(\d+))?", restriccion)]
    candidatos = candidatos + [v for v in mencionadas if any(v[:2] == c[:2] for c in candidatos)]
    for alternativa in re.split(r"\s*\|\|?\s*", restriccion.strip()):
        condiciones = [c for c in re.split(r"[\s,]+", alternativa) if c]
        for candidato in candidatos:
            resultados = [cumple_condicion(c, candidato) for c in condiciones]
            if None in resultados:
                desconocida = True
                break
            if all(resultados):
                return True
    return None if desconocida else False


def verificar_versiones(composer: dict) -> tuple[str | None, str | None, list[str]]:
    """Devuelve las versiones declaradas de Laravel y de PHP y las advertencias."""
    requeridos = composer.get("require", {}) if isinstance(composer, dict) else {}
    laravel, php = requeridos.get("laravel/framework"), requeridos.get("php")
    advertencias = []
    for nombre, valor, candidatos, objetivo in (
        ("Laravel", laravel, CANDIDATOS_LARAVEL, "Laravel 12"),
        ("PHP", php, CANDIDATOS_PHP, "PHP 8.4"),
    ):
        if valor is None:
            advertencias.append(f"composer.json no declara la versión de {nombre}.")
            continue
        admite = restriccion_admite(valor, candidatos)
        if admite is None:
            advertencias.append(f"No se pudo determinar si la versión de {nombre} ({valor}) admite {objetivo}.")
        elif not admite:
            advertencias.append(
                f"El proyecto declara {nombre} {valor}, que no admite {objetivo}; se analiza igualmente."
            )
    return laravel, php, advertencias
