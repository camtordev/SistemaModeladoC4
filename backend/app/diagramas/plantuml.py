"""Código PlantUML de los diagramas de Contexto y Contenedor (RF-12), con la
notación C4-PlantUML incluida en la biblioteca estándar de PlantUML."""

import re

from app.diagramas.relaciones import relaciones_contenedor, relaciones_contexto
from app.identificacion.modelos import Elemento, Resultado

LIMITE_EXTERNOS = 20
# R1-16 no define los tipos. Se agrupa por la clase de evidencia que produjo
# el sistema, que es lo único que el sistema conoce de cada uno.
TIPOS = [
    ("Sistemas que envían datos", lambda e: e.direccion == "entrante" or e.regla == "R1-14"),
    ("Correo y notificaciones", lambda e: e.regla in ("R1-05", "R1-09", "R1-13")),
    (
        "Integraciones declaradas en paquetes y configuración",
        lambda e: e.regla in ("R1-04", "R1-06", "R1-18", "R1-20", "R2-06"),
    ),
    ("Servicios que el código llama directamente", lambda e: True),
]
ENCABEZADO = [
    'AddElementTag("opcional", $borderStyle=DashedLine(), $legendText="Opcional: depende de la configuración")',
    "SHOW_PERSON_OUTLINE()",
]


def escapar(texto: str) -> str:
    """Las comillas dobles cerrarían el argumento de PlantUML."""
    return texto.replace('"', "'").replace("\n", " ")


def alias(elementos: list[Elemento]) -> dict[int, str]:
    """Identificador único y válido para cada elemento."""
    nombres = {}
    for i, e in enumerate(elementos):
        base = re.sub(r"[^A-Za-z0-9]", "_", e.nombre)[:30]
        nombres[id(e)] = f"{e.tipo[:3]}{i}_{base}"
    return nombres


def _externo(e: Elemento, ids: dict, sangria: str = "") -> str:
    """Línea System_Ext de un sistema externo; sus servicios van en la descripción (R1-12)."""
    etiqueta = e.nombre + (f" ({e.tecnologia})" if e.tecnologia else "")
    distintos = {n.lower() for n in e.servicios}
    descripcion = ", ".join(e.servicios) if len(distintos) > 1 else ""
    etiquetas = ', $tags="opcional"' if e.opcional else ""
    return f'{sangria}System_Ext({ids[id(e)]}, "{escapar(etiqueta)}", "{escapar(descripcion)}"{etiquetas})'


def agrupar_por_tipo(externos: list[Elemento], ids: dict) -> list[str]:
    """R1-16: con más de 20 sistemas externos, se dibujan agrupados por tipo.
    Cada grupo recibe una sola relación, que reemplaza a las de sus elementos
    (ids se actualiza con el grupo), y sus elementos se ordenan en filas de cuatro."""
    if len(externos) <= LIMITE_EXTERNOS:
        return [_externo(e, ids) for e in externos]
    lineas, pendientes = [], list(externos)
    for n, (titulo, condicion) in enumerate(TIPOS):
        grupo = [e for e in pendientes if condicion(e)]
        pendientes = [e for e in pendientes if e not in grupo]
        if grupo:
            lineas.append(f'Boundary(tipo{n}, "{titulo}") {{')
            lineas += [_externo(e, ids, "  ") for e in grupo]
            lineas += [f"  Lay_D({ids[id(a)]}, {ids[id(b)]})" for a, b in zip(grupo, grupo[4:])]
            lineas.append("}")
            for e in grupo:
                ids[("grupo", id(e))] = f"tipo{n}"
    return lineas


def _relaciones(relaciones, ids) -> list[str]:
    """Una línea Rel por relación; si un extremo está en un grupo (R1-16), la
    relación va al grupo y se escribe una sola vez."""
    lineas = []
    for a, b, descripcion in relaciones:
        origen, destino = ids.get(("grupo", id(a)), ids[id(a)]), ids.get(("grupo", id(b)), ids[id(b)])
        linea = f'Rel({origen}, {destino}, "{descripcion}")'
        if linea not in lineas:
            lineas.append(linea)
    return lineas


def generar_contexto(resultado: Resultado) -> str:
    """Diagrama de Contexto: personas, sistema en estudio y sistemas externos."""
    elementos = resultado.nivel(1)
    ids = alias(elementos)
    sistema = next(e for e in elementos if e.tipo == "sistema")
    lineas = [
        "@startuml",
        "!include <C4/C4_Context>",
        *ENCABEZADO,
        f"title Diagrama de Contexto: {escapar(sistema.nombre)}",
    ]
    lineas += [f'Person({ids[id(p)]}, "{escapar(p.nombre)}")' for p in elementos if p.tipo == "persona"]
    lineas.append(f'System({ids[id(sistema)]}, "{escapar(sistema.nombre)}")')
    lineas += agrupar_por_tipo([e for e in elementos if e.tipo == "externo"], ids)
    lineas += _relaciones(relaciones_contexto(resultado), ids)
    return "\n".join([*lineas, "SHOW_LEGEND()", "@enduml"]) + "\n"


def generar_contenedor(resultado: Resultado) -> str:
    """Diagrama de Contenedor: los contenedores dentro del límite del sistema."""
    elementos = resultado.elementos
    ids = alias(elementos)
    sistema = next(e for e in elementos if e.tipo == "sistema")
    lineas = [
        "@startuml",
        "!include <C4/C4_Container>",
        *ENCABEZADO,
        f"title Diagrama de Contenedor: {escapar(sistema.nombre)}",
    ]
    lineas += [f'Person({ids[id(p)]}, "{escapar(p.nombre)}")' for p in elementos if p.tipo == "persona"]
    lineas.append(f'System_Boundary(limite, "{escapar(sistema.nombre)}") {{')
    for c in resultado.nivel(2):
        macro = "ContainerDb" if c.regla == "R2-02" else "Container"
        nombre = c.nombre + (f": {c.variante}" if c.variante else "")
        lineas.append(f'  {macro}({ids[id(c)]}, "{escapar(nombre)}", "{escapar(c.tecnologia or "")}")')
    lineas.append("}")
    lineas += agrupar_por_tipo([e for e in elementos if e.tipo == "externo"], ids)
    lineas += _relaciones(relaciones_contenedor(resultado), ids)
    return "\n".join([*lineas, "SHOW_LEGEND()", "@enduml"]) + "\n"
