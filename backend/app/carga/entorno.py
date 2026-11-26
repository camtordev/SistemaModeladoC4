"""Lectura de .env y .env.example (RF-05, RNF-07).

Solo se leen las claves de la Tabla C.3 del Anexo C, con sus nombres
anteriores aceptados. El texto se lee en memoria y no se guarda en disco.
"""


def leer_linea(linea: str) -> tuple[str, str] | None:
    """Interpreta una línea CLAVE=valor; ignora comentarios y líneas vacías."""
    linea = linea.strip()
    if not linea or linea.startswith("#") or "=" not in linea:
        return None
    if linea.startswith("export "):
        linea = linea[7:].lstrip()
    clave, valor = linea.split("=", 1)
    valor = valor.strip()
    if valor[:1] in ("'", '"'):
        cierre = valor.find(valor[0], 1)
        valor = valor[1:cierre] if cierre > 0 else valor[1:]
    elif " #" in valor:
        valor = valor.split(" #", 1)[0].rstrip()
    return clave.strip(), valor


def leer_claves(texto: str, claves: dict) -> dict:
    """Devuelve {clave: valor} solo para las claves permitidas. Si la clave
    actual no está, se acepta su nombre anterior (MAIL_DRIVER por MAIL_MAILER)."""
    encontrados = {}
    for linea in texto.splitlines():
        par = leer_linea(linea)
        if par:
            encontrados[par[0]] = par[1]
    resultado = {}
    for clave, anteriores in claves.items():
        for nombre in [clave, *anteriores]:
            if nombre in encontrados:
                resultado[clave] = encontrados[nombre]
                break
    return resultado


def combinar_entorno(env: dict, env_ejemplo: dict) -> dict:
    """R0: .env tiene prioridad sobre .env.example. Guarda el origen de cada
    valor como evidencia. El valor por defecto de config/*.php lo agrega C3."""
    combinado = {c: {"valor": v, "origen": ".env.example"} for c, v in env_ejemplo.items()}
    combinado.update({c: {"valor": v, "origen": ".env"} for c, v in env.items()})
    return combinado
