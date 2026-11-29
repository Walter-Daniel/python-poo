"""Tests del servicio de pedidos con repositorios en memoria (sin base de datos)."""

from decimal import Decimal

import pytest

from tienda.application.servicio_pedidos import ServicioPedidos
from tienda.domain.descuentos import DescuentoPorVolumen
from tienda.domain.dinero import Dinero
from tienda.domain.estado_pedido import EstadoPedido
from tienda.domain.excepciones import (
    CantidadInvalida,
    PedidoNoEncontrado,
    PedidoVacio,
    ProductoNoEncontrado,
    StockInsuficiente,
    TransicionInvalida,
)
from tienda.domain.producto import Producto
from tienda.infrastructure.repos_memoria import (
    RepositorioPedidosMemoria,
    RepositorioProductosMemoria,
)

D = Decimal


class NotificadorFake:
    def __init__(self) -> None:
        self.mensajes: list[tuple[str, str]] = []

    def enviar(self, destino: str, mensaje: str) -> None:
        self.mensajes.append((destino, mensaje))


@pytest.fixture
def productos() -> RepositorioProductosMemoria:
    return RepositorioProductosMemoria(
        [
            Producto(id=None, nombre="Teclado", precio=Dinero(D("49.90")), stock=5),
            Producto(id=None, nombre="Mouse", precio=Dinero(D("19.90")), stock=3),
        ]
    )


@pytest.fixture
def pedidos() -> RepositorioPedidosMemoria:
    return RepositorioPedidosMemoria()


@pytest.fixture
def servicio(
    pedidos: RepositorioPedidosMemoria, productos: RepositorioProductosMemoria
) -> ServicioPedidos:
    return ServicioPedidos(pedidos, productos)


