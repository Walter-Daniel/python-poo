"""El bug del atributo de clase mutable (y cómo arreglarlo).

Ejecuta:
    uv run python 01_fundamentos/ejemplo_04_bug_atributo_clase.py
"""

from __future__ import annotations


class CarritoMal:
    """El error: la lista vive en la clase, no en cada instancia."""

    items: list[str] = []  # noqa: RUF012 - a propósito, es el bug

    def agregar(self, item: str) -> None:
        self.items.append(item)


class CarritoBien:
    """La solución: estado mutable creado en __init__."""

    def __init__(self) -> None:
        self.items: list[str] = []

    def agregar(self, item: str) -> None:
        self.items.append(item)

    def ver(self) -> tuple[str, ...]:
        # Devolvemos una tupla: quien recibe no puede mutar el estado interno.
        return tuple(self.items)


def main() -> None:
    print("--- MAL: dos carritos comparten la misma lista ---")
    a, b = CarritoMal(), CarritoMal()
    a.agregar("teclado")
    print(f"carrito A: {a.items}")
    print(f"carrito B: {b.items}   <- no agregamos nada y aparece el teclado")
    print(f"a.items is b.items -> {a.items is b.items}")

    print("\n--- BIEN: cada carrito tiene su propia lista ---")
    c, d = CarritoBien(), CarritoBien()
    c.agregar("teclado")
    print(f"carrito C: {c.ver()}")
    print(f"carrito D: {d.ver()}")
    print(f"c.items is d.items -> {c.items is d.items}")

    print("\n--- y no se puede mutar desde fuera ---")
    vista = c.ver()
    print(f"tipo devuelto: {type(vista).__name__}")
    try:
        vista.append("hack")  # type: ignore[attr-defined]
    except AttributeError as error:
        print(f"AttributeError esperado: {error}")
    print(f"carrito C sigue igual: {c.ver()}")


if __name__ == "__main__":
    main()
