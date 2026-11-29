"""Suite de referencia · 08 Testing.

Compara con la tuya, no la copies antes de intentarlo.
"""

from __future__ import annotations

import pytest
from codigo_a_testear import (
    Cuenta,
    Producto,
    RepoMemoria,
    ServicioProductos,
    crear_app,
    dividir,
    es_mayor_de_edad,
)
from fastapi.testclient import TestClient


# --- 1 -------------------------------------------------------------------
@pytest.mark.parametrize(
    ("edad", "esperado"),
    [(0, False), (17, False), (18, True), (19, True), (65, True), (100, True)],
    ids=["bebé", "menor", "justo-18", "adulto", "mayor", "centenario"],
)
def test_es_mayor_de_edad(edad: int, esperado: bool) -> None:
    assert es_mayor_de_edad(edad) is esperado


# --- 2 -------------------------------------------------------------------
@pytest.mark.parametrize(
    ("a", "b", "esperado"),
    [(10, 2, 5.0), (1, 4, 0.25), (-9, 3, -3.0), (0, 5, 0.0)],
)
def test_dividir(a: float, b: float, esperado: float) -> None:
    assert dividir(a, b) == pytest.approx(esperado)


def test_dividir_por_cero() -> None:
    with pytest.raises(ZeroDivisionError, match="No se puede dividir por cero"):
        dividir(1, 0)


# --- 3 -------------------------------------------------------------------
@pytest.fixture
def cuenta() -> Cuenta:
    return Cuenta("Ana", 100.0)


def test_depositar(cuenta: Cuenta) -> None:
    assert cuenta.depositar(50) == pytest.approx(150.0)


def test_retirar(cuenta: Cuenta) -> None:
    assert cuenta.retirar(40) == pytest.approx(60.0)


@pytest.mark.parametrize("monto", [0, -1])
def test_montos_invalidos(cuenta: Cuenta, monto: float) -> None:
    with pytest.raises(ValueError, match="mayor que cero"):
        cuenta.depositar(monto)
    with pytest.raises(ValueError, match="mayor que cero"):
        cuenta.retirar(monto)


def test_saldo_insuficiente_no_modifica(cuenta: Cuenta) -> None:
    with pytest.raises(ValueError, match="Saldo insuficiente"):
        cuenta.retirar(101)
    assert cuenta.saldo == pytest.approx(100.0)


# --- 4 -------------------------------------------------------------------
def test_crear_asigna_ids(servicio: ServicioProductos) -> None:
    assert servicio.crear("Teclado", 10).id == 1
    assert servicio.crear("Mouse", 5).id == 2


def test_listar_vacio(servicio: ServicioProductos) -> None:
    assert servicio.listar() == []


def test_obtener_inexistente(servicio: ServicioProductos) -> None:
    with pytest.raises(LookupError, match="Producto no encontrado: 9"):
        servicio.obtener(9)


def test_vender_ok(servicio: ServicioProductos) -> None:
    servicio.crear("Teclado", 10, stock=5)
    assert servicio.vender(1, 2) == 3


def test_vender_sin_stock_no_guarda() -> None:
    class RepoEspia(RepoMemoria):
        def __init__(self) -> None:
            super().__init__()
            self.guardados: list[int] = []

        def guardar(self, producto: Producto) -> None:
            self.guardados.append(producto.id)
            super().guardar(producto)

    repo = RepoEspia()
    servicio = ServicioProductos(repo)
    servicio.crear("Teclado", 10, stock=1)
    repo.guardados.clear()

    with pytest.raises(ValueError, match="Stock insuficiente"):
        servicio.vender(1, 2)

    assert repo.guardados == []
    assert servicio.obtener(1).stock == 1


@pytest.mark.parametrize("cantidad", [0, -1])
def test_vender_cantidad_invalida(servicio: ServicioProductos, cantidad: int) -> None:
    servicio.crear("Teclado", 10, stock=5)
    with pytest.raises(ValueError, match="mayor que cero"):
        servicio.vender(1, cantidad)


# --- 5 -------------------------------------------------------------------
def test_api_lista_vacia() -> None:
    respuesta = TestClient(crear_app()).get("/productos")
    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_api_crear() -> None:
    cliente = TestClient(crear_app())
    respuesta = cliente.post("/productos", json={"nombre": "Teclado", "precio": 49.9, "stock": 3})
    assert respuesta.status_code == 201
    assert respuesta.json() == {"id": 1, "nombre": "Teclado", "precio": 49.9, "stock": 3}


def test_api_validacion() -> None:
    cliente = TestClient(crear_app())
    respuesta = cliente.post("/productos", json={"nombre": "", "precio": -1})
    assert respuesta.status_code == 422


def test_api_vender_ok() -> None:
    cliente = TestClient(crear_app())
    cliente.post("/productos", json={"nombre": "Teclado", "precio": 10, "stock": 5})
    respuesta = cliente.post("/productos/1/vender", params={"cantidad": 2})
    assert respuesta.status_code == 200
    assert respuesta.json() == {"stock": 3}


def test_api_vender_sin_stock() -> None:
    cliente = TestClient(crear_app())
    cliente.post("/productos", json={"nombre": "Teclado", "precio": 10, "stock": 1})
    respuesta = cliente.post("/productos/1/vender", params={"cantidad": 5})
    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == "Stock insuficiente"


def test_api_vender_inexistente() -> None:
    respuesta = TestClient(crear_app()).post("/productos/99/vender", params={"cantidad": 1})
    assert respuesta.status_code == 404


def test_apps_independientes() -> None:
    cliente_a = TestClient(crear_app())
    cliente_b = TestClient(crear_app())
    cliente_a.post("/productos", json={"nombre": "A", "precio": 1})
    assert cliente_b.get("/productos").json() == []
