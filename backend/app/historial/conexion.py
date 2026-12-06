"""Conexión con PostgreSQL mediante SQLAlchemy y psycopg."""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session


def crear_motor(url: str) -> Engine:
    """Crea el motor de conexión; pool_pre_ping evita usar conexiones cerradas."""
    return create_engine(url, pool_pre_ping=True)


@contextmanager
def obtener_sesion(motor: Engine) -> Iterator[Session]:
    """Sesión con confirmación al final y reversión si ocurre un error."""
    with Session(motor) as sesion:
        try:
            yield sesion
            sesion.commit()
        except Exception:
            sesion.rollback()
            raise
