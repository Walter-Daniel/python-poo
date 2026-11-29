"""Servicio de aplicación: orquesta el caso de uso."""

from __future__ import annotations

from dominio import (
    EstadoPedido,
    LineaPedido,
    Pedido,
    PedidoNoEncontrado,
    PedidoVacio,
    ProductoNoEncontrado,
    StockInsuficiente,
)
from puertos import Notificador, RepositorioPedidos, RepositorioProductos


class ServicioPedidos:
    def __init__(
        self,
        pedidos: RepositorioPedidos,
        productos: RepositorioProductos,
        notificador: Notificador,
    ) -> None:
        self._pedidos = pedidos
        self._productos = productos
        self._notificador = notificador
        self._siguiente_id = 1

    def obtener(self, pedido_id: int) -> Pedido:
        pedido = self._pedidos.obtener(pedido_id)
        if pedido is None:
            raise PedidoNoEncontrado(pedido_id)
        return pedido

    def crear(self, cliente: str) -> Pedido:
        pedido = Pedido(id=self._siguiente_id, cliente=cliente)
        self._siguiente_id += 1
        self._pedidos.guardar(pedido)
        return pedido

    def agregar(self, pedido_id: int, producto_id: int, cantidad: int) -> Pedido:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        pedido = self.obtener(pedido_id)
        producto = self._productos.obtener(producto_id)
        if producto is None:
            raise ProductoNoEncontrado(producto_id)
        pedido.agregar(LineaPedido(producto_id, cantidad, producto.precio))
        self._pedidos.guardar(pedido)
        return pedido

    def confirmar(self, pedido_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        if not pedido.lineas:
            raise PedidoVacio

        # 1) Validar TODO el stock antes de tocar nada: o se confirma entero o no.
        necesarios: dict[int, int] = {}
        for linea in pedido.lineas:
            necesarios[linea.producto_id] = necesarios.get(linea.producto_id, 0) + linea.cantidad

        productos: dict[int, object] = {}
        for producto_id, cantidad in necesarios.items():
            producto = self._productos.obtener(producto_id)
            if producto is None:
                raise ProductoNoEncontrado(producto_id)
            if producto.stock < cantidad:
                raise StockInsuficiente(producto_id, producto.stock, cantidad)
            productos[producto_id] = producto

        # 2) Recién ahora mutamos.
        for producto_id, cantidad in necesarios.items():
            producto = productos[producto_id]
            producto.stock -= cantidad  # type: ignore[attr-defined]
            self._productos.guardar(producto)  # type: ignore[arg-type]

        pedido.confirmar()
        self._pedidos.guardar(pedido)
        self._notificador.enviar(pedido.cliente, f"Pedido {pedido.id} confirmado")
        return pedido

    def cancelar(self, pedido_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        estado_previo = pedido.estado
        pedido.cancelar()
        if estado_previo is EstadoPedido.CONFIRMADO:
            for linea in pedido.lineas:
                producto = self._productos.obtener(linea.producto_id)
                if producto is not None:
                    producto.stock += linea.cantidad
                    self._productos.guardar(producto)
        self._pedidos.guardar(pedido)
        return pedido
