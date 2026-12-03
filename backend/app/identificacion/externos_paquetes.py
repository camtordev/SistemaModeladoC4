"""Sistemas externos que salen de paquetes y archivos de configuración
(R1-04, R1-06, R1-18, R1-20)."""

import re

from app.identificacion.configuracion import r0_valor
from app.identificacion.hechos import Hechos
from app.identificacion.modelos import Elemento, Evidencia


def r1_04_catalogo(hechos: Hechos) -> list[Elemento]:
    """R1-04: cada paquete de composer.json del catálogo agrega su sistema.
    socialiteproviders/<proveedor> agrega <proveedor>. Pusher solo si la
    difusión resuelta es pusher o el código crea la clase Pusher."""
    elementos = []
    paquetes = hechos.paquetes()
    for entrada in hechos.reglas["catalogo"]:
        patron = entrada["paquete"]
        for paquete in paquetes:
            if patron.endswith("/*"):
                if not paquete.startswith(patron[:-1]):
                    continue
                sistema = paquete.split("/", 1)[1]
            elif paquete == patron:
                sistema = entrada["sistema"]
            else:
                continue
            resuelto = False
            if entrada.get("condicion") == "difusion_pusher_o_clase_pusher":
                difusion, _ = r0_valor(hechos, "BROADCAST_CONNECTION")
                crea_pusher = any(
                    ll["nombre"] == "new Pusher\\Pusher" for a in hechos.archivos for ll in a.get("llamadas", [])
                )
                if difusion != "pusher" and not crea_pusher:
                    continue
                resuelto = difusion == "pusher"
            elementos.append(
                Elemento(
                    1,
                    "externo",
                    sistema,
                    "R1-04",
                    [Evidencia("composer.json", None, paquete)],
                    direccion=entrada.get("direccion", "saliente"),
                    resuelto=resuelto,
                )
            )
    return elementos


def palabra_inicial(nombre: str) -> str:
    """Primera palabra de un nombre, sin mayúsculas ni signos (R1-12)."""
    partes = re.split(r"[^a-z0-9áéíóúñ]+", nombre.lower())
    return next((p for p in partes if p), "")


def r1_06_services(hechos: Hechos) -> list[Elemento]:
    """R1-06: una entrada de config/services.php agrega un sistema si el
    código o las vistas la usan con config('services.<clave>...'), o si el
    catálogo tiene un paquete instalado del mismo sistema."""
    entradas = hechos.config("services")
    usos: dict[str, list[Evidencia]] = {}
    for archivo in hechos.archivos:
        for dato in archivo.get("config", []):
            usos.setdefault(dato["clave"], []).append(Evidencia(archivo["ruta"], dato["linea"], dato["clave"]))
    for dato in hechos.blade_config:
        usos.setdefault(dato["clave"], []).append(Evidencia(dato["ruta"], dato["linea"], dato["clave"]))
    instalados = {
        palabra_inicial(e["sistema"])
        for e in hechos.reglas["catalogo"]
        if e["paquete"] in hechos.paquetes() and e["sistema"] != "*"
    }
    elementos = []
    for clave in entradas:
        if not isinstance(clave, str):
            continue
        evidencia = [
            ev
            for uso, evs in usos.items()
            if uso == f"services.{clave}" or uso.startswith(f"services.{clave}.")
            for ev in evs
        ]
        if not evidencia and palabra_inicial(clave) in instalados:
            evidencia = [Evidencia("config/services.php", None, f"{clave}, con paquete del catálogo")]
        if evidencia:
            elementos.append(Elemento(1, "externo", clave, "R1-06", evidencia))
    return elementos


def r1_18_discos(hechos: Hechos) -> list[Elemento]:
    """R1-18: un disco de config/filesystems.php con driver sftp, dropbox o
    webdav cuyo paquete de Flysystem está en composer.json."""
    elementos = []
    discos = hechos.config("filesystems").get("disks", {})
    for nombre, disco in discos.items() if isinstance(discos, dict) else []:
        driver = disco.get("driver") if isinstance(disco, dict) else None
        dato = hechos.reglas["discos"].get(driver) if isinstance(driver, str) else None
        if dato and dato["paquete"] in hechos.paquetes():
            elementos.append(
                Elemento(
                    1,
                    "externo",
                    dato["sistema"],
                    "R1-18",
                    [Evidencia("config/filesystems.php", None, f"disco {nombre}, {dato['paquete']}")],
                )
            )
    return elementos


def r1_20_ia(hechos: Hechos) -> list[Elemento]:
    """R1-20: con laravel/ai, los proveedores de config/ai.php forman un solo
    sistema externo, Proveedores de IA."""
    if "laravel/ai" not in hechos.paquetes():
        return []
    proveedores = hechos.config("ai").get("providers", {})
    nombres = list(proveedores) if isinstance(proveedores, dict) else []
    return [
        Elemento(
            1,
            "externo",
            "Proveedores de IA",
            "R1-20",
            [Evidencia("config/ai.php", None, "providers")],
            servicios=[str(n) for n in nombres],
        )
    ]
