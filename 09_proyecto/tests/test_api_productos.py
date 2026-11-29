"""Tests HTTP de productos."""

from fastapi.testclient import TestClient


def test_lista_vacia(cliente: TestClient) -> None:
    respuesta = cliente.get("/productos")
    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_crear_producto(cliente: TestClient) -> None:
    respuesta = cliente.post(
        "/productos",
        json={"nombre": "Teclado", "precio": "49.90", "moneda": "eur", "stock": 5},
    )
    assert respuesta.status_code == 201
    assert respuesta.json() == {
        "id": 1,
        "nombre": "Teclado",
        "precio": "49.90",
        "moneda": "EUR",
        "stock": 5,
    }


def test_listar_productos(cliente: TestClient, producto_teclado: dict[str, object]) -> None:
    respuesta = cliente.get("/productos")
    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 1
    assert respuesta.json()[0]["nombre"] == "Teclado"


def test_obtener_producto(cliente: TestClient, producto_teclado: dict[str, object]) -> None:
    respuesta = cliente.get("/productos/1")
    assert respuesta.status_code == 200
    assert respuesta.json()["id"] == producto_teclado["id"]


def test_obtener_inexistente(cliente: TestClient) -> None:
    respuesta = cliente.get("/productos/99")
    assert respuesta.status_code == 404
    assert respuesta.json() == {
        "detail": "Producto no encontrado: 99",
        "tipo": "ProductoNoEncontrado",
    }


def test_validacion_de_precio(cliente: TestClient) -> None:
    respuesta = cliente.post("/productos", json={"nombre": "X", "precio": "0"})
    assert respuesta.status_code == 422


def test_validacion_de_nombre(cliente: TestClient) -> None:
    respuesta = cliente.post("/productos", json={"nombre": "", "precio": "10"})
    assert respuesta.status_code == 422


def test_validacion_de_moneda(cliente: TestClient) -> None:
    respuesta = cliente.post("/productos", json={"nombre": "X", "precio": "10", "moneda": "EU"})
    assert respuesta.status_code == 422


def test_reponer_stock(cliente: TestClient, producto_teclado: dict[str, object]) -> None:
    respuesta = cliente.post("/productos/1/reponer", json={"cantidad": 3})
    assert respuesta.status_code == 200
    assert respuesta.json()["stock"] == 8


def test_reponer_cantidad_invalida(
    cliente: TestClient, producto_teclado: dict[str, object]
) -> None:
    respuesta = cliente.post("/productos/1/reponer", json={"cantidad": 0})
    assert respuesta.status_code == 422


def test_reponer_inexistente(cliente: TestClient) -> None:
    respuesta = cliente.post("/productos/99/reponer", json={"cantidad": 1})
    assert respuesta.status_code == 404
    assert respuesta.json()["tipo"] == "ProductoNoEncontrado"


def test_salud(cliente: TestClient) -> None:
    assert cliente.get("/salud").json() == {"estado": "ok"}
