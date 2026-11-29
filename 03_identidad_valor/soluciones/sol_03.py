"""Soluciones de referencia · 03 Identidad y valor."""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

CENTIMOS = Decimal("0.01")
PATRON_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


@dataclass(frozen=True, slots=True)
class Dinero:
    cantidad: Decimal
    moneda: str = "EUR"

    def __post_init__(self) -> None:
        if self.cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
        normalizada = self.cantidad.quantize(CENTIMOS, rounding=ROUND_HALF_UP)
        object.__setattr__(self, "cantidad", normalizada)
        object.__setattr__(self, "moneda", self.moneda.upper())

    def __add__(self, otro: Dinero) -> Dinero:
        if not isinstance(otro, Dinero):
            return NotImplemented
        self._verificar_moneda(otro)
        return Dinero(self.cantidad + otro.cantidad, self.moneda)

    def __sub__(self, otro: Dinero) -> Dinero:
        if not isinstance(otro, Dinero):
            return NotImplemented
        self._verificar_moneda(otro)
        return Dinero(self.cantidad - otro.cantidad, self.moneda)

    def __mul__(self, factor: int | Decimal) -> Dinero:
        if not isinstance(factor, (int, Decimal)):
            return NotImplemented
        return Dinero(self.cantidad * factor, self.moneda)

    def _verificar_moneda(self, otro: Dinero) -> None:
        if self.moneda != otro.moneda:
            raise ValueError("No se pueden operar monedas distintas")

    @property
    def es_cero(self) -> bool:
        return self.cantidad == 0

    def __str__(self) -> str:
        return f"{self.cantidad:.2f} {self.moneda}"


@dataclass(frozen=True, slots=True)
class Email:
    valor: str

    def __post_init__(self) -> None:
        normalizado = self.valor.strip().lower()
        if not PATRON_EMAIL.fullmatch(normalizado):
            raise ValueError("Email inválido")
        object.__setattr__(self, "valor", normalizado)


@dataclass(eq=False)
class Producto:
    id: int
    nombre: str
    precio: Decimal

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Producto):
            return NotImplemented
        return self.id == otro.id

    def __hash__(self) -> int:
        return hash(self.id)


class EstadoPedido(StrEnum):
    BORRADOR = "borrador"
    CONFIRMADO = "confirmado"
    ENVIADO = "enviado"
    ENTREGADO = "entregado"
    CANCELADO = "cancelado"


TRANSICIONES: dict[EstadoPedido, set[EstadoPedido]] = {
    EstadoPedido.BORRADOR: {EstadoPedido.CONFIRMADO, EstadoPedido.CANCELADO},
    EstadoPedido.CONFIRMADO: {EstadoPedido.ENVIADO, EstadoPedido.CANCELADO},
    EstadoPedido.ENVIADO: {EstadoPedido.ENTREGADO},
    EstadoPedido.ENTREGADO: set(),
    EstadoPedido.CANCELADO: set(),
}


def puede_transicionar(actual: EstadoPedido, nuevo: EstadoPedido) -> bool:
    return nuevo in TRANSICIONES[actual]


@dataclass(frozen=True, slots=True)
class LineaPedido:
    producto_id: int
    cantidad: int
    precio_unitario: Decimal

    def __post_init__(self) -> None:
        if self.cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        if self.precio_unitario < 0:
            raise ValueError("El precio no puede ser negativo")

    @property
    def subtotal(self) -> Decimal:
        return (self.cantidad * self.precio_unitario).quantize(CENTIMOS, rounding=ROUND_HALF_UP)

    def con_cantidad(self, nueva: int) -> LineaPedido:
        return LineaPedido(self.producto_id, nueva, self.precio_unitario)
