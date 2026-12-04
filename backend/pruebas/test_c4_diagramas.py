"""Pruebas del ciclo C4: relaciones, código PlantUML y conversión a SVG."""

import os
import shutil

import pytest

from app.diagramas.generador import convertir_svg
from app.diagramas.plantuml import generar_contenedor, generar_contexto
from app.diagramas.relaciones import relaciones_contenedor, relaciones_contexto
from app.identificacion.servicio import identificar
from pruebas import generador_local
from pruebas.proyectos.ver import hechos_de

PROYECTOS = ["snipe-it", "pterodactyl", "coolify", "koel", "unit3d", "eventschedule"]
HAY_JAVA = shutil.which("java") and generador_local.JAR.exists()


@pytest.fixture(scope="module")
def url_generador():
    if os.environ.get("URL_GENERADOR"):
        yield os.environ["URL_GENERADOR"]
        return
    if not HAY_JAVA:
        pytest.skip("No hay servidor de PlantUML ni plantuml.jar")
    servidor, url = generador_local.iniciar()
    yield url
    servidor.shutdown()


def nombres(relaciones):
    return {(a.nombre, b.nombre, d) for a, b, d in relaciones}


def test_relaciones_contexto_entrante_y_saliente():
    r = identificar(hechos_de("pterodactyl"))
    rel = nombres(relaciones_contexto(r))
    assert ("Usuario", "pterodactyl/panel", "Usa") in rel
    assert ("Aplicación cliente de la API", "pterodactyl/panel", "Envía datos a") in rel
    assert ("pterodactyl/panel", "Wings", "Usa") in rel


def test_relaciones_contenedor_tabla_33():
    rel = nombres(relaciones_contenedor(identificar(hechos_de("pterodactyl"))))
    assert ("Usuario", "Aplicación del lado del cliente", "Usa") in rel
    assert ("Aplicación del lado del cliente", "Aplicación web", "Llama a la API") in rel
    assert ("Worker de colas", "Base de datos", "Lee y escribe") in rel
    assert ("Planificador de tareas", "Servidor redis", "Encola trabajos") in rel
    assert ("Aplicación web", "Mailgun", "Usa") in rel


def test_codigo_contexto_y_opcionales():
    codigo = generar_contexto(identificar(hechos_de("pterodactyl")))
    assert codigo.startswith("@startuml\n!include <C4/C4_Context>")
    assert "System_Ext(" in codigo and '"Wings", "", $tags="opcional")' in codigo
    assert "Boundary(" not in codigo  # 12 externos: sin agrupar


def test_r1_16_agrupa_mas_de_20_externos():
    codigo = generar_contexto(identificar(hechos_de("coolify")))
    assert codigo.count("Boundary(tipo") == 4
    assert codigo.count('Rel(sis0_coollabsio_coolify, tipo3, "Usa")') == 1


@pytest.mark.parametrize("nombre", PROYECTOS)
def test_los_diagramas_se_convierten_sin_errores(nombre, url_generador):
    r = identificar(hechos_de(nombre))
    for codigo in (generar_contexto(r), generar_contenedor(r)):
        conversion = convertir_svg(codigo, url_generador)
        assert conversion.error is None and conversion.svg.lstrip().startswith("<")


def test_codigo_con_error_informa_la_linea(url_generador):
    conversion = convertir_svg('@startuml\n!include <C4/C4_Context>\nPerson(a, "A"\nfoo bar\n@enduml\n', url_generador)
    assert conversion.svg is None and conversion.error and conversion.linea is not None


def test_generador_caido_es_servicio_no_disponible():
    from app.diagramas.generador import convertir_svg
    from app.errores import ServicioNoDisponible

    with pytest.raises(ServicioNoDisponible):
        convertir_svg("@startuml\n@enduml\n", "http://127.0.0.1:9")


def test_servicio_caido_responde_502(config):
    """Un servicio interno caído no es un error 500 sin explicar."""
    from dataclasses import replace

    from fastapi.testclient import TestClient

    from app.main import crear_app

    cliente = TestClient(crear_app(replace(config, url_analizador="http://127.0.0.1:9")))
    archivos = [("archivos", ("p/composer.json", b"{}")), ("archivos", ("p/app/A.php", b"<?php"))]
    respuesta = cliente.post("/analisis", files=archivos)
    assert respuesta.status_code == 502 and "analizador" in respuesta.json()["detail"]
