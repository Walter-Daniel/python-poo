"""Dependencias de FastAPI: composition root por request."""

from decimal import Decimal
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from tienda.application.puertos import RepositorioPedidos, RepositorioProductos
from tienda.application.servicio_pedidos import ServicioPedidos
from tienda.application.servicio_productos import ServicioProductos
from tienda.domain.descuentos import DescuentoPorVolumen
from tienda.domain.dinero import Dinero
from tienda.infrastructure.db import get_session
from tienda.infrastructure.repos_sql import (
    RepositorioPedidosSQL,
    RepositorioProductosSQL,
)


class NotificadorConsola:
    def __init__(self) -> None:
        self.enviados: list[tuple[str, str]] = []

    def enviar(self, destino: str, mensaje: str) -> None:
        self.enviados.append((destino, mensaje))


NOTIFICADOR = NotificadorConsola()
DESCUENTO = DescuentoPorVolumen(umbral=Dinero(Decimal("100")), porcentaje=Decimal("10"))

SessionDep = Annotated[Session, Depends(get_session)]


def get_repositorio_productos(session: SessionDep) -> RepositorioProductos:
    return RepositorioProductosSQL(session)


def get_repositorio_pedidos(session: SessionDep) -> RepositorioPedidos:
    return RepositorioPedidosSQL(session)


def get_servicio_productos(
    repo: Annotated[RepositorioProductos, Depends(get_repositorio_productos)],
) -> ServicioProductos:
    return ServicioProductos(repo)


def get_servicio_pedidos(
    pedidos: Annotated[RepositorioPedidos, Depends(get_repositorio_pedidos)],
    productos: Annotated[RepositorioProductos, Depends(get_repositorio_productos)],
) -> ServicioPedidos:
    return ServicioPedidos(
        pedidos=pedidos,
        productos=productos,
        descuento=DESCUENTO,
        notificador=NOTIFICADOR,
    )


ServicioProductosDep = Annotated[ServicioProductos, Depends(get_servicio_productos)]
ServicioPedidosDep = Annotated[ServicioPedidos, Depends(get_servicio_pedidos)]
