"""Identidad, igualdad y hash.

Ejecuta:
    uv run python 03_identidad_valor/ejemplo_01_eq_hash.py
"""

from __future__ import annotations


class SinEq:
    """Comportamiento por defecto: igualdad por identidad."""

    def __init__(self, nombre: str) -> None:
        self.nombre = nombre


class Producto:
    """Entidad: dos productos con el mismo id son el mismo producto."""

    def __init__(self, id_: int, nombre: str) -> None:
        self.id = id_
        self.nombre = nombre

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Producto):
            return NotImplemented
        return self.id == otro.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return f"Producto(id={self.id!r}, nombre={self.nombre!r})"


class Punto:
    """Mutable con __eq__ y sin __hash__: Python lo deja inutilizable como clave."""

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Punto):
            return NotImplemented
        return (self.x, self.y) == (otro.x, otro.y)


def main() -> None:
    print("--- por defecto, == es identidad ---")
    a, b = SinEq("Teclado"), SinEq("Teclado")
    print(f"a == b -> {a == b}")
    print(f"a is b -> {a is b}")

    print("\n--- entidad: igualdad por id ---")
    p1 = Producto(7, "Teclado")
    p2 = Producto(7, "Teclado gamer")
    p3 = Producto(8, "Mouse")
    print(f"p1 == p2 -> {p1 == p2}   (mismo id, distinto nombre)")
    print(f"p1 == p3 -> {p1 == p3}")
    print(f"p1 is p2 -> {p1 is p2}   (objetos distintos)")

    print("\n--- el hash hace que funcione en set y dict ---")
    productos = {p1, p2, p3}
    print(f"set de 3 objetos -> {len(productos)} elementos: {productos}")

    stock = {p1: 10, p3: 4}
    print(f"stock[p2] -> {stock[p2]}  (p2 encuentra el stock de p1)")

    print("\n--- objeto mutable con __eq__: unhashable ---")
    print(f"Punto(1, 2) == Punto(1, 2) -> {Punto(1, 2) == Punto(1, 2)}")
    try:
        hash(Punto(1, 2))
    except TypeError as error:
        print(f"TypeError: {error}")
    print(f"Punto.__hash__ es {Punto.__hash__}")

    print("\n--- el peligro de mutar una clave ---")
    clave = Producto(7, "Teclado")
    cache = {clave: "dato"}
    clave.id = 99  # mutamos la identidad: el hash cambia
    print(f"clave en cache -> {clave in cache}  (la entrada quedó huérfana)")


if __name__ == "__main__":
    main()
