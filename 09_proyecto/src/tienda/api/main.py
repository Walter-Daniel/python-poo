"""Punto de entrada de la API.

Ejecuta:
    uv run uvicorn tienda.api.main:app --reload --app-dir 09_proyecto/src
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from tienda.api.errores import registrar_manejadores
from tienda.api.routers import pedidos, productos
from tienda.infrastructure.db import crear_tablas


def crear_app(inicializar_bd: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if inicializar_bd:
            crear_tablas()
        yield

    app = FastAPI(
        title="Tienda API",
        description="Práctica de POO: pedidos, stock, descuentos y estados.",
        version="1.0.0",
        lifespan=lifespan,
    )

    registrar_manejadores(app)
    app.include_router(productos.router)
    app.include_router(pedidos.router)

    @app.get("/salud", tags=["meta"])
    def salud() -> dict[str, str]:
        return {"estado": "ok"}

    return app


app = crear_app()
