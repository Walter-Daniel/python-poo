"""Ejemplo 03: testear la API con TestClient.

Ejecuta:
    uv run pytest 08_testing/test_ejemplo_03_api.py -v
"""

from __future__ import annotations

from codigo_a_testear import crear_app
from fastapi.testclient import TestClient


def test_lista_vacia() -> None:
    cliente = TestClient(crear_app())
    respuesta = cliente.get("/productos")
    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_crear_producto() -> None:
    cliente = TestClient(crear_app())
    respuesta = cliente.post("/productos", json={"nombre": "Teclado", "precio": 49.9, "stock": 3})
    assert respuesta.status_code == 201
    assert respuesta.json() == {"id": 1, "nombre": "Teclado", "precio": 49.9, "stock": 3}


def test_validacion_de_entrada() -> None:
    cliente = TestClient(crear_app())
    respuesta = cliente.post("/productos", json={"nombre": "", "precio": -1})
    assert respuesta.status_code == 422


def test_vender_ok() -> None:
    cliente = TestClient(crear_app())
    cliente.post("/productos", json={"nombre": "Teclado", "precio": 10, "stock": 5})
    respuesta = cliente.post("/productos/1/vender", params={"cantidad": 2})
    assert respuesta.status_code == 200
    assert respuesta.json() == {"stock": 3}


def test_vender_sin_stock() -> None:
    cliente = TestClient(crear_app())
    cliente.post("/productos", json={"nombre": "Teclado", "precio": 10, "stock": 1})
    respuesta = cliente.post("/productos/1/vender", params={"cantidad": 5})
    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == "Stock insuficiente"


def test_vender_inexistente() -> None:
    cliente = TestClient(crear_app())
    respuesta = cliente.post("/productos/99/vender", params={"cantidad": 1})
    assert respuesta.status_code == 404


def test_cada_app_es_independiente() -> None:
    cliente_a = TestClient(crear_app())
    cliente_b = TestClient(crear_app())
    cliente_a.post("/productos", json={"nombre": "A", "precio": 1})
    assert cliente_b.get("/productos").json() == []
