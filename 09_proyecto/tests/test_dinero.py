"""Tests del value object Dinero."""

from decimal import Decimal

import pytest

from tienda.domain.dinero import Dinero
from tienda.domain.excepciones import MonedaIncompatible

D = Decimal


class TestConstruccion:
    def test_normaliza_a_dos_decimales(self) -> None:
        assert Dinero(D("10.505")).cantidad == D("10.51")

    def test_normaliza_moneda(self) -> None:
        assert Dinero(D("1"), "eur").moneda == "EUR"

    def test_cantidad_negativa(self) -> None:
        with pytest.raises(ValueError, match="no puede ser negativa"):
            Dinero(D("-1"))

    def test_moneda_vacia(self) -> None:
        with pytest.raises(ValueError, match="moneda no puede estar vacía"):
            Dinero(D("1"), "   ")

    def test_cero(self) -> None:
        assert Dinero.cero().es_cero is True
        assert Dinero.cero("usd") == Dinero(D("0"), "USD")

    def test_inmutable(self) -> None:
        with pytest.raises(AttributeError):
            Dinero(D("10")).cantidad = D("20")  # type: ignore[misc]


class TestAritmetica:
    def test_suma(self) -> None:
        assert Dinero(D("10")) + Dinero(D("5.5")) == Dinero(D("15.50"))

    def test_resta(self) -> None:
        assert Dinero(D("10")) - Dinero(D("3.25")) == Dinero(D("6.75"))

    def test_multiplicacion_entera(self) -> None:
        assert Dinero(D("19.90")) * 3 == Dinero(D("59.70"))

    def test_multiplicacion_decimal(self) -> None:
        assert Dinero(D("100")) * D("0.9") == Dinero(D("90.00"))

    def test_moneda_incompatible(self) -> None:
        with pytest.raises(MonedaIncompatible, match="EUR y USD"):
            Dinero(D("1"), "EUR") + Dinero(D("1"), "USD")

    def test_operando_incompatible(self) -> None:
        assert Dinero(D("1")).__add__("1") is NotImplemented
        with pytest.raises(TypeError):
            Dinero(D("1")) + "1"  # type: ignore[operator]

    def test_resultado_negativo(self) -> None:
        with pytest.raises(ValueError, match="no puede ser negativa"):
            Dinero(D("5")) - Dinero(D("10"))

    def test_str(self) -> None:
        assert str(Dinero(D("10"), "eur")) == "10.00 EUR"

    def test_hash_y_clave(self) -> None:
        cache = {Dinero(D("10")): "ok"}
        assert cache[Dinero(D("10.00"))] == "ok"
