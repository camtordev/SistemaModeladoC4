"""Nivel 2: contenedores (R2-01 a R2-08)."""

import re

from app.identificacion.configuracion import r0_valor
from app.identificacion.hechos import Hechos
from app.identificacion.modelos import Elemento, Evidencia

SHOULD_QUEUE = "Illuminate\\Contracts\\Queue\\ShouldQueue"
SCHEDULE = "Illuminate\\Support\\Facades\\Schedule::"


def r2_01_web(hechos: Hechos) -> Elemento:
    """R2-01: siempre hay Aplicación web; Laravel con Livewire o Inertia si su
    paquete está en composer.json, o con Blade."""
    extras = [t for p, t in hechos.reglas["tecnologias_web"].items() if p in hechos.paquetes()]
    return Elemento(
        2,
        "contenedor",
        "Aplicación web",
        "R2-01",
        [Evidencia("composer.json", None, "laravel/framework")],
        tecnologia=", ".join(["Laravel", *(extras or ["Blade"])]),
    )


def r2_02_bd(hechos: Hechos) -> list[Elemento]:
    """R2-02: el valor resuelto de DB_CONNECTION agrega la Base de datos."""
    motor, evidencia = r0_valor(hechos, "DB_CONNECTION")
    if not motor:
        return []
    return [
        Elemento(
            2,
            "contenedor",
            "Base de datos",
            "R2-02",
            [evidencia],
            tecnologia=hechos.reglas["motores"].get(motor, motor),
            resuelto=True,
        )
    ]


def r2_03_cache_colas(hechos: Hechos) -> list[Elemento]:
    """R2-03: caché o colas con redis, memcached o beanstalkd agregan ese servidor."""
    servidores: dict[str, Elemento] = {}
    for clave in ("CACHE_STORE", "QUEUE_CONNECTION"):
        valor, evidencia = r0_valor(hechos, clave)
        if valor in hechos.reglas["servidores_contenedor"]:
            servidores.setdefault(
                valor, Elemento(2, "contenedor", f"Servidor {valor}", "R2-03", resuelto=True)
            ).evidencia.append(evidencia)
    return list(servidores.values())


def r2_04_worker(hechos: Hechos) -> list[Elemento]:
    """R2-04: colas distintas de sync y al menos una clase ShouldQueue."""
    colas, evidencia = r0_valor(hechos, "QUEUE_CONNECTION")
    if not colas or colas == "sync":
        return []
    if not any(SHOULD_QUEUE in c["implementa"] for _, c in hechos.clases()):
        return []
    return [Elemento(2, "contenedor", "Worker de colas", "R2-04", [evidencia], resuelto=True)]


def r2_05_cliente(hechos: Hechos) -> list[Elemento]:
    """R2-05: react, vue, svelte o @angular/core en package.json agregan la
    Aplicación del lado del cliente; una por entrada de Vite si hay dos o más."""
    dependencias = {**hechos.package.get("dependencies", {}), **hechos.package.get("devDependencies", {})}
    framework = next((f for f in hechos.reglas["frameworks_cliente"] if f in dependencias), None)
    if not framework:
        return []
    entradas = []
    bloque = re.search(r"input\s*:\s*\[([^\]]*)\]", hechos.vite)
    if bloque:
        entradas = [
            e for e in re.findall(r"""['"]([^'"]+)['"]""", bloque.group(1)) if re.search(r"\.(js|ts|jsx|tsx)$", e)
        ]
    # Versión 6 (Event Schedule): solo una entrada llamada app o main es una aplicación;
    # las demás montan componentes sobre las vistas Blade.
    entradas = [e for e in entradas if e.rsplit("/", 1)[-1].split(".")[0] in hechos.reglas["entradas_aplicacion"]]
    evidencia = [Evidencia("package.json", None, framework)]
    if len(entradas) < 2:
        return [Elemento(2, "contenedor", "Aplicación del lado del cliente", "R2-05", evidencia, tecnologia=framework)]
    return [
        Elemento(
            2, "contenedor", "Aplicación del lado del cliente", "R2-05", evidencia, tecnologia=framework, variante=e
        )
        for e in entradas
    ]


def r2_06_difusion(hechos: Hechos) -> list[Elemento]:
    """R2-06: difusión reverb agrega el Servidor WebSocket; pusher o ably, un
    sistema externo. Versión 5 (UNIT3D): difusión redis con laravel-echo-server
    en package.json agrega el Servidor WebSocket (Laravel Echo Server)."""
    difusion, evidencia = r0_valor(hechos, "BROADCAST_CONNECTION")
    dependencias = {**hechos.package.get("dependencies", {}), **hechos.package.get("devDependencies", {})}
    servidor = next((n for p, n in hechos.reglas["servidores_websocket"].items() if p in dependencias), None)
    if difusion == "redis" and servidor:
        evidencia_ws = [evidencia, Evidencia("package.json", None, servidor)]
        return [
            Elemento(2, "contenedor", "Servidor WebSocket", "R2-06", evidencia_ws, tecnologia=servidor, resuelto=True)
        ]
    if difusion == "reverb":
        return [
            Elemento(2, "contenedor", "Servidor WebSocket", "R2-06", [evidencia], tecnologia="Reverb", resuelto=True)
        ]
    if difusion in ("pusher", "ably"):
        return [Elemento(1, "externo", difusion.capitalize(), "R2-06", [evidencia], resuelto=True)]
    return []


def r2_07_planificador(hechos: Hechos) -> list[Elemento]:
    """R2-07: tareas programadas: método schedule en app/Console/Kernel.php,
    con la fachada Schedule en routes/console.php o con $schedule-> en un
    proveedor."""
    evidencia = []
    for archivo in hechos.archivos:
        ruta = archivo["ruta"]
        for ll in archivo.get("llamadas", []):
            programa = ll["nombre"].startswith("$schedule->")
            if (ruta == "routes/console.php" and ll["nombre"].startswith(SCHEDULE)) or (
                programa and _es_proveedor(archivo)
            ):
                evidencia.append(Evidencia(ruta, ll["linea"]))
        if ruta == "app/Console/Kernel.php":
            evidencia += [
                Evidencia(ruta, c["linea"], "schedule") for c in archivo.get("clases", []) if "schedule" in c["metodos"]
            ]
    return [Elemento(2, "contenedor", "Planificador de tareas", "R2-07", evidencia[:5])] if evidencia else []


def _es_proveedor(archivo: dict) -> bool:
    """Un proveedor de servicios de Laravel: hereda de ServiceProvider."""
    return any((c["hereda"] or "").endswith("ServiceProvider") for c in archivo.get("clases", []))


def r2_08_busqueda(hechos: Hechos) -> list[Elemento]:
    """R2-08 (versión 5, UNIT3D): si el driver de Scout resuelto con R0 es un
    servidor de búsqueda autoalojado, como Meilisearch, es un contenedor."""
    driver, evidencia = r0_valor(hechos, "SCOUT_DRIVER")
    nombre = hechos.reglas["servidores_busqueda"].get(driver or "")
    if not nombre:
        return []
    return [Elemento(2, "contenedor", "Servidor de búsqueda", "R2-08", [evidencia], tecnologia=nombre, resuelto=True)]
