"""Ajustes sobre los sistemas externos identificados (R1-11, R1-12)."""

import re

from app.identificacion.modelos import Elemento


def _normalizar(nombre: str) -> str:
    """Nombre en minúsculas y sin signos, para comparar proveedores (R1-12)."""
    return re.sub(r"[^a-z0-9]", "", nombre.lower())


def _palabra(nombre: str) -> str:
    """Primera palabra del nombre en minúsculas (R1-12)."""
    return next((p for p in re.split(r"[^a-z0-9]+", nombre.lower()) if p), "")


def _mismo_proveedor(a: Elemento, b: Elemento, genericas: list[str]) -> bool:
    """R1-12: misma primera palabra no genérica, o el nombre completo de uno,
    con al menos cuatro letras, es el comienzo del nombre del otro (versión 5)."""
    pa, pb = _palabra(a.nombre), _palabra(b.nombre)
    if pa and pa == pb and pa not in genericas:
        return True
    na, nb = _normalizar(a.nombre), _normalizar(b.nombre)
    corto, largo = sorted((na, nb), key=len)
    return len(corto) >= 4 and largo.startswith(corto) and _palabra(a.nombre) not in genericas


def _nombre_comun(grupo: list[Elemento]) -> str:
    """El nombre del proveedor: el nombre más corto que es el comienzo de
    todos los demás; si no hay, la primera palabra común."""
    nombres = sorted((e.nombre for e in grupo), key=lambda n: len(_normalizar(n)))
    for nombre in nombres:
        if all(_normalizar(e.nombre).startswith(_normalizar(nombre)) for e in grupo):
            return nombre
    palabra = _palabra(grupo[0].nombre)
    original = re.match(rf"\W*({palabra})", grupo[0].nombre, re.IGNORECASE)
    return original.group(1) if original else palabra


def r1_12_mismo_proveedor(externos: list[Elemento], genericas: list[str]) -> list[Elemento]:
    """R1-12: los sistemas del mismo proveedor se integran en uno solo; los
    servicios integrados se listan en su descripción."""
    grupos: list[list[Elemento]] = []
    for elemento in externos:
        relacionados = [g for g in grupos if any(_mismo_proveedor(elemento, e, genericas) for e in g)]
        nuevo = [elemento] + [e for g in relacionados for e in g]
        grupos = [g for g in grupos if g not in relacionados] + [nuevo]
    resultado = []
    for grupo in grupos:
        if len(grupo) == 1:
            resultado.append(grupo[0])
            continue
        grupo.sort(key=lambda e: externos.index(e))
        base = grupo[0]
        reglas = list(dict.fromkeys(r for e in grupo for r in e.reglas)) + ["R1-12"]
        nombres = {e.nombre for e in grupo}
        resultado.append(
            Elemento(
                1,
                "externo",
                _nombre_comun(grupo),
                base.regla,
                [ev for e in grupo for ev in e.evidencia],
                tecnologia=base.tecnologia,
                direccion=base.direccion,
                resuelto=any(e.resuelto for e in grupo),
                reglas=reglas if len(nombres) > 1 or len({tuple(e.reglas) for e in grupo}) > 1 else reglas[:-1],
                servicios=sorted(nombres) if len(nombres) > 1 else [],
            )
        )
    return resultado


def r1_11_opcionales(externos: list[Elemento]) -> None:
    """R1-11: los sistemas externos que no salen de un valor resuelto con R0
    son opcionales. La aplicación cliente de la API (R1-03) es parte de las
    rutas del propio proyecto, por lo que no se marca."""
    for elemento in externos:
        elemento.opcional = not elemento.resuelto and "R1-03" not in elemento.reglas
