"""Código bajo prueba para los ejercicios del módulo 08.

No lo modifiques: es el sujeto de tus tests. Contiene un dominio pequeño, un servicio
con repositorio en memoria y una API FastAPI con una factory.
"""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Funciones sueltas
# ---------------------------------------------------------------------------
def es_mayor_de_edad(edad: int) -> bool:
    return edad >= 18


def dividir(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("No se puede dividir por cero")
    return a / b


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------
@dataclass
class Cuenta:
    titular: str
    saldo: float = 0.0

    def depositar(self, monto: float) -> float:
        if monto <= 0:
            raise ValueError("El monto debe ser mayor que cero")
        self.saldo += monto
        return self.saldo

    def retirar(self, monto: float) -> float:
        if monto <= 0:
            raise ValueError("El monto debe ser mayor que cero")
        if monto > self.saldo:
            raise ValueError("Saldo insuficiente")
        self.saldo -= monto
        return self.saldo


@dataclass
class Producto:
    id: int
    nombre: str
    precio: float
    stock: int = 0


# ---------------------------------------------------------------------------
# Repositorio y servicio
# ---------------------------------------------------------------------------
class RepoMemoria:
    def __init__(self) -> None:
        self.datos: dict[int, Producto] = {}

    def guardar(self, producto: Producto) -> None:
        self.datos[producto.id] = producto

    def obtener(self, producto_id: int) -> Producto | None:
        return self.datos.get(producto_id)

    def listar(self) -> list[Producto]:
        return list(self.datos.values())


class ServicioProductos:
    def __init__(self, repo: RepoMemoria) -> None:
        self._repo = repo
        self._siguiente_id = 1

    def crear(self, nombre: str, precio: float, stock: int = 0) -> Producto:
        producto = Producto(self._siguiente_id, nombre, precio, stock)
        self._siguiente_id += 1
        self._repo.guardar(producto)
        return producto

    def obtener(self, producto_id: int) -> Producto:
        producto = self._repo.obtener(producto_id)
        if producto is None:
            raise LookupError(f"Producto no encontrado: {producto_id}")
        return producto

    def listar(self) -> list[Producto]:
        return self._repo.listar()

    def vender(self, producto_id: int, cantidad: int) -> int:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        producto = self.obtener(producto_id)
        if cantidad > producto.stock:
            raise ValueError("Stock insuficiente")
        producto.stock -= cantidad
        self._repo.guardar(producto)
        return producto.stock


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------
class ProductoIn(BaseModel):
    nombre: str = Field(min_length=1)
    precio: float = Field(gt=0)
    stock: int = Field(default=0, ge=0)


class ProductoOut(BaseModel):
    id: int
    nombre: str
    precio: float
    stock: int


def _a_salida(producto: Producto) -> ProductoOut:
    return ProductoOut(
        id=producto.id, nombre=producto.nombre, precio=producto.precio, stock=producto.stock
    )


def crear_app() -> FastAPI:
    """Factory: cada test obtiene una app con estado limpio."""
    servicio = ServicioProductos(RepoMemoria())

    def get_servicio() -> ServicioProductos:
        return servicio

    app = FastAPI(title="Catálogo de prueba")
    ServicioDep = Annotated[ServicioProductos, Depends(get_servicio)]

    @app.get("/productos", response_model=list[ProductoOut])
    def listar(servicio: ServicioDep) -> list[ProductoOut]:
        return [_a_salida(producto) for producto in servicio.listar()]

    @app.post("/productos", response_model=ProductoOut, status_code=201)
    def crear(datos: ProductoIn, servicio: ServicioDep) -> ProductoOut:
        producto = servicio.crear(datos.nombre, datos.precio, datos.stock)
        return _a_salida(producto)

    @app.post("/productos/{producto_id}/vender")
    def vender(producto_id: int, cantidad: int, servicio: ServicioDep) -> dict[str, int]:
        try:
            stock = servicio.vender(producto_id, cantidad)
        except LookupError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        return {"stock": stock}

    return app


app = crear_app()
