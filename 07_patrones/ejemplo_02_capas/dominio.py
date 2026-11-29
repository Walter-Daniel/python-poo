"""Dominio: reglas de negocio puras. No importa FastAPI ni SQLAlchemy."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import StrEnum


class EstadoPedido(StrEnum):
    BORRADOR = "borrador"
    CONFIRMADO = "confirmado"
    CANCELADO = "cancelado"


class ErrorDeTienda(Exception):
    """Base de los errores de negocio."""


class ProductoNoEncontrado(ErrorDeTienda):
    def __init__(self, producto_id: int) -> None:
        super().__init__(f"Producto no encontrado: {producto_id}")
        self.producto_id = producto_id


class PedidoNoEncontrado(ErrorDeTienda):
    def __init__(self, pedido_id: int) -> None:
        super().__init__(f"Pedido no encontrado: {pedido_id}")
        self.pedido_id = pedido_id


class StockInsuficiente(ErrorDeTienda):
    def __init__(self, producto_id: int, disponible: int, solicitado: int) -> None:
        super().__init__(
            f"Stock insuficiente para producto {producto_id}: "
            f"disponible {disponible}, solicitado {solicitado}"
        )
        self.producto_id = producto_id
        self.disponible = disponible
        self.solicitado = solicitado


class PedidoVacio(ErrorDeTienda):
    def __init__(self) -> None:
        super().__init__("El pedido no tiene líneas")


class TransicionInvalida(ErrorDeTienda):
    def __init__(self, actual: EstadoPedido, accion: str) -> None:
        super().__init__(f"No se puede {accion} un pedido en estado '{actual.value}'")
        self.actual = actual
        self.accion = accion


@dataclass
class Producto:
    id: int
    nombre: str
    precio: Decimal
    stock: int


@dataclass(frozen=True)
class LineaPedido:
    producto_id: int
    cantidad: int
    precio_unitario: Decimal

    def __post_init__(self) -> None:
        if self.cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")

    @property
    def subtotal(self) -> Decimal:
        return self.precio_unitario * self.cantidad


@dataclass
class Pedido:
    id: int
    cliente: str
    lineas: list[LineaPedido] = field(default_factory=list)
    estado: EstadoPedido = EstadoPedido.BORRADOR

    @property
    def total(self) -> Decimal:
        return sum((linea.subtotal for linea in self.lineas), start=Decimal("0"))

    def agregar(self, linea: LineaPedido) -> None:
        if self.estado is not EstadoPedido.BORRADOR:
            raise TransicionInvalida(self.estado, "modificar")
        self.lineas.append(linea)

    def confirmar(self) -> None:
        if self.estado is not EstadoPedido.BORRADOR:
            raise TransicionInvalida(self.estado, "confirmar")
        if not self.lineas:
            raise PedidoVacio
        self.estado = EstadoPedido.CONFIRMADO

    def cancelar(self) -> None:
        if self.estado not in (EstadoPedido.BORRADOR, EstadoPedido.CONFIRMADO):
            raise TransicionInvalida(self.estado, "cancelar")
        self.estado = EstadoPedido.CANCELADO
