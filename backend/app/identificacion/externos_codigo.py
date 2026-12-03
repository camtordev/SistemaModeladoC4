"""Sistemas externos que salen del código (R1-07, R1-08, R1-10, R1-14,
R1-15, R1-17, R1-19)."""

import re

from app.identificacion.hechos import Hechos
from app.identificacion.modelos import Elemento, Evidencia

CLIENTES_HTTP = ("Illuminate\\Support\\Facades\\Http", "GuzzleHttp\\Client")
METODOS_HTTP = {
    "get",
    "post",
    "put",
    "patch",
    "delete",
    "head",
    "send",
    "request",
    "baseurl",
    "sendasync",
    "getasync",
    "postasync",
    "requestasync",
}
PROCESOS = ("Illuminate\\Support\\Facades\\Process", "Symfony\\Component\\Process\\Process")
CONECTOR_SALOON = "Saloon\\Http\\Connector"
SUFIJOS_DOMINIO = {"co", "com", "org", "net", "gov", "edu", "ac"}


def nombre_por_dominio(url: str) -> str | None:
    """El dominio identifica al proveedor: https://api.hetzner.cloud -> hetzner.
    Si el dominio tiene una variable, no se puede saber el proveedor."""
    m = re.match(r"^[a-z]+://([^/?#:]+)", url, re.IGNORECASE)
    if not m:
        return None
    host = m.group(1).lower()
    partes = [p for p in host.split(".") if p]
    if "{" in host or len(partes) < 2 or all(p.isdigit() for p in partes):
        return None
    if len(partes) >= 3 and partes[-2] in SUFIJOS_DOMINIO and len(partes[-1]) == 2:
        return partes[-3]
    return partes[-2]


def carpeta_no_generica(ruta: str, genericas: set[str]) -> tuple[str, str] | None:
    """Carpeta no genérica más cercana al archivo y la ruta hasta ella."""
    partes = ruta.split("/")[:-1]
    for i in range(len(partes) - 1, -1, -1):
        if partes[i].lower() not in genericas:
            return partes[i], "/".join(partes[: i + 1])
    return None


def valor_de_clave(hechos: Hechos, clave: str):
    """Valor por defecto de una clave de configuración: services.x.url ->
    el valor literal o el valor por defecto de env() en config/services.php."""
    archivo, *camino = clave.split(".")
    valor = hechos.config(archivo)
    for parte in camino:
        valor = valor.get(parte) if isinstance(valor, dict) else None
    while isinstance(valor, dict) and "env" in valor:
        valor = valor.get("defecto")
    return valor if isinstance(valor, str) else None


def es_llamada_http(llamada: str | None) -> bool:
    """R1-07: la llamada en que se usa una dirección es de un cliente HTTP:
    new GuzzleHttp o un método como get, post o request."""
    if not llamada:
        return False
    return llamada.startswith("new GuzzleHttp") or re.split(r"::|->", llamada)[-1].lower() in METODOS_HTTP


def _proyecto(hechos: Hechos) -> str:
    """Nombre corto del proyecto (koel en koel/koel). Su propio archivo de
    configuración, como constants en Coolify, no nombra a un sistema externo."""
    nombre = hechos.composer.get("name", "") if isinstance(hechos.composer, dict) else ""
    return nombre.rsplit("/", 1)[-1]


def _nombre_por_clave(claves: list[str], genericos: set[str]) -> str | None:
    """Primer segmento de la clave que no es un archivo genérico:
    services.slack.url -> slack; subscription.stripe_api_key -> subscription."""
    for clave in claves:
        segmentos = clave.split(".")
        while len(segmentos) > 1 and segmentos[0] in genericos:
            segmentos = segmentos[1:]
        if segmentos[0] not in genericos:
            return segmentos[0]
    return None


