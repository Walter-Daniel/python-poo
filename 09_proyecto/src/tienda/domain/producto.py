"""Entidad Producto."""

from dataclasses import dataclass

from tienda.domain.dinero import Dinero
from tienda.domain.excepciones import CantidadInvalida, DatosInvalidos


@dataclass
class Producto:
    """Entidad identificada por ``id``. ``id`` es None hasta persistirse."""

    id: int | None
    nombre: str
    precio: Dinero
    stock: int = 0

    def __post_init__(self) -> None:
        self.nombre = self.nombre.strip()
        if not self.nombre:
            raise DatosInvalidos("El nombre del producto no puede estar vacío")
        if self.stock < 0:
            raise DatosInvalidos("El stock no puede ser negativo")

    @property
    def valor_inventario(self) -> Dinero:
        return self.precio * self.stock

    def hay_stock(self, cantidad: int) -> bool:
        return cantidad > 0 and self.stock >= cantidad

    def descontar(self, cantidad: int) -> None:
        if cantidad <= 0:
            raise CantidadInvalida
        if cantidad > self.stock:
            raise CantidadInvalida("No hay stock suficiente para descontar")
        self.stock -= cantidad

    def reponer(self, cantidad: int) -> None:
        if cantidad <= 0:
            raise CantidadInvalida
        self.stock += cantidad
