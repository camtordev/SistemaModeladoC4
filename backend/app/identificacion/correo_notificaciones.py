"""Correo y canales de notificación (R1-05, R1-09, R1-13)."""

from app.identificacion.configuracion import r0_valor
from app.identificacion.hechos import Hechos
from app.identificacion.modelos import Elemento, Evidencia

NOTIFICACION = "Illuminate\\Notifications\\Notification"
MAILABLE = "Illuminate\\Mail\\Mailable"


def r1_05_correo(hechos: Hechos) -> list[Elemento]:
    """R1-05: el mailer resuelto con R0 agrega el Servidor de correo, salvo
    log y array (versión 3)."""
    mailer, evidencia = r0_valor(hechos, "MAIL_MAILER")
    if not mailer or mailer in ("log", "array"):
        return []
    return [Elemento(1, "externo", "Servidor de correo", "R1-05", [evidencia], tecnologia=mailer, resuelto=True)]


def r1_09_canales(hechos: Hechos) -> list[Elemento]:
    """R1-09: cada método to<Canal> de una clase que hereda de Notification
    agrega el sistema <Canal>, salvo los que empiezan con toMail y toArray,
    toDatabase y toBroadcast."""
    excluidos = hechos.reglas["canales_excluidos"]
    canales: dict[str, Elemento] = {}
    for archivo, clase in hechos.clases():
        if clase["hereda"] != NOTIFICACION:
            continue
        for metodo in clase["metodos"]:
            if (
                not metodo.startswith("to")
                or len(metodo) < 3
                or not metodo[2].isupper()
                or metodo in excluidos["metodos"]
                or any(metodo.startswith(p) for p in excluidos["prefijos"])
            ):
                continue
            canal = metodo[2:]
            canales.setdefault(canal, Elemento(1, "externo", canal, "R1-09")).evidencia.append(
                Evidencia(archivo["ruta"], clase["linea"], metodo)
            )
    return list(canales.values())


def r1_13_correo_opcional(hechos: Hechos) -> list[Elemento]:
    """R1-13: si el mailer resuelto es log o array y alguna clase tiene
    toMail o hereda de Mailable, el Servidor de correo es opcional."""
    mailer, _ = r0_valor(hechos, "MAIL_MAILER")
    if mailer not in ("log", "array"):
        return []
    evidencia = [
        Evidencia(a["ruta"], c["linea"])
        for a, c in hechos.clases()
        if c["hereda"] == MAILABLE or any(m.startswith("toMail") for m in c["metodos"])
    ]
    if not evidencia:
        return []
    return [Elemento(1, "externo", "Servidor de correo", "R1-13", evidencia[:3])]
