"""Puertos: contratos que la aplicación necesita del exterior.

La aplicación depende de estos ``Protocol``; infraestructura los implementa.
"""

from typing import Protocol

from tienda.domain.pedido import Pedido
from tienda.domain.producto import Producto


class RepositorioProductos(Protocol):
    def guardar(self, producto: Producto) -> Producto:
        """Inserta o actualiza y devuelve el producto con ``id`` asignado."""
        ...

    def obtener(self, producto_id: int) -> Producto | None: ...

    def listar(self) -> list[Producto]: ...


class RepositorioPedidos(Protocol):
    def guardar(self, pedido: Pedido) -> Pedido:
        """Inserta o actualiza y devuelve el pedido con ``id`` asignado."""
        ...

    def obtener(self, pedido_id: int) -> Pedido | None: ...

    def listar(self) -> list[Pedido]: ...


class Notificador(Protocol):
    def enviar(self, destino: str, mensaje: str) -> None: ...