def _sin_sufijos(clase: str, sufijos: list[str]) -> str:
    """Nombre corto de la clase sin su sufijo técnico (R1-07, R1-19): SlackClient -> Slack."""
    nombre = clase.rsplit("\\", 1)[-1]
    for sufijo in sufijos:
        if nombre.endswith(sufijo) and len(nombre) > len(sufijo):
            return nombre[: -len(sufijo)]
    return nombre


def r1_07_cliente_http(hechos: Hechos) -> list[dict]:
    """R1-07: una clase que usa Http o GuzzleHttp\\Client es un sistema externo
    si está en una carpeta no genérica, si lee una clave de un archivo de
    configuración no estándar, o si tiene una URL literal en la llamada HTTP
    o en una variable cuyo nombre contiene url, endpoint o base.
    Nombre, en este orden: dominio de la URL, dominio de la URL por defecto
    de la clave que lee, carpeta no genérica, nombre de la clave o clase sin
    sufijos técnicos. Devuelve un registro por clase; R1-08 los agrupa."""
    genericas = {c.lower() for c in hechos.reglas["carpetas_genericas"]}
    archivos_genericos = set(hechos.reglas["archivos_config_genericos"])
    registros = []
    for archivo, clase in hechos.clases():
        if not any(n in CLIENTES_HTTP for n in archivo.get("nombres", [])):
            continue
        urls = [c for c in archivo.get("cadenas", []) if re.match(r"^https?://", c["valor"], re.IGNORECASE)]
        urls_llamada = [c for c in urls if es_llamada_http(c["llamada"])]
        urls_variable = [c for c in urls if re.search(r"url|endpoint|base", c["variable"] or "", re.IGNORECASE)]
        claves = [c["clave"] for c in archivo.get("config", [])]
        carpeta = carpeta_no_generica(archivo["ruta"], genericas)
        no_estandar = [k for k in claves if k.split(".")[0] not in archivos_genericos]
        if not (carpeta or no_estandar or urls_llamada or urls_variable):
            continue
        nombre = next((n for n in (nombre_por_dominio(c["valor"]) for c in urls_llamada + urls_variable) if n), None)
        nombre = nombre or next(
            (n for n in (nombre_por_dominio(valor_de_clave(hechos, k) or "") for k in claves) if n), None
        )
        nombre = nombre or (carpeta[0] if carpeta else None)
        nombre = nombre or _nombre_por_clave(no_estandar or claves, archivos_genericos | {_proyecto(hechos)})
        nombre = nombre or _sin_sufijos(clase["nombre"], hechos.reglas["sufijos_tecnicos"])
        registros.append(
            {"nombre": nombre, "carpeta": carpeta, "evidencia": Evidencia(archivo["ruta"], clase["linea"])}
        )
    return registros


def r1_08_grupo_carpeta(hechos: Hechos, registros: list[dict]) -> list[Elemento]:
    """R1-08: si tres o más sistemas de R1-07 están en carpetas de una misma
    carpeta padre no genérica, se agrupan con el nombre de esa carpeta."""
    genericas = {c.lower() for c in hechos.reglas["carpetas_genericas"]}
    hijos: dict[str, set[str]] = {}
    for r in registros:
        if r["carpeta"] and "/" in r["carpeta"][1]:
            padre = r["carpeta"][1].rsplit("/", 1)[0]
            if padre.rsplit("/", 1)[-1].lower() not in genericas:
                hijos.setdefault(padre, set()).add(r["carpeta"][1])
    grupos = {p for p, h in hijos.items() if len(h) >= 3}
    elementos: dict[str, Elemento] = {}
    for r in registros:
        padre = r["carpeta"][1].rsplit("/", 1)[0] if r["carpeta"] and "/" in r["carpeta"][1] else None
        if padre in grupos:
            nombre = f"{padre.rsplit('/', 1)[-1]} ({len(hijos[padre])})"
            elementos.setdefault(
                nombre, Elemento(1, "externo", nombre, "R1-08", grupo=True, reglas=["R1-07", "R1-08"])
            ).evidencia.append(r["evidencia"])
        else:
            elementos.setdefault(r["nombre"], Elemento(1, "externo", r["nombre"], "R1-07")).evidencia.append(
                r["evidencia"]
            )
    return list(elementos.values())


