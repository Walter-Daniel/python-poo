"""Repositorios en memoria: ideales para tests y para desarrollar sin base de datos.

Copian los objetos al guardar y al leer, para que el servicio no pueda mutar el
"almacenamiento" sin pasar por ``guardar`` (como ocurriría con SQL).
"""

from copy import deepcopy

from tienda.domain.pedido import Pedido
from tienda.domain.producto import Producto


class RepositorioProductosMemoria:
    def __init__(self, productos: list[Producto] | None = None) -> None:
        self._datos: dict[int, Producto] = {}
        self._siguiente_id = 1
        for producto in productos or []:
            self.guardar(producto)

    def guardar(self, producto: Producto) -> Producto:
        if producto.id is None:
            producto.id = self._siguiente_id
            self._siguiente_id += 1
        self._datos[producto.id] = deepcopy(producto)
        return producto

    def obtener(self, producto_id: int) -> Producto | None:
        producto = self._datos.get(producto_id)
        return None if producto is None else deepcopy(producto)

    def listar(self) -> list[Producto]:
        return [deepcopy(producto) for producto in self._datos.values()]


class RepositorioPedidosMemoria:
    def __init__(self) -> None:
        self._datos: dict[int, Pedido] = {}
        self._siguiente_id = 1

    def guardar(self, pedido: Pedido) -> Pedido:
        if pedido.id is None:
            pedido.id = self._siguiente_id
            self._siguiente_id += 1
        self._datos[pedido.id] = deepcopy(pedido)
        return pedido

    def obtener(self, pedido_id: int) -> Pedido | None:
        pedido = self._datos.get(pedido_id)
        return None if pedido is None else deepcopy(pedido)

    def listar(self) -> list[Pedido]:
        return [deepcopy(pedido) for pedido in self._datos.values()]
