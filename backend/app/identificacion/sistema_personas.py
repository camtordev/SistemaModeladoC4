"""Sistema en estudio, personas y clientes de la API (R1-01 a R1-03)."""

import re

from app.identificacion.configuracion import r0_valor
from app.identificacion.hechos import Hechos
from app.identificacion.modelos import Elemento, Evidencia


def r1_01_sistema(hechos: Hechos) -> Elemento:
    """R1-01: name de composer.json; si es laravel/laravel, APP_NAME resuelto
    con R0 si no es Laravel; si no, el nombre de la carpeta cargada."""
    nombre = hechos.composer.get("name") if isinstance(hechos.composer, dict) else None
    if nombre and nombre != "laravel/laravel":
        return Elemento(1, "sistema", nombre, "R1-01", [Evidencia("composer.json", None, "name")])
    app_name, evidencia = r0_valor(hechos, "APP_NAME")
    if app_name and app_name != "Laravel":
        return Elemento(1, "sistema", app_name, "R1-01", [evidencia])
    return Elemento(1, "sistema", hechos.nombre_carpeta or "Proyecto", "R1-01", [Evidencia("carpeta cargada")])


def grupos_de_rutas(hechos: Hechos) -> list[dict]:
    """Grupos con su middleware efectivo (propio y heredado). Un archivo
    registrado con web: o api: en withRouting forma un grupo con ese
    middleware, como lo hace Laravel 12."""
    grupos = []
    for archivo in hechos.archivos:
        for ruta in archivo.get("rutas", []):
            if ruta["tipo"] == "grupo":
                grupos.append(
                    {
                        "middleware": [_resolver(hechos, m) for m in ruta["heredado"] + ruta["middleware"]],
                        "prefijo": ruta["prefijo"],
                        "archivo": ruta["archivo"],
                        "evidencia": Evidencia(archivo["ruta"], ruta["linea"]),
                    }
                )
            elif ruta["tipo"] == "registro" and ruta["grupo"] in ("web", "api"):
                grupos.append(
                    {
                        "middleware": [ruta["grupo"]],
                        "prefijo": "api" if ruta["grupo"] == "api" else None,
                        "archivo": ruta["archivo"],
                        "evidencia": Evidencia(archivo["ruta"], ruta["linea"]),
                    }
                )
    return grupos


def _resolver(hechos: Hechos, middleware: str) -> str:
    """Un middleware dado por un caso de enumeración, como MiddlewareGroup::WEB->value,
    se reemplaza por su valor (versión 5, UNIT3D)."""
    if middleware.endswith("->value"):
        return hechos.valor_enum(middleware) or middleware
    return middleware


def es_de_api(grupo: dict) -> bool:
    """R1-03: el middleware contiene api, o el prefijo empieza con api."""
    tokens = {t for m in grupo["middleware"] for t in re.split(r"[:,|]", m.lower())}
    prefijo = (grupo["prefijo"] or "").strip("/").lower()
    return "api" in tokens or prefijo == "api" or prefijo.startswith("api/")


def es_administrador(middleware: str) -> bool:
    """R1-02 (versión 2): un middleware cuyo nombre o parámetro contiene admin.
    En una clase se mira su nombre corto, por ejemplo AdminAuthenticate."""
    return "admin" in middleware.rsplit("\\", 1)[-1].lower()


def r1_02_personas(hechos: Hechos) -> list[Elemento]:
    """R1-02: el grupo web agrega Usuario; un middleware que contiene admin
    agrega Administrador; authorize:<rol> agrega ese rol; role:<rol> con dos
    o más roles agrega una persona por rol en lugar de Usuario."""
    personas: dict[str, Elemento] = {}
    roles: dict[str, list[Evidencia]] = {}

    def agregar(nombre, evidencia):
        """Agrega la persona si no existe y le suma la evidencia (R1-02)."""
        personas.setdefault(nombre, Elemento(1, "persona", nombre, "R1-02")).evidencia.append(evidencia)

    for grupo in grupos_de_rutas(hechos):
        if es_de_api(grupo):
            continue
        for middleware in grupo["middleware"]:
            if middleware == "web":
                agregar("Usuario", grupo["evidencia"])
            elif middleware.startswith("role:"):
                for rol in re.split(r"[|,]", middleware.split(":", 1)[1]):
                    roles.setdefault(rol.strip(), []).append(grupo["evidencia"])
            elif middleware.startswith("authorize:"):
                agregar(middleware.split(":", 1)[1], grupo["evidencia"])
            elif es_administrador(middleware):
                agregar("Administrador", grupo["evidencia"])
    if len(roles) >= 2:
        personas.pop("Usuario", None)
        for rol, evidencias in roles.items():
            personas[rol] = Elemento(1, "persona", rol, "R1-02", evidencias)
    return list(personas.values())


def r1_03_cliente_api(hechos: Hechos) -> list[Elemento]:
    """R1-03: un grupo de rutas cuyo middleware contiene api, con el prefijo api
    o registrado como api: en withRouting agrega la Aplicación cliente de la API."""
    grupos = [g for g in grupos_de_rutas(hechos) if es_de_api(g)]
    if not grupos:
        return []
    return [
        Elemento(
            1,
            "externo",
            "Aplicación cliente de la API",
            "R1-03",
            [g["evidencia"] for g in grupos],
            direccion="entrante",
        )
    ]
