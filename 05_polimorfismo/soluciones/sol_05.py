"""Soluciones de referencia · 05 Polimorfismo y contratos."""

from __future__ import annotations

import json
import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol


# --- Modelo compartido ----------------------------------------------------
@dataclass
class Producto:
    id: int
    nombre: str
    precio: float
    stock: int = 0


# --- 1. Repositorio -------------------------------------------------------
class RepositorioProductos(Protocol):
    def guardar(self, producto: Producto) -> None: ...
    def obtener(self, id_: int) -> Producto | None: ...
    def listar(self) -> list[Producto]: ...


class RepoMemoria:
    def __init__(self) -> None:
        self._datos: dict[int, Producto] = {}

    def guardar(self, producto: Producto) -> None:
        self._datos[producto.id] = producto

    def obtener(self, id_: int) -> Producto | None:
        return self._datos.get(id_)

    def listar(self) -> list[Producto]:
        return list(self._datos.values())


class ServicioProductos:
    def __init__(self, repo: RepositorioProductos) -> None:
        self._repo = repo
        self._siguiente_id = 1

    def crear(self, nombre: str, precio: float, stock: int = 0) -> Producto:
        producto = Producto(self._siguiente_id, nombre, precio, stock)
        self._siguiente_id += 1
        self._repo.guardar(producto)
        return producto

    def obtener(self, id_: int) -> Producto:
        producto = self._repo.obtener(id_)
        if producto is None:
            raise LookupError(f"No existe el producto {id_}")
        return producto

    def listar(self) -> list[Producto]:
        return self._repo.listar()

    def reponer(self, id_: int, cantidad: int) -> Producto:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        producto = self.obtener(id_)
        producto.stock += cantidad
        self._repo.guardar(producto)
        return producto


# --- 2. Descuentos -------------------------------------------------------
class Descuento(Protocol):
    def aplicar(self, total: float) -> float: ...


class SinDescuento:
    def aplicar(self, total: float) -> float:
        return total


class DescuentoPorcentaje:
    def __init__(self, porcentaje: float) -> None:
        if not 0 <= porcentaje <= 100:
            raise ValueError("El porcentaje debe estar entre 0 y 100")
        self.porcentaje = porcentaje

    def aplicar(self, total: float) -> float:
        return total * (1 - self.porcentaje / 100)


class DescuentoFijo:
    def __init__(self, monto: float) -> None:
        if monto < 0:
            raise ValueError("El monto no puede ser negativo")
        self.monto = monto

    def aplicar(self, total: float) -> float:
        return total - self.monto


def total_final(total: float, descuento: Descuento) -> float:
    return round(max(0.0, descuento.aplicar(total)), 2)


# --- 3. Exportadores -----------------------------------------------------
class Exportador(ABC):
    @abstractmethod
    def exportar(self, filas: list[dict[str, object]]) -> str:
        """Serializa las filas y devuelve el texto resultante."""


class ExportadorCSV(Exportador):
    def exportar(self, filas: list[dict[str, object]]) -> str:
        if not filas:
            return ""
        encabezado = list(filas[0].keys())
        lineas = [",".join(encabezado)]
        for fila in filas:
            lineas.append(",".join(str(fila[columna]) for columna in encabezado))
        return "\n".join(lineas)


class ExportadorJSON(Exportador):
    def exportar(self, filas: list[dict[str, object]]) -> str:
        return json.dumps(filas, ensure_ascii=False)


def exportar_pedidos(pedidos: list[dict[str, object]], exportador: Exportador) -> str:
    return exportador.exportar(pedidos)


# --- 4. Paginación -------------------------------------------------------
@dataclass(frozen=True)
class Pagina[T]:
    items: list[T]
    total: int
    pagina: int
    tamano: int

    def __post_init__(self) -> None:
        if self.total < 0:
            raise ValueError("El total no puede ser negativo")
        if self.pagina < 1:
            raise ValueError("La página debe ser mayor o igual que 1")
        if self.tamano <= 0:
            raise ValueError("El tamaño debe ser mayor que cero")

    @property
    def total_paginas(self) -> int:
        if self.total == 0:
            return 0
        return math.ceil(self.total / self.tamano)

    @property
    def hay_siguiente(self) -> bool:
        return self.pagina < self.total_paginas

    @property
    def hay_anterior(self) -> bool:
        return self.pagina > 1


# --- 5. Segregación de interfaces ---------------------------------------
class LectorProductos(Protocol):
    def obtener(self, id_: int) -> Producto | None: ...
    def listar(self) -> list[Producto]: ...


class EscritorProductos(Protocol):
    def guardar(self, producto: Producto) -> None: ...


class ServicioConsulta:
    def __init__(self, lector: LectorProductos) -> None:
        self._lector = lector

    def buscar(self, id_: int) -> Producto:
        producto = self._lector.obtener(id_)
        if producto is None:
            raise LookupError(f"No existe el producto {id_}")
        return producto

    def catalogo(self) -> list[Producto]:
        return self._lector.listar()
