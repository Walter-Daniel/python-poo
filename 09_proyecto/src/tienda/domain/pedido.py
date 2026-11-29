"""Entidad Pedido y su línea."""

from dataclasses import dataclass, field

from tienda.domain.dinero import Dinero
from tienda.domain.estado_pedido import EstadoPedido, puede_transicionar
from tienda.domain.excepciones import (
    CantidadInvalida,
    DatosInvalidos,
    LineaNoEncontrada,
    PedidoVacio,
    TransicionInvalida,
)
from tienda.domain.producto import Producto


@dataclass(frozen=True, slots=True)
class LineaPedido:
    """Value object: congela el precio del producto en el momento de agregarlo."""

    producto_id: int
    cantidad: int
    precio_unitario: Dinero

    def __post_init__(self) -> None:
        if self.cantidad <= 0:
            raise CantidadInvalida

    @property
    def subtotal(self) -> Dinero:
        return self.precio_unitario * self.cantidad


@dataclass
class Pedido:
    id: int | None
    cliente: str
    lineas: list[LineaPedido] = field(default_factory=list)
    estado: EstadoPedido = EstadoPedido.BORRADOR

    def __post_init__(self) -> None:
        self.cliente = self.cliente.strip()
        if not self.cliente:
            raise DatosInvalidos("El cliente no puede estar vacío")

    @property
    def total(self) -> Dinero:
        if not self.lineas:
            return Dinero.cero()
        moneda = self.lineas[0].precio_unitario.moneda
        return sum((linea.subtotal for linea in self.lineas), start=Dinero.cero(moneda))

    def agregar_linea(self, producto: Producto, cantidad: int) -> None:
        self._asegurar_borrador("modificar")
        if cantidad <= 0:
            raise CantidadInvalida
        for indice, linea in enumerate(self.lineas):
            if linea.producto_id == producto.id:
                # Mismo producto: se acumula la cantidad y se actualiza el precio.
                self.lineas[indice] = LineaPedido(
                    producto_id=linea.producto_id,
                    cantidad=linea.cantidad + cantidad,
                    precio_unitario=producto.precio,
                )
                return
        if producto.id is None:
            raise DatosInvalidos("El producto debe estar persistido antes de agregarlo")
        self.lineas.append(LineaPedido(producto.id, cantidad, producto.precio))

    def quitar_linea(self, producto_id: int) -> None:
        self._asegurar_borrador("modificar")
        for indice, linea in enumerate(self.lineas):
            if linea.producto_id == producto_id:
                del self.lineas[indice]
                return
        raise LineaNoEncontrada(producto_id)

    def confirmar(self) -> None:
        if not self.lineas:
            raise PedidoVacio
        self._transicionar(EstadoPedido.CONFIRMADO, "confirmar")

    def enviar(self) -> None:
        self._transicionar(EstadoPedido.ENVIADO, "enviar")

    def entregar(self) -> None:
        self._transicionar(EstadoPedido.ENTREGADO, "entregar")

    def cancelar(self) -> None:
        self._transicionar(EstadoPedido.CANCELADO, "cancelar")

    def _asegurar_borrador(self, accion: str) -> None:
        if self.estado is not EstadoPedido.BORRADOR:
            raise TransicionInvalida(self.estado.value, accion)

    def _transicionar(self, nuevo: EstadoPedido, accion: str) -> None:
        if not puede_transicionar(self.estado, nuevo):
            raise TransicionInvalida(self.estado.value, accion)
        self.estado = nuevo
