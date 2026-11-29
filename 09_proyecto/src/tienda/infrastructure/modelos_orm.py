"""Modelos ORM. Son detalles de persistencia, no el dominio."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tienda.infrastructure.db import Base


class ProductoORM(Base):
    __tablename__ = "productos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(120))
    precio_centavos: Mapped[int]
    moneda: Mapped[str] = mapped_column(String(3), default="EUR")
    stock: Mapped[int] = mapped_column(default=0)


class PedidoORM(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cliente: Mapped[str] = mapped_column(String(200))
    estado: Mapped[str] = mapped_column(String(20), default="borrador")
    lineas: Mapped[list["LineaPedidoORM"]] = relationship(
        back_populates="pedido",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="LineaPedidoORM.id",
    )


class LineaPedidoORM(Base):
    __tablename__ = "lineas_pedido"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id", ondelete="CASCADE"))
    producto_id: Mapped[int] = mapped_column(ForeignKey("productos.id"))
    cantidad: Mapped[int]
    precio_centavos: Mapped[int]
    moneda: Mapped[str] = mapped_column(String(3), default="EUR")
    pedido: Mapped[PedidoORM] = relationship(back_populates="lineas")
