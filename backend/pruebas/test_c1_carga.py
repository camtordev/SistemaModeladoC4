"""Pruebas del ciclo C1 (casos de la Tabla de casos de prueba de 5.1.2)."""

import pytest
from fastapi.testclient import TestClient

from app.carga import entorno, seleccion, versiones
from app.carga.modelos import ProyectoRechazado
from app.carga.rutas import es_ruta_segura, quitar_carpeta_raiz
from app.carga.servicio import cargar_proyecto
from app.main import crear_app
from pruebas.conftest import archivo, composer


def proyecto_basico(**kw):
    return [
        archivo("tienda/composer.json", composer(**kw)),
        archivo("tienda/app/Models/User.php", "<?php class User {}"),
        archivo("tienda/resources/views/inicio.blade.php", "<p>{{ config('services.slack.url') }}</p>"),
        archivo("tienda/.env", "APP_NAME=Tienda\nDB_PASSWORD=secreta\nMAIL_DRIVER=smtp"),
        archivo("tienda/.env.example", "APP_NAME=Laravel\nDB_CONNECTION=mysql\nQUEUE_CONNECTION=redis"),
        archivo("tienda/vendor/laravel/framework/src/X.php", "<?php"),
        archivo("tienda/node_modules/x/index.js", ""),
        archivo("tienda/storage/framework/views/a.php", "<?php"),
        archivo("tienda/bootstrap/cache/services.php", "<?php"),
        archivo("tienda/Tests/Feature/UnoTest.php", "<?php"),
    ]


# CP-01 proyecto válido
def test_proyecto_valido(config):
    p = cargar_proyecto(proyecto_basico(), config)
    assert p.nombre_carpeta == "tienda"
    assert sorted(p.archivos) == ["app/Models/User.php", "composer.json", "resources/views/inicio.blade.php"]
    assert p.descartados == 5
    assert p.advertencias == []
    assert (p.carpeta / "app/Models/User.php").exists()


# CP-02 .env no se guarda y solo se leen las claves de la Tabla C.3
def test_entorno_en_memoria(config):
    p = cargar_proyecto(proyecto_basico(), config)
    assert not (p.carpeta / ".env").exists() and not (p.carpeta / ".env.example").exists()
    assert p.entorno["APP_NAME"] == {"valor": "Tienda", "origen": ".env"}
    assert p.entorno["DB_CONNECTION"] == {"valor": "mysql", "origen": ".env.example"}
    assert p.entorno["MAIL_MAILER"]["valor"] == "smtp"  # nombre anterior MAIL_DRIVER
    assert "DB_PASSWORD" not in str(p.entorno)


# CP-03 archivo comprimido
def test_rechaza_comprimido(config):
    with pytest.raises(ProyectoRechazado, match="comprimido"):
        cargar_proyecto([archivo("tienda.zip", "PK")], config)


# CP-04 sin PHP
def test_rechaza_sin_php(config):
    with pytest.raises(ProyectoRechazado, match="PHP"):
        cargar_proyecto([archivo("p/composer.json", "{}"), archivo("p/vendor/a.php")], config)


# CP-05 más de 50 MB
def test_rechaza_tamano(config):
    grande = archivo("p/app/Grande.php", "x" * (50 * 1024 * 1024 + 1))
    with pytest.raises(ProyectoRechazado, match="MB"):
        cargar_proyecto([grande], config)
    assert not any(config.carpeta_temporal.glob("*/*"))  # no se escribió nada


# CP-06 ruta peligrosa
@pytest.mark.parametrize("ruta", ["../x.php", "/etc/x.php", "a/../../x.php", "C:/x.php", "a//b.php"])
def test_ruta_insegura(ruta):
    assert not es_ruta_segura(ruta)


def test_proyecto_con_ruta_insegura(config):
    with pytest.raises(ProyectoRechazado, match="no permitida"):
        cargar_proyecto([archivo("p/app/A.php", "<?php"), archivo("p/../B.php", "<?php")], config)


# CP-07 versiones
@pytest.mark.parametrize(
    "restriccion,esperado",
    [
        ("^12.0", True),
        ("^11.0", False),
        ("^11.0|^12.0", True),
        ("^10.0 || ^11.0", False),
        ("~12.0", True),
        (">=10.0", True),
        ("12.*", True),
        ("12.3.1", True),
        ("^12.5", True),
        ("dev-main", None),
    ],
)
def test_restriccion_laravel(restriccion, esperado):
    assert versiones.restriccion_admite(restriccion, versiones.CANDIDATOS_LARAVEL) is esperado


@pytest.mark.parametrize(
    "restriccion,esperado",
    [
        ("^8.2", True),
        ("^8.2 || ^8.3", True),
        ("~8.3.0", False),
        (">=8.2 <8.4", False),
        ("8.4.*", True),
        ("^7.4", False),
    ],
)
def test_restriccion_php(restriccion, esperado):
    assert versiones.restriccion_admite(restriccion, versiones.CANDIDATOS_PHP) is esperado


