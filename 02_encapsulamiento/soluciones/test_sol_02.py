"""Tests de referencia · 02 Encapsulamiento."""

from __future__ import annotations

import pytest
from sol_02 import Carrito, Cuenta, Password, Producto, Rango


class TestProducto:
    def test_precio_invalido(self) -> None:
        with pytest.raises(ValueError, match="precio debe ser mayor que cero"):
            Producto("Teclado", 0)

    def test_stock_no_puede_ser_negativo(self) -> None:
        with pytest.raises(ValueError, match="stock no puede ser negativo"):
            Producto("Teclado", 10, -1)

    def test_vender_descuenta(self) -> None:
        producto = Producto("Teclado", 10, 5)
        assert producto.vender(2) == 3

    def test_vender_sin_stock_no_modifica(self) -> None:
        producto = Producto("Teclado", 10, 5)
        with pytest.raises(ValueError, match="Stock insuficiente"):
            producto.vender(6)
        assert producto.stock == 5

    def test_cantidad_invalida(self) -> None:
        producto = Producto("Teclado", 10, 5)
        with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
            producto.vender(0)
        with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
            producto.reponer(-1)

    def test_reponer(self) -> None:
        producto = Producto("Teclado", 10, 5)
        assert producto.reponer(3) == 8

    def test_valor_inventario(self) -> None:
        assert Producto("Teclado", 10.0, 3).valor_inventario == pytest.approx(30.0)

    def test_repr(self) -> None:
        assert repr(Producto("Teclado", 10.0, 3)) == (
            "Producto(nombre='Teclado', precio=10.0, stock=3)"
        )


class TestRango:
    def test_inicio_mayor_que_fin(self) -> None:
        with pytest.raises(ValueError, match="inicio no puede ser mayor"):
            Rango(5, 1)

    def test_longitud(self) -> None:
        assert Rango(1, 5).longitud == 4

    def test_contiene(self) -> None:
        rango = Rango(1, 5)
        assert rango.contiene(1) is True
        assert rango.contiene(5) is True
        assert rango.contiene(3) is True
        assert rango.contiene(6) is False
        assert rango.contiene(0) is False

    def test_solo_lectura(self) -> None:
        with pytest.raises(AttributeError):
            Rango(1, 5).inicio = 0  # type: ignore[misc]

    def test_repr(self) -> None:
        assert repr(Rango(1, 5)) == "Rango(inicio=1, fin=5)"


class TestPassword:
    def test_valida_correcta(self) -> None:
        Password("Abcdef12")

    def test_demasiado_corta(self) -> None:
        with pytest.raises(ValueError, match="8 caracteres"):
            Password("Abc12")

    def test_sin_numero(self) -> None:
        with pytest.raises(ValueError, match="un número"):
            Password("Abcdefgh")

    def test_sin_mayuscula(self) -> None:
        with pytest.raises(ValueError, match="una mayúscula"):
            Password("abcdef12")

    def test_verificar(self) -> None:
        password = Password("Abcdef12")
        assert password.verificar("Abcdef12") is True
        assert password.verificar("otra") is False

    def test_no_se_puede_leer(self) -> None:
        with pytest.raises(AttributeError):
            _ = Password("Abcdef12").valor

    def test_repr_no_revela(self) -> None:
        assert repr(Password("Abcdef12")) == "Password(********)"


class TestCarrito:
    def test_vacio(self) -> None:
        carrito = Carrito()
        assert carrito.esta_vacio is True
        assert carrito.cantidad_items == 0
        assert carrito.total == 0

    def test_agregar_y_total(self) -> None:
        carrito = Carrito()
        carrito.agregar("Teclado", 49.9)
        carrito.agregar("Mouse", 19.9)
        assert carrito.cantidad_items == 2
        assert carrito.esta_vacio is False
        assert carrito.total == pytest.approx(69.8)

    def test_items_es_tupla(self) -> None:
        carrito = Carrito()
        carrito.agregar("Teclado", 49.9)
        assert isinstance(carrito.items, tuple)
        with pytest.raises(AttributeError):
            carrito.items.append(("Gratis", 0.0))  # type: ignore[attr-defined]

    def test_precio_invalido(self) -> None:
        with pytest.raises(ValueError, match="precio debe ser mayor que cero"):
            Carrito().agregar("Teclado", 0)

    def test_quitar(self) -> None:
        carrito = Carrito()
        carrito.agregar("Teclado", 49.9)
        carrito.agregar("Mouse", 19.9)
        carrito.quitar("Teclado")
        assert carrito.items == (("Mouse", 19.9),)

    def test_quitar_inexistente(self) -> None:
        with pytest.raises(ValueError, match="no está en el carrito"):
            Carrito().quitar("Monitor")


class TestCuenta:
    def test_saldo_inicial_negativo(self) -> None:
        with pytest.raises(ValueError, match="saldo inicial no puede ser negativo"):
            Cuenta("Ana", -1)

    def test_historial_inicial(self) -> None:
        assert Cuenta("Ana", 100.0).historial == (("saldo_inicial", 100.0),)

    def test_historial_completo(self) -> None:
        cuenta = Cuenta("Ana", 100.0)
        cuenta.depositar(50.0)
        cuenta.retirar(30.0)
        assert cuenta.historial == (
            ("saldo_inicial", 100.0),
            ("deposito", 50.0),
            ("retiro", 30.0),
        )
        assert cuenta.saldo == pytest.approx(120.0)

    def test_saldo_solo_lectura(self) -> None:
        with pytest.raises(AttributeError):
            Cuenta("Ana", 100.0).saldo = 0  # type: ignore[misc]

    def test_retiro_invalido_no_modifica(self) -> None:
        cuenta = Cuenta("Ana", 100.0)
        with pytest.raises(ValueError, match="Saldo insuficiente"):
            cuenta.retirar(101)
        assert cuenta.saldo == pytest.approx(100.0)

    def test_transferir(self) -> None:
        origen = Cuenta("Ana", 100.0)
        destino = Cuenta("Luis", 10.0)
        origen.transferir(destino, 40.0)
        assert origen.saldo == pytest.approx(60.0)
        assert destino.saldo == pytest.approx(50.0)

    def test_transferir_sin_saldo_no_toca_destino(self) -> None:
        origen = Cuenta("Ana", 100.0)
        destino = Cuenta("Luis", 10.0)
        with pytest.raises(ValueError, match="Saldo insuficiente"):
            origen.transferir(destino, 500.0)
        assert origen.saldo == pytest.approx(100.0)
        assert destino.saldo == pytest.approx(10.0)

    def test_repr(self) -> None:
        assert repr(Cuenta("Ana", 100.0)) == "Cuenta(titular='Ana', saldo=100.0)"
