"""Tests de referencia · 01 Fundamentos.

Ejecuta:
    uv run pytest 01_fundamentos
"""

from __future__ import annotations



import pytest
from mi_solucion import (
    ContadorInstancias,
    CuentaBancaria,
    Producto,
    Rectangulo,
    Termometro,
)


class TestTermometro:
    def test_conversion_a_fahrenheit(self) -> None:
        assert Termometro(25).a_fahrenheit() == pytest.approx(77.0)

    def test_conversion_a_kelvin(self) -> None:
        assert Termometro(0).a_kelvin() == pytest.approx(273.15)

    def test_desde_fahrenheit(self) -> None:
        assert Termometro.desde_fahrenheit(32).celsius == pytest.approx(0.0)

    def test_desde_kelvin(self) -> None:
        assert Termometro.desde_kelvin(300).celsius == pytest.approx(26.85)

    def test_repr(self) -> None:
        assert repr(Termometro(25.0)) == "Termometro(celsius=25.0)"


class TestProducto:
    def test_valor_inventario(self) -> None:
        assert Producto("Teclado", 10.0, 3).valor_inventario() == pytest.approx(30.0)

    def test_hay_stock(self) -> None:
        producto = Producto("Teclado", 10.0, 3)
        assert producto.hay_stock(3) is True
        assert producto.hay_stock(4) is False
        assert producto.hay_stock(0) is True

    def test_desde_dict_con_stock(self) -> None:
        producto = Producto.desde_dict({"nombre": "Mouse", "precio": 19.9, "stock": 5})
        assert producto.stock == 5
        assert producto.precio == pytest.approx(19.9)

    def test_desde_dict_sin_stock_usa_cero(self) -> None:
        producto = Producto.desde_dict({"nombre": "Mouse", "precio": 19.9})
        assert producto.stock == 0

    def test_repr(self) -> None:
        esperado = "Producto(nombre='Teclado', precio=49.9, stock=3)"
        assert repr(Producto("Teclado", 49.9, 3)) == esperado


class TestContadorInstancias:
    def setup_method(self) -> None:
        ContadorInstancias.reiniciar()

    def test_cuenta_instancias(self) -> None:
        ContadorInstancias()
        ContadorInstancias()
        ContadorInstancias()
        assert ContadorInstancias.total_creados() == 3

    def test_no_crea_atributo_de_instancia(self) -> None:
        instancia = ContadorInstancias()
        assert "_total" not in instancia.__dict__

    def test_reiniciar(self) -> None:
        ContadorInstancias()
        ContadorInstancias.reiniciar()
        assert ContadorInstancias.total_creados() == 0


class TestRectangulo:
    def test_area_y_perimetro(self) -> None:
        rectangulo = Rectangulo(4, 3)
        assert rectangulo.area() == 12
        assert rectangulo.perimetro() == 14

    def test_es_cuadrado(self) -> None:
        assert Rectangulo.cuadrado(3).es_cuadrado() is True
        assert Rectangulo(4, 3).es_cuadrado() is False

    def test_cuadrado(self) -> None:
        assert Rectangulo.cuadrado(3).area() == 9

    def test_escalar_devuelve_nuevo_y_no_muta(self) -> None:
        original = Rectangulo(4, 3)
        escalado = original.escalar(2)
        assert escalado is not original
        assert escalado.area() == 48
        assert original.area() == 12

    def test_repr(self) -> None:
        assert repr(Rectangulo(4.0, 3.0)) == "Rectangulo(base=4.0, altura=3.0)"


class TestCuentaBancaria:
    def test_depositar(self) -> None:
        cuenta = CuentaBancaria("Ana", 100.0)
        assert cuenta.depositar(50.0) == pytest.approx(150.0)

    def test_retirar(self) -> None:
        cuenta = CuentaBancaria("Ana", 100.0)
        assert cuenta.retirar(40.0) == pytest.approx(60.0)

    def test_monto_invalido(self) -> None:
        cuenta = CuentaBancaria("Ana", 100.0)
        with pytest.raises(ValueError, match="mayor que cero"):
            cuenta.depositar(0)

    def test_saldo_insuficiente_no_modifica(self) -> None:
        cuenta = CuentaBancaria("Ana", 100.0)
        with pytest.raises(ValueError, match="Saldo insuficiente"):
            cuenta.retirar(101.0)
        assert cuenta.saldo == pytest.approx(100.0)

    def test_monto_valido(self) -> None:
        assert CuentaBancaria.es_monto_valido(10) is True
        assert CuentaBancaria.es_monto_valido(-1) is False

    def test_repr(self) -> None:
        assert repr(CuentaBancaria("Ana", 100.0)) == "CuentaBancaria(titular='Ana', saldo=100.0)"
