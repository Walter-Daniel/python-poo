"""Dunders con propósito: un carrito iterable y un dinero aritmético.

Ejecuta:
    uv run python 06_avanzado/ejemplo_02_dunders.py
"""

from __future__ import annotations

from decimal import Decimal


class Carrito:
    def __init__(self) -> None:
        self._items: list[tuple[str, Decimal]] = []

    def agregar(self, nombre: str, precio: Decimal) -> None:
        self._items.append((nombre, precio))

    # len(carrito)
    def __len__(self) -> int:
        return len(self._items)

    # for nombre, precio in carrito
    def __iter__(self):
        return iter(self._items)

    # "Teclado" in carrito
    def __contains__(self, nombre: object) -> bool:
        return any(item == nombre for item, _ in self._items)

    # carrito[0]
    def __getitem__(self, indice: int) -> tuple[str, Decimal]:
        return self._items[indice]

    @property
    def total(self) -> Decimal:
        return sum((precio for _, precio in self._items), start=Decimal("0"))

    def __repr__(self) -> str:
        return f"Carrito({len(self)} items, total={self.total})"


class Dinero:
    def __init__(self, cantidad: Decimal, moneda: str = "EUR") -> None:
        if cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
        self.cantidad = cantidad
        self.moneda = moneda

    def __add__(self, otro: object) -> Dinero:
        if not isinstance(otro, Dinero):
            # NotImplemented permite que Python intente la operación reflejada
            # y, si tampoco existe, lance un TypeError claro.
            return NotImplemented
        if self.moneda != otro.moneda:
            raise ValueError("No se pueden sumar monedas distintas")
        return Dinero(self.cantidad + otro.cantidad, self.moneda)

    def __sub__(self, otro: object) -> Dinero:
        if not isinstance(otro, Dinero):
            return NotImplemented
        if self.moneda != otro.moneda:
            raise ValueError("No se pueden restar monedas distintas")
        return Dinero(self.cantidad - otro.cantidad, self.moneda)

    def __mul__(self, factor: object) -> Dinero:
        if not isinstance(factor, (int, Decimal)):
            return NotImplemented
        return Dinero(self.cantidad * factor, self.moneda)

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Dinero):
            return NotImplemented
        return (self.cantidad, self.moneda) == (otro.cantidad, otro.moneda)

    def __hash__(self) -> int:
        return hash((self.cantidad, self.moneda))

    def __repr__(self) -> str:
        return f"Dinero({self.cantidad!r}, {self.moneda!r})"

    def __str__(self) -> str:
        return f"{self.cantidad} {self.moneda}"


def main() -> None:
    carrito = Carrito()
    carrito.agregar("Teclado", Decimal("49.90"))
    carrito.agregar("Mouse", Decimal("19.90"))

    print("--- len, iter, contains, getitem ---")
    print(f"len(carrito) = {len(carrito)}")
    print(f"total = {carrito.total}")
    print("contenido:")
    for nombre, precio in carrito:
        print(f"  {nombre}: {precio}")
    print(f"'Teclado' in carrito -> {'Teclado' in carrito}")
    print(f"'Monitor' in carrito -> {'Monitor' in carrito}")
    print(f"carrito[0] = {carrito[0]}")
    print(f"list(carrito) = {list(carrito)}")

    print("\n--- aritmética de Dinero ---")
    a = Dinero(Decimal("10.00"))
    b = Dinero(Decimal("5.50"))
    print(f"{a} + {b} = {a + b}")
    print(f"{a} - {b} = {a - b}")
    print(f"{a} * 3 = {a * 3}")

    print("\n--- errores esperados ---")
    try:
        a + "dinero"
    except TypeError as error:
        print(f"TypeError: {error}")
    try:
        a + Dinero(Decimal("1"), "USD")
    except ValueError as error:
        print(f"ValueError: {error}")
    try:
        b - a
    except ValueError as error:
        print(f"ValueError (no hay saldo negativo): {error}")

    print("\n--- coherencia: len y iter cuentan lo mismo ---")
    print(f"len={len(carrito)}, iterados={len(list(carrito))}")


if __name__ == "__main__":
    main()
