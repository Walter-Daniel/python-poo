"""Tests de referencia · 06 POO avanzada."""

from __future__ import annotations

from decimal import Decimal

import pytest
from sol_06 import (
    BaseFalsa,
    Carrito,
    Dinero,
    ErrorInventario,
    Historial,
    ProductoNoEncontrado,
    StockInsuficiente,
    Transaccion,
    vender,
)

D = Decimal


class TestInventario:
    def test_vender_ok(self) -> None:
        inventario = {"TECLADO": 5}
        assert vender(inventario, "TECLADO", 2) == 3
        assert inventario["TECLADO"] == 3

    def test_producto_inexistente(self) -> None:
        inventario = {"TECLADO": 5}
        with pytest.raises(ProductoNoEncontrado) as info:
            vender(inventario, "MONITOR", 1)
        assert info.value.sku == "MONITOR"
        assert str(info.value) == "Producto no encontrado: MONITOR"

    def test_stock_insuficiente(self) -> None:
        inventario = {"TECLADO": 2}
        with pytest.raises(StockInsuficiente) as info:
            vender(inventario, "TECLADO", 5)
        error = info.value
        assert (error.sku, error.disponible, error.solicitado) == ("TECLADO", 2, 5)
        assert "disponible 2, solicitado 5" in str(error)
        assert inventario["TECLADO"] == 2

    def test_cantidad_invalida(self) -> None:
        with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
            vender({"TECLADO": 5}, "TECLADO", 0)

    def test_base_comun(self) -> None:
        with pytest.raises(ErrorInventario):
            vender({}, "X", 1)

    def test_value_error_no_es_error_de_negocio(self) -> None:
        with pytest.raises(ValueError):
            try:
                vender({"X": 1}, "X", -1)
            except ErrorInventario:  # no debe atraparlo
                pytest.fail("ValueError no debe ser ErrorInventario")


class TestCarrito:
    def test_vacio(self) -> None:
        carrito = Carrito()
        assert len(carrito) == 0
        assert carrito.total == 0
        assert list(carrito) == []

    def test_len_iter_contains(self) -> None:
        carrito = Carrito()
        carrito.agregar("Teclado", 49.9)
        carrito.agregar("Mouse", 19.9)
        assert len(carrito) == 2
        assert list(carrito) == [("Teclado", 49.9), ("Mouse", 19.9)]
        assert "Teclado" in carrito
        assert "Monitor" not in carrito

    def test_coherencia_len_iter(self) -> None:
        carrito = Carrito()
        carrito.agregar("A", 1.0)
        assert len(carrito) == len(list(carrito))

    def test_getitem(self) -> None:
        carrito = Carrito()
        carrito.agregar("Teclado", 49.9)
        assert carrito[0] == ("Teclado", 49.9)
        with pytest.raises(IndexError):
            carrito[5]

    def test_total(self) -> None:
        carrito = Carrito()
        carrito.agregar("Teclado", 49.9)
        carrito.agregar("Mouse", 19.9)
        assert carrito.total == pytest.approx(69.8)


class TestTransaccion:
    def test_commit_sin_excepcion(self) -> None:
        db = BaseFalsa()
        with Transaccion(db) as conexion:
            conexion.datos["saldo"] -= 30
        assert db.datos["saldo"] == 70
        assert db.confirmado is True
        assert db.revertido is False

    def test_rollback_con_excepcion(self) -> None:
        db = BaseFalsa()
        with pytest.raises(RuntimeError, match="falló"), Transaccion(db) as conexion:
            conexion.datos["saldo"] = 0
            raise RuntimeError("falló")
        assert db.datos["saldo"] == 100
        assert db.revertido is True
        assert db.confirmado is False

    def test_no_suprime_la_excepcion(self) -> None:
        db = BaseFalsa()
        with pytest.raises(ValueError), Transaccion(db):
            raise ValueError("boom")


class TestDinero:
    def test_suma(self) -> None:
        assert Dinero(D("10")) + Dinero(D("5.5")) == Dinero(D("15.5"))

    def test_resta(self) -> None:
        assert Dinero(D("10")) - Dinero(D("3.25")) == Dinero(D("6.75"))

    def test_multiplicacion(self) -> None:
        assert Dinero(D("10")) * 3 == Dinero(D("30"))

    def test_operando_incompatible_devuelve_notimplemented(self) -> None:
        assert Dinero(D("10")).__add__("x") is NotImplemented

    def test_operando_incompatible_lanza_type_error(self) -> None:
        with pytest.raises(TypeError):
            Dinero(D("10")) + "x"  # type: ignore[operator]

    def test_monedas_distintas(self) -> None:
        with pytest.raises(ValueError, match="monedas distintas"):
            Dinero(D("1"), "EUR") + Dinero(D("1"), "USD")

    def test_resultado_negativo(self) -> None:
        with pytest.raises(ValueError, match="no puede ser negativa"):
            Dinero(D("5")) - Dinero(D("10"))

    def test_str(self) -> None:
        assert str(Dinero(D("10"))) == "10.00 EUR"


class TestHistorial:
    def test_vacio(self) -> None:
        historial = Historial()
        assert len(historial) == 0
        assert historial.ultimo is None
        assert list(historial) == []

    def test_secuencia(self) -> None:
        historial = Historial()
        for evento in ("creado", "confirmado", "enviado"):
            historial.agregar(evento)
        assert len(historial) == 3
        assert historial[0] == "creado"
        assert historial[-1] == "enviado"
        assert historial.ultimo == "enviado"
        assert list(historial) == ["creado", "confirmado", "enviado"]

    def test_rebanada(self) -> None:
        historial = Historial()
        for evento in ("a", "b", "c"):
            historial.agregar(evento)
        rebanada = historial[0:2]
        assert rebanada == ["a", "b"]
        rebanada.append("x")
        assert len(historial) == 3

    def test_indice_invalido(self) -> None:
        with pytest.raises(IndexError):
            Historial()[99]
