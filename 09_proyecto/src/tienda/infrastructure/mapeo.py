"""Mapeo explícito entre ORM y dominio.

El ORM nunca sale de esta capa: la API y el dominio trabajan con objetos de dominio.
"""

from decimal import Decimal

from tienda.domain.dinero import Dinero
from tienda.domain.estado_pedido import EstadoPedido
from tienda.domain.pedido import LineaPedido, Pedido
from tienda.domain.producto import Producto
from tienda.infrastructure.modelos_orm import (
    LineaPedidoORM,
    PedidoORM,
    ProductoORM,
)


def a_centavos(dinero: Dinero) -> int:
    return int((dinero.cantidad * 100).to_integral_value())


def desde_centavos(centavos: int, moneda: str) -> Dinero:
    return Dinero(Decimal(centavos) / Decimal("100"), moneda)


# --- productos ------------------------------------------------------------
def producto_a_dominio(orm: ProductoORM) -> Producto:
    return Producto(
        id=orm.id,
        nombre=orm.nombre,
        precio=desde_centavos(orm.precio_centavos, orm.moneda),
        stock=orm.stock,
    )


def aplicar_producto(orm: ProductoORM, producto: Producto) -> None:
    orm.nombre = producto.nombre
    orm.precio_centavos = a_centavos(producto.precio)
    orm.moneda = producto.precio.moneda
    orm.stock = producto.stock


# --- pedidos --------------------------------------------------------------
def linea_a_dominio(orm: LineaPedidoORM) -> LineaPedido:
    return LineaPedido(
        producto_id=orm.producto_id,
        cantidad=orm.cantidad,
        precio_unitario=desde_centavos(orm.precio_centavos, orm.moneda),
    )


def pedido_a_dominio(orm: PedidoORM) -> Pedido:
    return Pedido(
        id=orm.id,
        cliente=orm.cliente,
        lineas=[linea_a_dominio(linea) for linea in orm.lineas],
        estado=EstadoPedido(orm.estado),
    )


def aplicar_pedido(orm: PedidoORM, pedido: Pedido) -> None:
    orm.cliente = pedido.cliente
    orm.estado = pedido.estado.value
    orm.lineas.clear()
    for linea in pedido.lineas:
        orm.lineas.append(
            LineaPedidoORM(
                producto_id=linea.producto_id,
                cantidad=linea.cantidad,
                precio_centavos=a_centavos(linea.precio_unitario),
                moneda=linea.precio_unitario.moneda,
            )
        )
