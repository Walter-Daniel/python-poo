"""Tests del dominio Pedido: líneas, totales y transiciones."""

from decimal import Decimal

import pytest

from tienda.domain.dinero import Dinero
from tienda.domain.estado_pedido import EstadoPedido, puede_transicionar
from tienda.domain.excepciones import (
    CantidadInvalida,
    DatosInvalidos,
    LineaNoEncontrada,
    PedidoVacio,
    TransicionInvalida,
)
from tienda.domain.pedido import LineaPedido, Pedido
from tienda.domain.producto import Producto

D = Decimal


@pytest.fixture
def teclado() -> Producto:
    return Producto(id=1, nombre="Teclado", precio=Dinero(D("49.90")), stock=5)


@pytest.fixture
def mouse() -> Producto:
    return Producto(id=2, nombre="Mouse", precio=Dinero(D("19.90")), stock=3)


@pytest.fixture
def pedido() -> Pedido:
    return Pedido(id=1, cliente="ana@correo.com")


class TestLineas:
    def test_agregar_congela_el_precio(self, pedido: Pedido, teclado: Producto) -> None:
        pedido.agregar_linea(teclado, 2)
        teclado.precio = Dinero(D("99.00"))  # sube después
        assert pedido.lineas[0].precio_unitario == Dinero(D("49.90"))
        assert pedido.total == Dinero(D("99.80"))

    def test_mismo_producto_acumula(self, pedido: Pedido, teclado: Producto) -> None:
        pedido.agregar_linea(teclado, 1)
        pedido.agregar_linea(teclado, 2)
        assert len(pedido.lineas) == 1
        assert pedido.lineas[0].cantidad == 3
        assert pedido.total == Dinero(D("149.70"))

    def test_cantidad_invalida(self, pedido: Pedido, teclado: Producto) -> None:
        with pytest.raises(CantidadInvalida):
            pedido.agregar_linea(teclado, 0)

    def test_producto_sin_id(self, pedido: Pedido) -> None:
        sin_id = Producto(id=None, nombre="X", precio=Dinero(D("1")))
        with pytest.raises(DatosInvalidos, match="persistido"):
            pedido.agregar_linea(sin_id, 1)

    def test_quitar_linea(self, pedido: Pedido, teclado: Producto, mouse: Producto) -> None:
        pedido.agregar_linea(teclado, 1)
        pedido.agregar_linea(mouse, 1)
        pedido.quitar_linea(teclado.id)  # type: ignore[arg-type]
        assert [linea.producto_id for linea in pedido.lineas] == [2]

    def test_quitar_inexistente(self, pedido: Pedido) -> None:
        with pytest.raises(LineaNoEncontrada, match="no está en el pedido"):
            pedido.quitar_linea(99)

    def test_no_se_puede_modificar_confirmado(self, pedido: Pedido, teclado: Producto) -> None:
        pedido.agregar_linea(teclado, 1)
        pedido.confirmar()
        with pytest.raises(TransicionInvalida, match="modificar"):
            pedido.agregar_linea(teclado, 1)


class TestTotal:
    def test_total_vacio(self, pedido: Pedido) -> None:
        assert pedido.total == Dinero.cero()

    def test_total_suma_subtotales(
        self, pedido: Pedido, teclado: Producto, mouse: Producto
    ) -> None:
        pedido.agregar_linea(teclado, 2)
        pedido.agregar_linea(mouse, 1)
        assert pedido.total == Dinero(D("119.70"))


class TestTransiciones:
    def test_confirmar_vacio(self, pedido: Pedido) -> None:
        with pytest.raises(PedidoVacio):
            pedido.confirmar()

    def test_flujo_completo(self, pedido: Pedido, teclado: Producto) -> None:
        pedido.agregar_linea(teclado, 1)
        pedido.confirmar()
        assert pedido.estado is EstadoPedido.CONFIRMADO
        pedido.enviar()
        assert pedido.estado is EstadoPedido.ENVIADO
        pedido.entregar()
        assert pedido.estado is EstadoPedido.ENTREGADO

    def test_no_se_puede_enviar_un_borrador(self, pedido: Pedido) -> None:
        with pytest.raises(TransicionInvalida, match="enviar"):
            pedido.enviar()

    def test_cancelar_desde_confirmado(self, pedido: Pedido, teclado: Producto) -> None:
        pedido.agregar_linea(teclado, 1)
        pedido.confirmar()
        pedido.cancelar()
        assert pedido.estado is EstadoPedido.CANCELADO

    def test_cancelar_entregado(self, pedido: Pedido, teclado: Producto) -> None:
        pedido.agregar_linea(teclado, 1)
        pedido.confirmar()
        pedido.enviar()
        pedido.entregar()
        with pytest.raises(TransicionInvalida, match="cancelar"):
            pedido.cancelar()

    def test_tabla_de_transiciones(self) -> None:
        assert puede_transicionar(EstadoPedido.BORRADOR, EstadoPedido.CONFIRMADO)
        assert not puede_transicionar(EstadoPedido.ENTREGADO, EstadoPedido.CANCELADO)

    def test_cliente_vacio(self) -> None:
        with pytest.raises(DatosInvalidos, match="cliente no puede estar vacío"):
            Pedido(id=None, cliente="   ")

    def test_linea_cantidad_invalida(self) -> None:
        with pytest.raises(CantidadInvalida):
            LineaPedido(producto_id=1, cantidad=0, precio_unitario=Dinero(D("1")))