def r1_10_ldap(hechos: Hechos) -> list[Elemento]:
    """R1-10: una llamada a ldap_connect agrega el Servidor LDAP."""
    evidencia = [
        Evidencia(a["ruta"], ll["linea"], "ldap_connect")
        for a in hechos.archivos
        for ll in a.get("llamadas", [])
        if ll["nombre"] == "ldap_connect"
    ]
    return [Elemento(1, "externo", "Servidor LDAP", "R1-10", evidencia)] if evidencia else []


def r1_14_webhooks(hechos: Hechos) -> list[Elemento]:
    """R1-14: cada clase de una carpeta Webhook o Webhooks es un sistema
    externo con el nombre de la clase sin el sufijo Controller."""
    elementos = []
    for archivo, clase in hechos.clases():
        if any(p.lower() in ("webhook", "webhooks") for p in archivo["ruta"].split("/")[:-1]):
            nombre = clase["nombre"].rsplit("\\", 1)[-1].removesuffix("Controller")
            elementos.append(Elemento(1, "externo", nombre, "R1-14", [Evidencia(archivo["ruta"], clase["linea"])]))
    return elementos


def r1_15_ssh(hechos: Hechos) -> list[Elemento]:
    """R1-15: una clase que ejecuta procesos con Process y contiene la palabra
    ssh agrega Servidores remotos (SSH)."""
    evidencia = [
        Evidencia(a["ruta"])
        for a, _ in hechos.clases()
        if any(n in PROCESOS for n in a.get("nombres", []))
        and any(re.search(r"\bssh\b", c["valor"], re.IGNORECASE) for c in a.get("cadenas", []))
    ]
    return [Elemento(1, "externo", "Servidores remotos", "R1-15", evidencia, tecnologia="SSH")] if evidencia else []


def r1_17_bd_externas(hechos: Hechos) -> list[Elemento]:
    """R1-17: crear conexiones con set('database.connections...') agrega
    Servidores de bases de datos externos."""
    evidencia = [
        Evidencia(a["ruta"], ll["linea"], ll["argumento"])
        for a in hechos.archivos
        for ll in a.get("llamadas", [])
        if (ll["nombre"].endswith("->set") or ll["nombre"].endswith("Config::set"))
        and (ll["argumento"] or "").startswith("database.connections")
    ]
    return [Elemento(1, "externo", "Servidores de bases de datos externos", "R1-17", evidencia)] if evidencia else []


def r1_19_saloon(hechos: Hechos) -> list[Elemento]:
    """R1-19: una clase que extiende Saloon\\Http\\Connector es un sistema
    externo. Nombre: dominio de la dirección de resolveBaseUrl, literal o por
    defecto de su clave de configuración, o su carpeta."""
    genericas = {c.lower() for c in hechos.reglas["carpetas_genericas"]}
    elementos: dict[str, Elemento] = {}
    for archivo, clase in hechos.clases():
        if clase["hereda"] != CONECTOR_SALOON:
            continue
        urls = [c["valor"] for c in archivo.get("cadenas", []) if c["metodo"] == "resolveBaseUrl"]
        urls += [
            valor_de_clave(hechos, c["clave"]) or ""
            for c in archivo.get("config", [])
            if c["metodo"] == "resolveBaseUrl"
        ]
        nombre = next((n for n in map(nombre_por_dominio, urls) if n), None)
        carpeta = carpeta_no_generica(archivo["ruta"], genericas)
        nombre = nombre or (carpeta[0] if carpeta else _sin_sufijos(clase["nombre"], hechos.reglas["sufijos_tecnicos"]))
        elementos.setdefault(nombre, Elemento(1, "externo", nombre, "R1-19")).evidencia.append(
            Evidencia(archivo["ruta"], clase["linea"])
        )
    return list(elementos.values())
