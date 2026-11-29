"""Repositorios SQL (SQLAlchemy 2.0).

Simplificación didáctica: cada ``guardar`` hace commit. En producción la transacción
se maneja más arriba (Unit of Work) para agrupar varias operaciones.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from tienda.domain.excepciones import PedidoNoEncontrado, ProductoNoEncontrado
from tienda.domain.pedido import Pedido
from tienda.domain.producto import Producto
from tienda.infrastructure.mapeo import (
    aplicar_pedido,
    aplicar_producto,
    pedido_a_dominio,
    producto_a_dominio,
)
from tienda.infrastructure.modelos_orm import (
    LineaPedidoORM,
    PedidoORM,
    ProductoORM,
)


class RepositorioProductosSQL:
    def __init__(self, session: Session) -> None:
        self._session = session

    def guardar(self, producto: Producto) -> Producto:
        if producto.id is None:
            orm = ProductoORM(
                nombre=producto.nombre,
                precio_centavos=0,
                moneda=producto.precio.moneda,
                stock=producto.stock,
            )
            aplicar_producto(orm, producto)
            self._session.add(orm)
            self._session.commit()
            producto.id = orm.id
            return producto

        existente = self._session.get(ProductoORM, producto.id)
        if existente is None:
            raise ProductoNoEncontrado(producto.id)
        aplicar_producto(existente, producto)
        self._session.commit()
        return producto

    def obtener(self, producto_id: int) -> Producto | None:
        orm = self._session.get(ProductoORM, producto_id)
        return None if orm is None else producto_a_dominio(orm)

    def listar(self) -> list[Producto]:
        orms = self._session.scalars(select(ProductoORM).order_by(ProductoORM.id)).all()
        return [producto_a_dominio(orm) for orm in orms]


class RepositorioPedidosSQL:
    def __init__(self, session: Session) -> None:
        self._session = session

    def guardar(self, pedido: Pedido) -> Pedido:
        if pedido.id is None:
            orm = PedidoORM(cliente=pedido.cliente, estado=pedido.estado.value)
            for linea in pedido.lineas:
                orm.lineas.append(
                    LineaPedidoORM(
                        producto_id=linea.producto_id,
                        cantidad=linea.cantidad,
                        precio_centavos=int(linea.precio_unitario.cantidad * 100),
                        moneda=linea.precio_unitario.moneda,
                    )
                )
            self._session.add(orm)
            self._session.commit()
            pedido.id = orm.id
            return pedido

        pedido_id = pedido.id
        existente = self._session.get(PedidoORM, pedido_id)
        if existente is None:
            raise PedidoNoEncontrado(pedido_id)
        aplicar_pedido(existente, pedido)
        self._session.commit()
        return pedido

    def obtener(self, pedido_id: int) -> Pedido | None:
        orm = self._session.get(PedidoORM, pedido_id)
        return None if orm is None else pedido_a_dominio(orm)

    def listar(self) -> list[Pedido]:
        orms = self._session.scalars(select(PedidoORM).order_by(PedidoORM.id)).all()
        return [pedido_a_dominio(orm) for orm in orms]
