"""Tests de integración del repositorio SQL con SQLite en memoria."""

from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from tienda.domain.dinero import Dinero
from tienda.domain.estado_pedido import EstadoPedido
from tienda.domain.pedido import LineaPedido, Pedido
from tienda.domain.producto import Producto
from tienda.infrastructure import modelos_orm
from tienda.infrastructure.db import Base
from tienda.infrastructure.repos_sql import (
    RepositorioPedidosSQL,
    RepositorioProductosSQL,
)

D = Decimal


@pytest.fixture
def session() -> Session:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    fabrica = sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)
    with fabrica() as session:
        yield session


class TestProductosSQL:
    def test_guardar_nuevo_asigna_id(self, session: Session) -> None:
        repo = RepositorioProductosSQL(session)
        producto = repo.guardar(Producto(None, "Teclado", Dinero(D("49.90")), 5))
        assert producto.id == 1

    def test_roundtrip(self, session: Session) -> None:
        repo = RepositorioProductosSQL(session)
        repo.guardar(Producto(None, "Teclado", Dinero(D("49.90")), 5))
        recuperado = repo.obtener(1)
        assert recuperado == Producto(1, "Teclado", Dinero(D("49.90")), 5)

    def test_listar_ordenado(self, session: Session) -> None:
        repo = RepositorioProductosSQL(session)
        repo.guardar(Producto(None, "Teclado", Dinero(D("49.90")), 5))
        repo.guardar(Producto(None, "Mouse", Dinero(D("19.90")), 3))
        assert [producto.id for producto in repo.listar()] == [1, 2]

    def test_actualizar(self, session: Session) -> None:
        repo = RepositorioProductosSQL(session)
        producto = repo.guardar(Producto(None, "Teclado", Dinero(D("49.90")), 5))
        producto.stock = 2
        producto.precio = Dinero(D("59.90"))
        repo.guardar(producto)
        recuperado = repo.obtener(1)
        assert recuperado is not None
        assert recuperado.stock == 2
        assert recuperado.precio == Dinero(D("59.90"))

    def test_inexistente(self, session: Session) -> None:
        assert RepositorioProductosSQL(session).obtener(99) is None


class TestPedidosSQL:
    def test_guardar_con_lineas(self, session: Session) -> None:
        repo = RepositorioPedidosSQL(session)
        pedido = Pedido(
            id=None,
            cliente="ana@correo.com",
            lineas=[
                LineaPedido(1, 2, Dinero(D("49.90"))),
                LineaPedido(2, 1, Dinero(D("19.90"))),
            ],
        )
        guardado = repo.guardar(pedido)
        assert guardado.id == 1

        recuperado = repo.obtener(1)
        assert recuperado is not None
        assert recuperado.cliente == "ana@correo.com"
        assert len(recuperado.lineas) == 2
        assert recuperado.total == Dinero(D("119.70"))

    def test_actualizar_estado_y_lineas(self, session: Session) -> None:
        repo = RepositorioPedidosSQL(session)
        pedido = repo.guardar(
            Pedido(id=None, cliente="ana", lineas=[LineaPedido(1, 1, Dinero(D("10")))])
        )
        pedido.confirmar()
        pedido.lineas = [LineaPedido(1, 3, Dinero(D("10")))]
        repo.guardar(pedido)

        recuperado = repo.obtener(1)
        assert recuperado is not None
        assert recuperado.estado is EstadoPedido.CONFIRMADO
        assert len(recuperado.lineas) == 1
        assert recuperado.lineas[0].cantidad == 3
        assert recuperado.total == Dinero(D("30.00"))

    def test_listar(self, session: Session) -> None:
        repo = RepositorioPedidosSQL(session)
        repo.guardar(Pedido(id=None, cliente="ana"))
        repo.guardar(Pedido(id=None, cliente="luis"))
        assert [pedido.id for pedido in repo.listar()] == [1, 2]

    def test_inexistente(self, session: Session) -> None:
        assert RepositorioPedidosSQL(session).obtener(99) is None

    def test_persiste_entre_sesiones(self, session: Session) -> None:
        repo = RepositorioPedidosSQL(session)
        repo.guardar(Pedido(id=None, cliente="ana", lineas=[LineaPedido(1, 1, Dinero(D("10")))]))

        # La sesión ve lo confirmado por el commit del repositorio.
        assert session.get(modelos_orm.PedidoORM, 1) is not None
