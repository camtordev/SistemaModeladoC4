"""Regla R0: valor de cada clave de configuración (Anexo C, sección 3)."""

from app.identificacion.hechos import Hechos
from app.identificacion.modelos import Evidencia


def r0_valor(hechos: Hechos, clave: str) -> tuple[str | None, Evidencia | None]:
    """El valor se toma, en este orden, de .env, de .env.example y del valor
    por defecto de env() en config/*.php. Solo para las claves de la Tabla C.3.
    Devuelve el valor y la evidencia de dónde salió."""
    if clave in hechos.entorno:
        dato = hechos.entorno[clave]
        return dato["valor"], Evidencia(dato["origen"], None, clave)
    nombres = [clave, *hechos.reglas["claves"].get(clave, [])]
    for archivo in sorted(hechos.archivos, key=lambda a: a["ruta"]):
        if not archivo["ruta"].startswith("config/"):
            continue
        for entrada in archivo.get("env", []):
            if entrada["clave"] in nombres:
                valor = _defecto(entrada["defecto"], hechos, nombres)
                if isinstance(valor, str) and valor:
                    return valor, Evidencia(archivo["ruta"], entrada["linea"], f"env('{entrada['clave']}')")
    return None, None


def _defecto(valor, hechos: Hechos, nombres: list[str]):
    """Un valor por defecto puede ser otra llamada a env(), como
    env('MAIL_MAILER', env('MAIL_DRIVER', 'smtp'))."""
    while isinstance(valor, dict) and "env" in valor:
        if valor["env"] in hechos.entorno:
            return hechos.entorno[valor["env"]]["valor"]
        valor = valor.get("defecto")
    return valor
