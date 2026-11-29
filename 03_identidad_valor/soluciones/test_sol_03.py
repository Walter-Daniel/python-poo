"""Tests de referencia · 03 Identidad y valor."""

from __future__ import annotations

from decimal import Decimal

import pytest
from sol_03 import (
    Dinero,
    Email,
    EstadoPedido,
    LineaPedido,
    Producto,
    puede_transicionar,
)

D = Decimal


class TestDinero:
    def test_normaliza_a_dos_decimales(self) -> None:
        assert Dinero(D("10.505")).cantidad == D("10.51")

    def test_normaliza_moneda(self) -> None:
        assert Dinero(D("1"), "eur").moneda == "EUR"

    def test_cantidad_negativa(self) -> None:
        with pytest.raises(ValueError, match="no puede ser negativa"):
            Dinero(D("-1"))

    def test_suma(self) -> None:
        assert Dinero(D("10")) + Dinero(D("5.5")) == Dinero(D("15.50"))

    def test_resta(self) -> None:
        assert Dinero(D("10")) - Dinero(D("3.25")) == Dinero(D("6.75"))

    def test_multiplicacion(self) -> None:
        assert Dinero(D("10")) * 3 == Dinero(D("30"))
        assert Dinero(D("10")) * D("1.5") == Dinero(D("15"))

    def test_monedas_distintas(self) -> None:
        with pytest.raises(ValueError, match="monedas distintas"):
            Dinero(D("1"), "EUR") + Dinero(D("1"), "USD")

    def test_es_cero(self) -> None:
        assert Dinero(D("0")).es_cero is True
        assert Dinero(D("0.01")).es_cero is False

    def test_str(self) -> None:
        assert str(Dinero(D("10"), "eur")) == "10.00 EUR"

    def test_hash_y_clave(self) -> None:
        cache = {Dinero(D("10")): "ok"}
        assert cache[Dinero(D("10.00"))] == "ok"

    def test_inmutable(self) -> None:
        with pytest.raises(AttributeError):
            Dinero(D("10")).cantidad = D("20")  # type: ignore[misc]


class TestEmail:
    def test_normaliza(self) -> None:
        assert Email("  Ana@Correo.COM ").valor == "ana@correo.com"

    @pytest.mark.parametrize("invalido", ["", "ana", "ana@", "ana@correo", "ana correo@x.com"])
    def test_invalidos(self, invalido: str) -> None:
        with pytest.raises(ValueError, match="Email inválido"):
            Email(invalido)

    def test_igualdad_por_valor(self) -> None:
        assert Email("ANA@x.com") == Email("ana@x.com")

    def test_inmutable(self) -> None:
        with pytest.raises(AttributeError):
            Email("ana@x.com").valor = "otro@x.com"  # type: ignore[misc]


class TestProducto:
    def test_igualdad_por_id(self) -> None:
        assert Producto(1, "Teclado", D("10")) == Producto(1, "Teclado gamer", D("99"))

    def test_distinto_id(self) -> None:
        assert Producto(1, "Teclado", D("10")) != Producto(2, "Teclado", D("10"))

    def test_comparacion_con_otro_tipo(self) -> None:
        assert Producto(1, "Teclado", D("10")) != "1"

    def test_set_colapsa_por_id(self) -> None:
        productos = {Producto(1, "A", D("1")), Producto(1, "B", D("2"))}
        assert len(productos) == 1

    def test_dict_por_id(self) -> None:
        stock = {Producto(1, "A", D("1")): 5}
        assert stock[Producto(1, "B", D("9"))] == 5

    def test_hash(self) -> None:
        assert hash(Producto(1, "A", D("1"))) == hash(1)


class TestEstados:
    @pytest.mark.parametrize(
        ("actual", "nuevo"),
        [
            (EstadoPedido.BORRADOR, EstadoPedido.CONFIRMADO),
            (EstadoPedido.BORRADOR, EstadoPedido.CANCELADO),
            (EstadoPedido.CONFIRMADO, EstadoPedido.ENVIADO),
            (EstadoPedido.CONFIRMADO, EstadoPedido.CANCELADO),
            (EstadoPedido.ENVIADO, EstadoPedido.ENTREGADO),
        ],
    )
    def test_transiciones_validas(self, actual: EstadoPedido, nuevo: EstadoPedido) -> None:
        assert puede_transicionar(actual, nuevo) is True

    @pytest.mark.parametrize(
        ("actual", "nuevo"),
        [
            (EstadoPedido.BORRADOR, EstadoPedido.ENVIADO),
            (EstadoPedido.ENVIADO, EstadoPedido.CANCELADO),
            (EstadoPedido.ENTREGADO, EstadoPedido.CANCELADO),
            (EstadoPedido.CANCELADO, EstadoPedido.CONFIRMADO),
        ],
    )
    def test_transiciones_invalidas(self, actual: EstadoPedido, nuevo: EstadoPedido) -> None:
        assert puede_transicionar(actual, nuevo) is False

    def test_valor_invalido(self) -> None:
        with pytest.raises(ValueError):
            EstadoPedido("pagado")

    def test_compara_con_str(self) -> None:
        assert EstadoPedido.ENVIADO == "enviado"


class TestLineaPedido:
    def test_subtotal(self) -> None:
        linea = LineaPedido(1, 3, D("19.90"))
        assert linea.subtotal == D("59.70")

    @pytest.mark.parametrize("cantidad", [0, -1])
    def test_cantidad_invalida(self, cantidad: int) -> None:
        with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
            LineaPedido(1, cantidad, D("10"))

    def test_precio_negativo(self) -> None:
        with pytest.raises(ValueError, match="precio no puede ser negativo"):
            LineaPedido(1, 1, D("-1"))

    def test_con_cantidad_no_muta(self) -> None:
        original = LineaPedido(1, 2, D("10"))
        nueva = original.con_cantidad(5)
        assert original.cantidad == 2
        assert nueva.cantidad == 5
        assert nueva.subtotal == D("50.00")

    def test_hashable(self) -> None:
        assert len({LineaPedido(1, 1, D("10")), LineaPedido(1, 1, D("10"))}) == 1
