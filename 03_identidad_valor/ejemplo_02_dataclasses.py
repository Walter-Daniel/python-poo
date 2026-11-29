"""Dataclasses: value objects inmutables y defaults seguros.

Ejecuta:
    uv run python 03_identidad_valor/ejemplo_02_dataclasses.py
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal


@dataclass(frozen=True, slots=True)
class Dinero:
    """Value object: inmutable, se compara por valor y se puede hashear."""

    cantidad: Decimal
    moneda: str = "EUR"

    def __post_init__(self) -> None:
        if self.cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
        # Normalizamos: 2 decimales y moneda en mayúsculas.
        normalizada = self.cantidad.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        object.__setattr__(self, "cantidad", normalizada)
        object.__setattr__(self, "moneda", self.moneda.upper())
        if not self.moneda:
            raise ValueError("La moneda no puede estar vacía")

    def __add__(self, otro: Dinero) -> Dinero:
        if not isinstance(otro, Dinero):
            return NotImplemented
        if self.moneda != otro.moneda:
            raise ValueError("No se pueden sumar monedas distintas")
        return Dinero(self.cantidad + otro.cantidad, self.moneda)

    def __str__(self) -> str:
        return f"{self.cantidad:.2f} {self.moneda}"


@dataclass
class Pedido:
    """Entidad mutable: el default mutable va con default_factory."""

    cliente: str
    lineas: list[str] = field(default_factory=list)

    def agregar(self, linea: str) -> None:
        self.lineas.append(linea)


def main() -> None:
    print("--- value object inmutable ---")
    precio = Dinero(Decimal("10.505"))
    print(f"precio normalizado: {precio}")
    print(f"repr: {precio!r}")

    print("\n--- aritmética con moneda ---")
    total = Dinero(Decimal("10.00")) + Dinero(Decimal("5.50"))
    print(f"total: {total}")
    try:
        Dinero(Decimal("1.00"), "EUR") + Dinero(Decimal("1.00"), "USD")
    except ValueError as error:
        print(f"error esperado: {error}")

    print("\n--- frozen: no se puede mutar ---")
    try:
        precio.cantidad = Decimal("99.00")  # type: ignore[misc]
    except Exception as error:  # FrozenInstanceError hereda de AttributeError
        print(f"{type(error).__name__}: {error}")

    print("\n--- igualdad por valor y hash ---")
    print(f"Dinero(10) == Dinero(10) -> {Dinero(Decimal('10')) == Dinero(Decimal('10.00'))}")
    cache = {Dinero(Decimal("10")): "precio base"}
    print(f"se puede usar como clave -> {cache[Dinero(Decimal('10.00'))]}")

    print("\n--- dos pedidos no comparten la lista ---")
    p1, p2 = Pedido("Ana"), Pedido("Luis")
    p1.agregar("Teclado")
    print(f"Ana:  {p1.lineas}")
    print(f"Luis: {p2.lineas}")

    print("\n--- validación al construir: no existe un Dinero inválido ---")
    try:
        Dinero(Decimal("-1"))
    except ValueError as error:
        print(f"error esperado: {error}")


if __name__ == "__main__":
    main()
