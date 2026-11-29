"""Prueba de integración del ciclo C2: backend -> analizador (requiere el
analizador en ejecución; se omite si no responde)."""

import os

import httpx
import pytest

from app.carga.servicio import cargar_proyecto
from app.carga.temporal import eliminar_carpeta
from app.codigo.cliente import analizar_codigo
from pruebas.conftest import archivo, composer

URL = os.environ.get("URL_ANALIZADOR", "http://127.0.0.1:8081")


def analizador_activo():
    try:
        httpx.get(URL, timeout=1)
        return True
    except httpx.HTTPError:
        return False


@pytest.mark.skipif(not analizador_activo(), reason="analizador no disponible")
def test_backend_y_analizador(config_compartida):
    config = config_compartida
    proyecto = cargar_proyecto(
        [
            archivo("p/composer.json", composer()),
            archivo(
                "p/app/Http/Clima.php",
                "<?php namespace App\\Http; use Illuminate\\Support\\Facades\\Http;"
                " class Clima { function x() { Http::get('https://api.clima.com'); } }",
            ),
            archivo("p/app/Roto.php", "<?php class {"),
            archivo("p/resources/views/a.blade.php", "{{ $x }}"),
        ],
        config,
    )
    try:
        datos = analizar_codigo(proyecto, URL)
    finally:
        eliminar_carpeta(proyecto.carpeta)
    assert [a["ruta"] for a in datos["archivos"]] == ["app/Http/Clima.php"]
    assert datos["archivos"][0]["llamadas"][0]["nombre"] == "Illuminate\\Support\\Facades\\Http::get"
    assert datos["no_analizables"][0]["ruta"] == "app/Roto.php"


def test_analizador_caido_es_servicio_no_disponible(config, tmp_path):
    from app.errores import ServicioNoDisponible

    proyecto = cargar_proyecto([archivo("p/composer.json", composer()), archivo("p/app/A.php", "<?php")], config)
    with pytest.raises(ServicioNoDisponible):
        analizar_codigo(proyecto, "http://127.0.0.1:9")
