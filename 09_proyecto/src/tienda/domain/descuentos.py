"""Estrategias de descuento sobre un pedido."""

from decimal import Decimal
from typing import Protocol

from tienda.domain.dinero import Dinero
from tienda.domain.pedido import Pedido


class Descuento(Protocol):
    def aplicar(self, total: Dinero) -> Dinero: ...


class SinDescuento:
    def aplicar(self, total: Dinero) -> Dinero:
        return total


class DescuentoPorcentaje:
    def __init__(self, porcentaje: Decimal) -> None:
        if not Decimal("0") <= porcentaje <= Decimal("100"):
            raise ValueError("El porcentaje debe estar entre 0 y 100")
        self.porcentaje = porcentaje

    def aplicar(self, total: Dinero) -> Dinero:
        factor = (Decimal("100") - self.porcentaje) / Decimal("100")
        return total * factor


class DescuentoPorVolumen:
    """Aplica un porcentaje solo si el total alcanza el umbral."""

    def __init__(self, umbral: Dinero, porcentaje: Decimal) -> None:
        if umbral.cantidad < 0:
            raise ValueError("El umbral no puede ser negativo")
        if not Decimal("0") <= porcentaje <= Decimal("100"):
            raise ValueError("El porcentaje debe estar entre 0 y 100")
        self.umbral = umbral
        self.porcentaje = porcentaje

    def aplicar(self, total: Dinero) -> Dinero:
        if total.cantidad < self.umbral.cantidad:
            return total
        factor = (Decimal("100") - self.porcentaje) / Decimal("100")
        return total * factor


def total_con_descuento(pedido: Pedido, descuento: Descuento) -> Dinero:
    return descuento.aplicar(pedido.total)