def test_advertencia_laravel_11(config):
    p = cargar_proyecto(proyecto_basico(laravel="^11.0"), config)
    assert any("Laravel ^11.0" in a for a in p.advertencias)


def test_sin_composer(config):
    p = cargar_proyecto([archivo("p/app/A.php", "<?php")], config)
    assert any("composer.json" in a for a in p.advertencias)


# CP-08 lectura de líneas de .env
@pytest.mark.parametrize(
    "linea,esperado",
    [
        ("APP_NAME=Tienda", ("APP_NAME", "Tienda")),
        ('APP_NAME="Mi Tienda"', ("APP_NAME", "Mi Tienda")),
        ("export QUEUE_CONNECTION=redis", ("QUEUE_CONNECTION", "redis")),
        ("DB_CONNECTION=mysql # local", ("DB_CONNECTION", "mysql")),
        ("# comentario", None),
        ("", None),
    ],
)
def test_leer_linea(linea, esperado):
    assert entorno.leer_linea(linea) == esperado


def test_seleccion_raiz_y_carpetas():
    assert seleccion.es_analizable("vite.config.ts")
    assert not seleccion.es_analizable("frontend/package.json")
    assert seleccion.es_analizable("packages/Webkul/Admin/src/Routes/web.php")
    assert not seleccion.es_analizable("app/logo.png")


def test_quitar_carpeta_raiz_sin_carpeta():
    nombre, archivos = quitar_carpeta_raiz([archivo("composer.json"), archivo("app/A.php")])
    assert nombre == "" and archivos[1].ruta == "app/A.php"


# CP-09 servicio web y eliminación de la carpeta temporal
def test_servicio_web(config_compartida, base_limpia):
    config = config_compartida
    from dataclasses import replace

    from pruebas import generador_local

    servidor, url = generador_local.iniciar()
    config = replace(config, url_analizador="http://127.0.0.1:8081", url_generador=url, url_base_datos=base_limpia)
    cliente = TestClient(crear_app(config))
    antes = set(config.carpeta_temporal.iterdir())
    archivos = [("archivos", (a.ruta, a.contenido)) for a in proyecto_basico()]
    respuesta = cliente.post("/analisis", files=archivos)
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["archivos_analizados"] == 3
    assert respuesta.json()["nombre_proyecto"] == "acme/tienda"  # R1-01, ciclo C3
    assert respuesta.json()["id"] == 1  # guardado en el historial, ciclo C5
    assert set(config.carpeta_temporal.iterdir()) == antes  # RNF-07
    servidor.shutdown()


def test_servicio_web_rechazo(config):
    cliente = TestClient(crear_app(config))
    respuesta = cliente.post("/analisis", files=[("archivos", ("p.zip", b"PK"))])
    assert respuesta.status_code == 422 and "comprimido" in respuesta.json()["detail"]


def test_storage_solo_se_excluye_en_la_raiz():
    """storage y bootstrap/cache son generados solo en la raíz; app/.../Storage es código propio."""
    assert not seleccion.es_analizable("storage/framework/views/a.php")
    assert not seleccion.es_analizable("Storage/framework/a.php")
    assert not seleccion.es_analizable("bootstrap/cache/services.php")
    assert seleccion.es_analizable("app/Livewire/Storage/Show.php")
    assert seleccion.es_analizable("app/Services/Storage/StoredFiles.php")
    assert not seleccion.es_analizable("app/Modulo/tests/Prueba.php")
    assert not seleccion.es_analizable("vendor/a/b.php")


def test_ruta_segura_acepta_dos_puntos_en_un_nombre():
    assert es_ruta_segura("a:b.txt")
    assert not es_ruta_segura("C:/Windows/a.php")
    assert not es_ruta_segura("C:")


def test_api_solo_lee_los_archivos_analizables():
    """El backend no carga en memoria los archivos que va a descartar."""
    import asyncio
    from io import BytesIO

    from starlette.datastructures import UploadFile

    from app.api.analisis import _leer_analizables

    def subido(ruta, texto):
        return UploadFile(BytesIO(texto), filename=ruta)

    subidos = [
        subido("p/app/A.php", b"<?php"),
        subido("p/node_modules/x/grande.js", b"x" * 1000),
        subido("p/app/Services/Storage/B.php", b"<?php"),
    ]
    leidos = asyncio.run(_leer_analizables(subidos))
    assert [a.ruta for a in leidos] == ["p/app/A.php", "p/node_modules/x/grande.js", "p/app/Services/Storage/B.php"]
    assert [len(a.contenido) for a in leidos] == [5, 0, 5]
