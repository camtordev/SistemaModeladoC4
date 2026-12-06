"""Pruebas del ciclo C5: historial, versiones, edición y descargas."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app.main import crear_app
from pruebas import generador_local
from pruebas.conftest import archivo, composer
from pruebas.test_c2_cliente import URL, analizador_activo


@pytest.fixture
def cliente(config_compartida, base_limpia):
    if not analizador_activo():
        pytest.skip("analizador no disponible")
    servidor, url = generador_local.iniciar()
    config = replace(config_compartida, url_analizador=URL, url_generador=url, url_base_datos=base_limpia)
    yield TestClient(crear_app(config))
    servidor.shutdown()


def cargar(cliente):
    archivos = [
        archivo("tienda/composer.json", composer()),
        archivo("tienda/app/Models/User.php", "<?php namespace App\\Models; class User {}"),
        archivo("tienda/.env.example", "DB_CONNECTION=pgsql"),
    ]
    respuesta = cliente.post("/analisis", files=[("archivos", (a.ruta, a.contenido)) for a in archivos])
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["id"]


def test_historial_y_detalle(cliente):
    analisis_id = cargar(cliente)
    cargar(cliente)
    historial = cliente.get("/analisis").json()
    assert [a["id"] for a in historial] == [2, 1]  # RF-19, más reciente primero
    detalle = cliente.get(f"/analisis/{analisis_id}").json()
    assert detalle["nombre_proyecto"] == "acme/tienda"
    assert {"Aplicación web", "Base de datos"} <= {e["nombre"] for e in detalle["elementos"]}
    assert detalle["elementos"][0]["evidencia"][0]["ruta"] == "composer.json"  # RF-11
    assert detalle["diagramas"]["contexto"]["numero"] == 1 and "<svg" in detalle["diagramas"]["contexto"]["svg"]


def test_edicion_valida_crea_version_2(cliente):
    analisis_id = cargar(cliente)
    base = f"/analisis/{analisis_id}/diagramas/contexto/versiones"
    codigo = cliente.get(base).json()[0]["codigo"].replace("@enduml", "' editado\n@enduml")
    respuesta = cliente.post(base, json={"codigo": codigo})
    assert respuesta.status_code == 201 and respuesta.json()["numero"] == 2  # RF-16, RF-18
    assert [v["origen"] for v in cliente.get(base).json()] == ["generado", "editado"]


def test_edicion_con_error_conserva_la_version(cliente):
    analisis_id = cargar(cliente)
    base = f"/analisis/{analisis_id}/diagramas/contenedor/versiones"
    respuesta = cliente.post(base, json={"codigo": '@startuml\nPerson(a, "A"\n@enduml'})
    assert respuesta.status_code == 422 and respuesta.json()["error"]  # RF-17
    assert len(cliente.get(base).json()) == 1


def test_descargas(cliente):
    analisis_id = cargar(cliente)
    base = f"/analisis/{analisis_id}/diagramas/contexto/versiones"
    version = cliente.get(base).json()[0]
    svg = cliente.get(f"{base}/1/svg")
    puml = cliente.get(f"{base}/1/puml")
    assert svg.headers["content-type"].startswith("image/svg+xml") and svg.text == version["svg"]  # RF-15
    assert puml.text == version["codigo"] and "attachment" in puml.headers["content-disposition"]
    assert cliente.get(f"{base}/9/svg").status_code == 404


def test_dos_ediciones_simultaneas_no_repiten_numero(cliente):
    """RF-18: dos ediciones a la vez reciben números distintos, no un error 500."""
    from concurrent.futures import ThreadPoolExecutor

    analisis_id = cargar(cliente)
    base = cliente.get(f"/analisis/{analisis_id}").json()["diagramas"]["contexto"]["codigo"]

    def editar(n):
        return cliente.post(
            f"/analisis/{analisis_id}/diagramas/contexto/versiones", json={"codigo": base + f"\n' edicion {n}\n"}
        ).status_code

    with ThreadPoolExecutor(4) as hilos:
        estados = list(hilos.map(editar, range(4)))
    assert estados == [201] * 4
    numeros = [v["numero"] for v in cliente.get(f"/analisis/{analisis_id}/diagramas/contexto/versiones").json()]
    assert numeros == [1, 2, 3, 4, 5]
