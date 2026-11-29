"""Traducción de errores de dominio a respuestas HTTP. Único punto de traducción."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from tienda.domain.excepciones import (
    CantidadInvalida,
    DatosInvalidos,
    ErrorDeDominio,
    LineaNoEncontrada,
    MonedaIncompatible,
    PedidoNoEncontrado,
    PedidoVacio,
    ProductoNoEncontrado,
    StockInsuficiente,
    TransicionInvalida,
)

MAPEO_ESTADOS: dict[type[ErrorDeDominio], int] = {
    ProductoNoEncontrado: 404,
    PedidoNoEncontrado: 404,
    LineaNoEncontrada: 404,
    StockInsuficiente: 409,
    TransicionInvalida: 409,
    PedidoVacio: 400,
    CantidadInvalida: 400,
    DatosInvalidos: 400,
    MonedaIncompatible: 400,
}


async def manejador_error_dominio(request: Request, exc: Exception) -> JSONResponse:
    estado = next(
        (codigo for tipo, codigo in MAPEO_ESTADOS.items() if isinstance(exc, tipo)),
        400,
    )
    return JSONResponse(
        status_code=estado,
        content={"detail": str(exc), "tipo": type(exc).__name__},
    )


def registrar_manejadores(app: FastAPI) -> None:
    app.add_exception_handler(ErrorDeDominio, manejador_error_dominio)