class TestCreacion:
    def test_crear_asigna_id(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana@correo.com")
        assert pedido.id == 1
        assert pedido.estado is EstadoPedido.BORRADOR
        assert pedido.total == Dinero.cero()

    def test_obtener_inexistente(self, servicio: ServicioPedidos) -> None:
        with pytest.raises(PedidoNoEncontrado, match="Pedido no encontrado: 99"):
            servicio.obtener(99)

    def test_listar(self, servicio: ServicioPedidos) -> None:
        servicio.crear("ana")
        servicio.crear("luis")
        assert [pedido.id for pedido in servicio.listar()] == [1, 2]


class TestLineas:
    def test_agregar_calcula_total(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 2)  # type: ignore[arg-type]
        servicio.agregar_producto(pedido.id, 2, 1)  # type: ignore[arg-type]
        actualizado = servicio.obtener(1)
        assert actualizado.total == Dinero(D("119.70"))

    def test_producto_inexistente(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana")
        with pytest.raises(ProductoNoEncontrado):
            servicio.agregar_producto(pedido.id, 99, 1)  # type: ignore[arg-type]

    def test_cantidad_invalida(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana")
        with pytest.raises(CantidadInvalida, match="mayor que cero"):
            servicio.agregar_producto(pedido.id, 1, 0)  # type: ignore[arg-type]

    def test_quitar_linea(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 1)  # type: ignore[arg-type]
        actualizado = servicio.quitar_producto(pedido.id, 1)  # type: ignore[arg-type]
        assert actualizado.lineas == []


class TestConfirmacion:
    def test_confirmar_descuenta_stock(
        self, servicio: ServicioPedidos, productos: RepositorioProductosMemoria
    ) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 2)  # type: ignore[arg-type]
        confirmado = servicio.confirmar(pedido.id)  # type: ignore[arg-type]
        assert confirmado.estado is EstadoPedido.CONFIRMADO
        assert productos.obtener(1).stock == 3  # type: ignore[union-attr]

    def test_sin_stock_no_descuenta_nada(
        self, servicio: ServicioPedidos, productos: RepositorioProductosMemoria
    ) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 1)  # type: ignore[arg-type]
        servicio.agregar_producto(pedido.id, 2, 5)  # type: ignore[arg-type]

        with pytest.raises(StockInsuficiente) as info:
            servicio.confirmar(pedido.id)  # type: ignore[arg-type]

        assert (info.value.producto_id, info.value.disponible) == (2, 3)
        assert productos.obtener(1).stock == 5  # type: ignore[union-attr]
        assert productos.obtener(2).stock == 3  # type: ignore[union-attr]
        assert servicio.obtener(1).estado is EstadoPedido.BORRADOR

    def test_pedido_vacio(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana")
        with pytest.raises(PedidoVacio):
            servicio.confirmar(pedido.id)  # type: ignore[arg-type]

    def test_confirmar_dos_veces_no_descuenta_dos_veces(
        self, servicio: ServicioPedidos, productos: RepositorioProductosMemoria
    ) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 2)  # type: ignore[arg-type]
        servicio.confirmar(pedido.id)  # type: ignore[arg-type]
        assert productos.obtener(1).stock == 3  # type: ignore[union-attr]

        with pytest.raises(TransicionInvalida):
            servicio.confirmar(1)

        assert productos.obtener(1).stock == 3  # type: ignore[union-attr]

    def test_enviar_y_entregar(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 1)  # type: ignore[arg-type]
        servicio.confirmar(pedido.id)  # type: ignore[arg-type]
        assert servicio.enviar(1).estado is EstadoPedido.ENVIADO
        assert servicio.entregar(1).estado is EstadoPedido.ENTREGADO

    def test_enviar_borrador(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana")
        with pytest.raises(TransicionInvalida):
            servicio.enviar(pedido.id)  # type: ignore[arg-type]


class TestCancelacion:
    def test_cancelar_borrador_no_devuelve_stock(
        self, servicio: ServicioPedidos, productos: RepositorioProductosMemoria
    ) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 2)  # type: ignore[arg-type]
        assert servicio.cancelar(pedido.id).estado is EstadoPedido.CANCELADO  # type: ignore[arg-type]
        assert productos.obtener(1).stock == 5  # type: ignore[union-attr]

    def test_cancelar_confirmado_devuelve_stock(
        self, servicio: ServicioPedidos, productos: RepositorioProductosMemoria
    ) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 2)  # type: ignore[arg-type]
        servicio.confirmar(pedido.id)  # type: ignore[arg-type]
        assert productos.obtener(1).stock == 3  # type: ignore[union-attr]
        servicio.cancelar(pedido.id)  # type: ignore[arg-type]
        assert productos.obtener(1).stock == 5  # type: ignore[union-attr]

    def test_cancelar_dos_veces(
        self, servicio: ServicioPedidos, productos: RepositorioProductosMemoria
    ) -> None:
        pedido = servicio.crear("ana")
        servicio.cancelar(pedido.id)  # type: ignore[arg-type]
        with pytest.raises(TransicionInvalida):
            servicio.cancelar(pedido.id)  # type: ignore[arg-type]


class TestDescuentoYNotificacion:
    def test_descuento_por_volumen(
        self, pedidos: RepositorioPedidosMemoria, productos: RepositorioProductosMemoria
    ) -> None:
        servicio = ServicioPedidos(
            pedidos,
            productos,
            descuento=DescuentoPorVolumen(Dinero(D("100")), D("10")),
        )
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 3)  # type: ignore[arg-type]
        assert servicio.obtener(1).total == Dinero(D("149.70"))
        assert servicio.total(1) == Dinero(D("134.73"))

    def test_sin_descuento_por_defecto(self, servicio: ServicioPedidos) -> None:
        pedido = servicio.crear("ana")
        servicio.agregar_producto(pedido.id, 1, 3)  # type: ignore[arg-type]
        assert servicio.total(1) == Dinero(D("149.70"))

    def test_notifica_confirmacion(
        self, pedidos: RepositorioPedidosMemoria, productos: RepositorioProductosMemoria
    ) -> None:
        notificador = NotificadorFake()
        servicio = ServicioPedidos(pedidos, productos, notificador=notificador)
        pedido = servicio.crear("ana@correo.com")
        servicio.agregar_producto(pedido.id, 1, 1)  # type: ignore[arg-type]
        servicio.confirmar(pedido.id)  # type: ignore[arg-type]
        assert notificador.mensajes == [("ana@correo.com", "Pedido 1 confirmado")]
