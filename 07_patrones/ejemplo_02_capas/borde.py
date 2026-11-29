"""Borde: traduce errores de dominio a una respuesta tipo HTTP.

En el proyecto final este papel lo cumple un exception handler de FastAPI.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from dominio import (
    ErrorDeTienda,
    PedidoNoEncontrado,
    PedidoVacio,
    ProductoNoEncontrado,
    StockInsuficiente,
    TransicionInvalida,
)

ESTADOS = {
    PedidoNoEncontrado: 404,
    ProductoNoEncontrado: 404,
    StockInsuficiente: 409,
    TransicionInvalida: 409,
    PedidoVacio: 400,
}


def ejecutar(accion: Callable[[], Any]) -> dict[str, Any]:
    try:
        return {"status": 200, "body": accion()}
    except ErrorDeTienda as error:
        return {"status": ESTADOS.get(type(error), 400), "body": {"error": str(error)}}
    except ValueError as error:
        return {"status": 422, "body": {"error": str(error)}}
