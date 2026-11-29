"""Errores de negocio de la tienda.

El borde HTTP (``tienda.api.errores``) es el único lugar que los traduce a códigos
de estado. El dominio no sabe qué es un 404.
"""


class ErrorDeDominio(Exception):
    """Base de todos los errores de negocio."""


class ProductoNoEncontrado(ErrorDeDominio):
    def __init__(self, producto_id: int) -> None:
        super().__init__(f"Producto no encontrado: {producto_id}")
        self.producto_id = producto_id


class PedidoNoEncontrado(ErrorDeDominio):
    def __init__(self, pedido_id: int) -> None:
        super().__init__(f"Pedido no encontrado: {pedido_id}")
        self.pedido_id = pedido_id


class StockInsuficiente(ErrorDeDominio):
    def __init__(self, producto_id: int, disponible: int, solicitado: int) -> None:
        super().__init__(
            f"Stock insuficiente para el producto {producto_id}: "
            f"disponible {disponible}, solicitado {solicitado}"
        )
        self.producto_id = producto_id
        self.disponible = disponible
        self.solicitado = solicitado


class PedidoVacio(ErrorDeDominio):
    def __init__(self) -> None:
        super().__init__("El pedido no tiene líneas")


class TransicionInvalida(ErrorDeDominio):
    def __init__(self, actual: str, accion: str) -> None:
        super().__init__(f"No se puede {accion} un pedido en estado '{actual}'")
        self.actual = actual
        self.accion = accion


class MonedaIncompatible(ErrorDeDominio):
    def __init__(self, una: str, otra: str) -> None:
        super().__init__(f"No se pueden operar monedas distintas: {una} y {otra}")
        self.una = una
        self.otra = otra


class CantidadInvalida(ErrorDeDominio):
    def __init__(self, mensaje: str = "La cantidad debe ser mayor que cero") -> None:
        super().__init__(mensaje)


class DatosInvalidos(ErrorDeDominio):
    """Un dato obligatorio del dominio no es válido (ej. cliente vacío)."""


class LineaNoEncontrada(ErrorDeDominio):
    def __init__(self, producto_id: int) -> None:
        super().__init__(f"El producto {producto_id} no está en el pedido")
        self.producto_id = producto_id
