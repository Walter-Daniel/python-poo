"""Casos de uso de pedidos.

El servicio orquesta: carga, valida stock, delega las reglas en el dominio y persiste.
No contiene reglas de negocio propias ni conoce FastAPI.
"""

from tienda.application.puertos import (
    Notificador,
    RepositorioPedidos,
    RepositorioProductos,
)
from tienda.domain.descuentos import Descuento, SinDescuento
from tienda.domain.dinero import Dinero
from tienda.domain.estado_pedido import EstadoPedido
from tienda.domain.excepciones import (
    CantidadInvalida,
    PedidoNoEncontrado,
    ProductoNoEncontrado,
    StockInsuficiente,
)
from tienda.domain.pedido import Pedido
from tienda.domain.producto import Producto


class ServicioPedidos:
    def __init__(
        self,
        pedidos: RepositorioPedidos,
        productos: RepositorioProductos,
        descuento: Descuento | None = None,
        notificador: Notificador | None = None,
    ) -> None:
        self._pedidos = pedidos
        self._productos = productos
        self._descuento: Descuento = descuento if descuento is not None else SinDescuento()
        self._notificador = notificador

    # --- consultas -------------------------------------------------------
    def obtener(self, pedido_id: int) -> Pedido:
        pedido = self._pedidos.obtener(pedido_id)
        if pedido is None:
            raise PedidoNoEncontrado(pedido_id)
        return pedido

    def listar(self) -> list[Pedido]:
        return self._pedidos.listar()

    def total(self, pedido_id: int) -> Dinero:
        return self._descuento.aplicar(self.obtener(pedido_id).total)

    # --- comandos --------------------------------------------------------
    def crear(self, cliente: str) -> Pedido:
        return self._pedidos.guardar(Pedido(id=None, cliente=cliente))

    def agregar_producto(self, pedido_id: int, producto_id: int, cantidad: int) -> Pedido:
        if cantidad <= 0:
            raise CantidadInvalida
        pedido = self.obtener(pedido_id)
        producto = self._productos.obtener(producto_id)
        if producto is None:
            raise ProductoNoEncontrado(producto_id)
        pedido.agregar_linea(producto, cantidad)
        return self._pedidos.guardar(pedido)

    def quitar_producto(self, pedido_id: int, producto_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        pedido.quitar_linea(producto_id)
        return self._pedidos.guardar(pedido)

    def confirmar(self, pedido_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        # Valida vacío y transición ANTES de tocar el stock: evita confirmar dos veces.
        pedido.confirmar()

        necesarios = self._agregar_cantidades(pedido)

        # Validar TODO antes de mutar: o se confirma entero, o no se toca nada.
        productos = self._validar_stock(necesarios)

        for producto_id, cantidad in necesarios.items():
            producto = productos[producto_id]
            producto.descontar(cantidad)
            self._productos.guardar(producto)

        self._pedidos.guardar(pedido)
        self._avisar(pedido.cliente, f"Pedido {pedido.id} confirmado")
        return pedido

    def enviar(self, pedido_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        pedido.enviar()
        self._pedidos.guardar(pedido)
        self._avisar(pedido.cliente, f"Pedido {pedido.id} enviado")
        return pedido

    def entregar(self, pedido_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        pedido.entregar()
        return self._pedidos.guardar(pedido)

    def cancelar(self, pedido_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        estado_previo = pedido.estado
        pedido.cancelar()
        if estado_previo is EstadoPedido.CONFIRMADO:
            for linea in pedido.lineas:
                producto = self._productos.obtener(linea.producto_id)
                if producto is not None:
                    producto.reponer(linea.cantidad)
                    self._productos.guardar(producto)
        self._pedidos.guardar(pedido)
        self._avisar(pedido.cliente, f"Pedido {pedido.id} cancelado")
        return pedido

    # --- ayudantes privados ---------------------------------------------
    @staticmethod
    def _agregar_cantidades(pedido: Pedido) -> dict[int, int]:
        necesarios: dict[int, int] = {}
        for linea in pedido.lineas:
            necesarios[linea.producto_id] = necesarios.get(linea.producto_id, 0) + linea.cantidad
        return necesarios

    def _validar_stock(self, necesarios: dict[int, int]) -> dict[int, Producto]:
        productos: dict[int, Producto] = {}
        for producto_id, cantidad in necesarios.items():
            producto = self._productos.obtener(producto_id)
            if producto is None:
                raise ProductoNoEncontrado(producto_id)
            if not producto.hay_stock(cantidad):
                raise StockInsuficiente(producto_id, producto.stock, cantidad)
            productos[producto_id] = producto
        return productos

    def _avisar(self, destino: str, mensaje: str) -> None:
        if self._notificador is not None:
            self._notificador.enviar(destino, mensaje)
