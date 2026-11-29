"""Schemas de entrada y salida (DTO).

Nunca se expone una entidad de dominio ni un modelo ORM directamente.
"""

from decimal import Decimal

from pydantic import BaseModel, Field

from tienda.domain.dinero import Dinero
from tienda.domain.pedido import LineaPedido, Pedido
from tienda.domain.producto import Producto


class ProductoIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=120)
    precio: Decimal = Field(gt=0)
    moneda: str = Field(default="EUR", min_length=3, max_length=3)
    stock: int = Field(default=0, ge=0)


class ProductoOut(BaseModel):
    id: int
    nombre: str
    precio: Decimal
    moneda: str
    stock: int


class ReponerIn(BaseModel):
    cantidad: int = Field(gt=0)


class PedidoIn(BaseModel):
    cliente: str = Field(min_length=1, max_length=200)


class AgregarLineaIn(BaseModel):
    producto_id: int = Field(gt=0)
    cantidad: int = Field(gt=0)


class LineaOut(BaseModel):
    producto_id: int
    cantidad: int
    precio_unitario: Decimal
    subtotal: Decimal


class PedidoOut(BaseModel):
    id: int
    cliente: str
    estado: str
    lineas: list[LineaOut]
    subtotal: Decimal
    total: Decimal
    moneda: str


class TotalOut(BaseModel):
    cantidad: Decimal
    moneda: str


def _id(valor: int | None, entidad: str) -> int:
    if valor is None:
        raise ValueError(f"{entidad} sin id: no debería llegar a la API sin persistir")
    return valor


def a_producto_out(producto: Producto) -> ProductoOut:
    return ProductoOut(
        id=_id(producto.id, "Producto"),
        nombre=producto.nombre,
        precio=producto.precio.cantidad,
        moneda=producto.precio.moneda,
        stock=producto.stock,
    )


def a_linea_out(linea: LineaPedido) -> LineaOut:
    return LineaOut(
        producto_id=linea.producto_id,
        cantidad=linea.cantidad,
        precio_unitario=linea.precio_unitario.cantidad,
        subtotal=linea.subtotal.cantidad,
    )


def a_pedido_out(pedido: Pedido, total: Dinero) -> PedidoOut:
    moneda = pedido.lineas[0].precio_unitario.moneda if pedido.lineas else "EUR"
    return PedidoOut(
        id=_id(pedido.id, "Pedido"),
        cliente=pedido.cliente,
        estado=pedido.estado.value,
        lineas=[a_linea_out(linea) for linea in pedido.lineas],
        subtotal=pedido.total.cantidad,
        total=total.cantidad,
        moneda=moneda,
    )
