"""__repr__ vs __str__: para quién es cada uno.

Ejecuta:
    uv run python 01_fundamentos/ejemplo_03_repr_str.py
"""

from __future__ import annotations


class Producto:
    def __init__(self, nombre: str, precio: float) -> None:
        self.nombre = nombre
        self.precio = precio

    def __repr__(self) -> str:
        # Inequívoco, pensado para depurar. Idealmente se puede reconstruir.
        return f"Producto(nombre={self.nombre!r}, precio={self.precio!r})"

    def __str__(self) -> str:
        # Legible para el usuario final.
        return f"{self.nombre} ({self.precio:.2f} €)"


class SinRepr:
    def __init__(self, nombre: str) -> None:
        self.nombre = nombre


def main() -> None:
    teclado = Producto("Teclado", 49.9)
    mouse = Producto("Mouse", 19.9)

    print("--- print usa __str__ ---")
    print(teclado)

    print("\n--- repr() es explícito ---")
    print(repr(teclado))

    print("\n--- una lista usa __repr__ de sus elementos ---")
    print([teclado, mouse])

    print("\n--- f-string: {p} usa str, {p!r} usa repr ---")
    print(f"{teclado} | {teclado!r}")

    print("\n--- sin __repr__, depurar es adivinar ---")
    print([SinRepr("Teclado")])

    print("\n--- en el depurador (o un assert) verías el repr ---")
    print(f"assert teclado == teclado  ->  {teclado!r} == {teclado!r}")


if __name__ == "__main__":
    main()
