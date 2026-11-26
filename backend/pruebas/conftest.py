import json
import os

import pytest

from app.carga.modelos import ArchivoRecibido
from app.config import Configuracion


@pytest.fixture
def config(tmp_path):
    return Configuracion(carpeta_temporal=tmp_path / "temporal")


@pytest.fixture
def config_compartida():
    from pathlib import Path

    return Configuracion(carpeta_temporal=Path("/tmp/pruebas-c4"))


def archivo(ruta, texto=""):
    return ArchivoRecibido(ruta, texto.encode())


def composer(laravel="^12.0", php="^8.2", nombre="acme/tienda"):
    return json.dumps({"name": nombre, "require": {"php": php, "laravel/framework": laravel}})


URL_BD_PRUEBAS = os.environ.get(
    "URL_BASE_DATOS_PRUEBAS", "postgresql+psycopg://modelador:modelador@localhost:5432/modelador_pruebas"
)


def base_disponible():
    from sqlalchemy import create_engine, text
    from sqlalchemy.exc import OperationalError

    try:
        with create_engine(URL_BD_PRUEBAS).connect() as conexion:
            conexion.execute(text("select 1"))
        return True
    except OperationalError:
        return False


@pytest.fixture
def base_limpia():
    """Base de datos de pruebas con las tablas de esquema.sql vacías."""
    if not base_disponible():
        pytest.skip("PostgreSQL de pruebas no disponible")
    from sqlalchemy import create_engine, text

    with create_engine(URL_BD_PRUEBAS).begin() as conexion:
        conexion.execute(text("TRUNCATE analisis, elemento, diagrama, version_diagrama RESTART IDENTITY CASCADE"))
    return URL_BD_PRUEBAS
