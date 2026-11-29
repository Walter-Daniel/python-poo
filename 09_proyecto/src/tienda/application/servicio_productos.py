"""Casos de uso del catálogo de productos."""

from tienda.application.puertos import RepositorioProductos
from tienda.domain.dinero import Dinero
from tienda.domain.excepciones import CantidadInvalida, ProductoNoEncontrado
from tienda.domain.producto import Producto


class ServicioProductos:
    def __init__(self, repo: RepositorioProductos) -> None:
        self._repo = repo

    def crear(self, nombre: str, precio: Dinero, stock: int = 0) -> Producto:
        producto = Producto(id=None, nombre=nombre, precio=precio, stock=stock)
        return self._repo.guardar(producto)

    def obtener(self, producto_id: int) -> Producto:
        producto = self._repo.obtener(producto_id)
        if producto is None:
            raise ProductoNoEncontrado(producto_id)
        return producto

    def listar(self) -> list[Producto]:
        return self._repo.listar()

    def reponer(self, producto_id: int, cantidad: int) -> Producto:
        if cantidad <= 0:
            raise CantidadInvalida
        producto = self.obtener(producto_id)
        producto.reponer(cantidad)
        return self._repo.guardar(producto)
