"""Acceso al historial de análisis y a las versiones de los diagramas
(RF-18, RF-19)."""

from dataclasses import asdict

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.historial.tablas import Analisis, Diagrama, ElementoBD, VersionDiagrama


def guardar_analisis(sesion: Session, resumen: dict, resultado, diagramas: dict) -> int:
    """Guarda el análisis, sus elementos y la versión 1 de cada diagrama, con
    origen generado (paso 9 de la Tabla 30). Devuelve el identificador."""
    analisis = Analisis(
        nombre_proyecto=resumen["nombre_proyecto"],
        version_laravel=resumen["version_laravel"],
        version_php=resumen["version_php"],
        archivos_analizados=resumen["archivos_analizados"],
        version_reglas=resultado.version_reglas,
        advertencias=resumen["advertencias"],
        no_analizables=resumen["no_analizables"],
    )
    for e in resultado.elementos:
        analisis.elementos.append(
            ElementoBD(
                nivel=e.nivel,
                tipo=e.tipo,
                nombre=e.nombre,
                tecnologia=e.tecnologia,
                variante=e.variante,
                servicios=e.servicios,
                opcional=e.opcional,
                direccion=e.direccion,
                regla=", ".join(e.reglas),
                evidencia=[asdict(ev) for ev in e.evidencia],
            )
        )
    for tipo, dato in diagramas.items():
        diagrama = Diagrama(tipo=tipo)
        diagrama.versiones.append(VersionDiagrama(numero=1, codigo=dato["puml"], svg=dato["svg"], origen="generado"))
        analisis.diagramas.append(diagrama)
    sesion.add(analisis)
    sesion.flush()
    return analisis.id


def listar_analisis(sesion: Session) -> list[Analisis]:
    """Historial, del más reciente al más antiguo (RF-19)."""
    consulta = select(Analisis).options(selectinload(Analisis.elementos))
    consulta = consulta.order_by(Analisis.fecha.desc(), Analisis.id.desc())
    return list(sesion.scalars(consulta))


def obtener_analisis(sesion: Session, analisis_id: int) -> Analisis | None:
    """El análisis con ese identificador, o None."""
    return sesion.get(Analisis, analisis_id)


def _diagrama(sesion: Session, analisis_id: int, tipo: str, bloquear: bool = False) -> Diagrama | None:
    """El diagrama de un análisis. Con bloquear, la fila queda bloqueada hasta
    terminar la transacción, para que dos ediciones no tomen el mismo número."""
    consulta = select(Diagrama).where(Diagrama.analisis_id == analisis_id, Diagrama.tipo == tipo)
    return sesion.scalar(consulta.with_for_update() if bloquear else consulta)


def listar_versiones(sesion: Session, analisis_id: int, tipo: str) -> list[VersionDiagrama] | None:
    """Versiones de un diagrama, de la primera a la última (RF-18)."""
    diagrama = _diagrama(sesion, analisis_id, tipo)
    return None if diagrama is None else list(diagrama.versiones)


def obtener_version(sesion: Session, analisis_id: int, tipo: str, numero: int | None = None) -> VersionDiagrama | None:
    """Una versión concreta o, sin número, la última."""
    versiones = listar_versiones(sesion, analisis_id, tipo) or []
    if numero is None:
        return versiones[-1] if versiones else None
    return next((v for v in versiones if v.numero == numero), None)


def guardar_version(sesion: Session, analisis_id: int, tipo: str, codigo: str, svg: str) -> VersionDiagrama:
    """Guarda una edición válida como nueva versión (RF-18)."""
    diagrama = _diagrama(sesion, analisis_id, tipo, bloquear=True)
    ultimo = sesion.scalar(select(func.max(VersionDiagrama.numero)).where(VersionDiagrama.diagrama_id == diagrama.id))
    version = VersionDiagrama(
        diagrama_id=diagrama.id, numero=(ultimo or 0) + 1, codigo=codigo, svg=svg, origen="editado"
    )
    sesion.add(version)
    sesion.flush()
    return version
