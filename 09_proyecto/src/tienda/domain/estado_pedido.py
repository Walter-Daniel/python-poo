"""Estados del pedido y transiciones permitidas."""

from enum import StrEnum
from typing import Final


class EstadoPedido(StrEnum):
    BORRADOR = "borrador"
    CONFIRMADO = "confirmado"
    ENVIADO = "enviado"
    ENTREGADO = "entregado"
    CANCELADO = "cancelado"


TRANSICIONES: Final[dict[EstadoPedido, frozenset[EstadoPedido]]] = {
    EstadoPedido.BORRADOR: frozenset({EstadoPedido.CONFIRMADO, EstadoPedido.CANCELADO}),
    EstadoPedido.CONFIRMADO: frozenset({EstadoPedido.ENVIADO, EstadoPedido.CANCELADO}),
    EstadoPedido.ENVIADO: frozenset({EstadoPedido.ENTREGADO}),
    EstadoPedido.ENTREGADO: frozenset(),
    EstadoPedido.CANCELADO: frozenset(),
}


def puede_transicionar(actual: EstadoPedido, nuevo: EstadoPedido) -> bool:
    return nuevo in TRANSICIONES[actual]
