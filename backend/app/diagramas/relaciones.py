"""Relaciones de los diagramas según el tipo de cada elemento (Tabla 33).

No se necesita un grafo de dependencias entre clases: la relación entre dos
elementos se deduce de sus tipos (sección 4.4.5).
"""

from app.identificacion.modelos import Elemento, Resultado

Relacion = tuple[Elemento, Elemento, str]


def relaciones_contexto(resultado: Resultado) -> list[Relacion]:
    """Persona -> sistema (Usa); sistema -> externo saliente (Usa);
    externo entrante -> sistema (Envía datos a)."""
    sistema = next(e for e in resultado.elementos if e.tipo == "sistema")
    relaciones = [(p, sistema, "Usa") for p in resultado.elementos if p.tipo == "persona"]
    for externo in (e for e in resultado.elementos if e.tipo == "externo"):
        if externo.direccion == "entrante":
            relaciones.append((externo, sistema, "Envía datos a"))
        else:
            relaciones.append((sistema, externo, "Usa"))
    return relaciones


def relaciones_contenedor(resultado: Resultado) -> list[Relacion]:
    """Relaciones del diagrama de Contenedor de la Tabla 33."""
    contenedores = resultado.nivel(2)

    def por_regla(regla):
        """Contenedores que produjo una regla, por ejemplo R2-05."""
        return [c for c in contenedores if c.regla == regla]

    web = por_regla("R2-01")[0]
    clientes, bases, servidores = por_regla("R2-05"), por_regla("R2-02"), por_regla("R2-03")
    workers, planificadores = por_regla("R2-04"), por_regla("R2-07")
    colas = [s for s in servidores if any("QUEUE_CONNECTION" in ev.detalle for ev in s.evidencia)]

    relaciones = []
    for persona in (e for e in resultado.elementos if e.tipo == "persona"):
        relaciones += [(persona, destino, "Usa") for destino in (clientes or [web])]
    relaciones += [(cliente, web, "Llama a la API") for cliente in clientes]
    relaciones += [(origen, bd, "Lee y escribe") for origen in [web, *workers, *planificadores] for bd in bases]
    relaciones += [(origen, s, "Usa") for origen in [web, *workers] for s in servidores]
    relaciones += [(p, c, "Encola trabajos") for p in planificadores for c in colas]
    relaciones += [(web, s, "Usa") for s in por_regla("R2-06")]
    relaciones += [(origen, s, "Usa") for origen in [web, *workers, *planificadores] for s in por_regla("R2-08")]
    for externo in (e for e in resultado.elementos if e.tipo == "externo"):
        if externo.direccion == "entrante":
            relaciones.append((externo, web, "Envía datos a"))
        else:
            relaciones.append((web, externo, "Usa"))
    return relaciones
