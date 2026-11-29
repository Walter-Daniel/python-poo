"""Soluciones de referencia · 06 POO avanzada."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from types import TracebackType


# --- 1. Errores de inventario --------------------------------------------
class ErrorInventario(Exception):
    """Base de los errores de inventario."""


class ProductoNoEncontrado(ErrorInventario):
    def __init__(self, sku: str) -> None:
        super().__init__(f"Producto no encontrado: {sku}")
        self.sku = sku


class StockInsuficiente(ErrorInventario):
    def __init__(self, sku: str, disponible: int, solicitado: int) -> None:
        super().__init__(
            f"Stock insuficiente para {sku}: disponible {disponible}, solicitado {solicitado}"
        )
        self.sku = sku
        self.disponible = disponible
        self.solicitado = solicitado


def vender(inventario: dict[str, int], sku: str, cantidad: int) -> int:
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero")
    if sku not in inventario:
        raise ProductoNoEncontrado(sku)
    disponible = inventario[sku]
    if cantidad > disponible:
        raise StockInsuficiente(sku, disponible, cantidad)
    inventario[sku] = disponible - cantidad
    return inventario[sku]


# --- 2. Carrito con dunders ---------------------------------------------
class Carrito:
    def __init__(self) -> None:
        self._items: list[tuple[str, float]] = []

    def agregar(self, nombre: str, precio: float) -> None:
        self._items.append((nombre, precio))

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self):
        return iter(self._items)

    def __contains__(self, nombre: object) -> bool:
        return any(item == nombre for item, _ in self._items)

    def __getitem__(self, indice: int) -> tuple[str, float]:
        return self._items[indice]

    @property
    def total(self) -> float:
        return round(sum(precio for _, precio in self._items), 2)


# --- 3. Transacción ------------------------------------------------------
class BaseFalsa:
    def __init__(self) -> None:
        self.datos: dict[str, int] = {"saldo": 100}
        self.confirmado = False
        self.revertido = False

    def commit(self) -> None:
        self.confirmado = True

    def rollback(self) -> None:
        self.revertido = True


class Transaccion:
    def __init__(self, db: BaseFalsa) -> None:
        self._db = db
        self._respaldo: dict[str, int] = {}

    def __enter__(self) -> BaseFalsa:
        self._respaldo = dict(self._db.datos)
        return self._db

    def __exit__(
        self,
        tipo: type[BaseException] | None,
        valor: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        if tipo is None:
            self._db.commit()
        else:
            self._db.datos = self._respaldo
            self._db.revertido = True
        return False


# --- 4. Dinero -----------------------------------------------------------
@dataclass(frozen=True, slots=True)
class Dinero:
    cantidad: Decimal
    moneda: str = "EUR"

    def __post_init__(self) -> None:
        if self.cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")

    def _compatible(self, otro: Dinero) -> None:
        if self.moneda != otro.moneda:
            raise ValueError("No se pueden operar monedas distintas")

    def __add__(self, otro: object) -> Dinero:
        if not isinstance(otro, Dinero):
            return NotImplemented
        self._compatible(otro)
        return Dinero(self.cantidad + otro.cantidad, self.moneda)

    def __sub__(self, otro: object) -> Dinero:
        if not isinstance(otro, Dinero):
            return NotImplemented
        self._compatible(otro)
        return Dinero(self.cantidad - otro.cantidad, self.moneda)

    def __mul__(self, factor: object) -> Dinero:
        if not isinstance(factor, (int, Decimal)):
            return NotImplemented
        return Dinero(self.cantidad * factor, self.moneda)

    def __str__(self) -> str:
        return f"{self.cantidad:.2f} {self.moneda}"


# --- 5. Historial --------------------------------------------------------
class Historial:
    def __init__(self) -> None:
        self._eventos: list[str] = []

    def agregar(self, evento: str) -> None:
        self._eventos.append(evento)

    def __len__(self) -> int:
        return len(self._eventos)

    def __iter__(self):
        return iter(self._eventos)

    def __getitem__(self, indice: int | slice) -> str | list[str]:
        return self._eventos[indice]

    @property
    def ultimo(self) -> str | None:
        return self._eventos[-1] if self._eventos else None
