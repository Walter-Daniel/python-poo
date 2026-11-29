"""super() y el MRO: el diamante explicado.

Ejecuta:
    uv run python 04_herencia/ejemplo_01_super_mro.py
"""

from __future__ import annotations


class A:
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        print("  A.__init__")

    def saludar(self) -> str:
        return "A"


class B(A):
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        print("  B.__init__")

    def saludar(self) -> str:
        # super() aquí NO es A: es el siguiente en el MRO de la instancia real.
        return "B -> " + super().saludar()


class C(A):
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        print("  C.__init__")

    def saludar(self) -> str:
        return "C -> " + super().saludar()


class D(B, C):
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        print("  D.__init__")


class SoloB(B):
    """Mismo B, otro MRO: aquí super() sí llega a A."""


def main() -> None:
    print("--- MRO de D (herencia múltiple) ---")
    for clase in D.__mro__:
        print(f"  {clase.__name__}")
    print(f"\nD().saludar() -> {D().saludar()}")

    print("\n--- MRO de SoloB ---")
    for clase in SoloB.__mro__:
        print(f"  {clase.__name__}")
    print(f"SoloB().saludar() -> {SoloB().saludar()}")

    print("\n--- orden de inicialización (cooperativo) ---")
    print("Creando D():")
    D()
    print("Cada __init__ llamó a super() y la cadena llegó hasta object.")

    print("\n--- el orden de las bases importa ---")
    print(f"D.__mro__ = {[c.__name__ for c in D.__mro__]}")
    print("Si D(C, B), el MRO sería C, B, A y el saludo empezaría por C.")


if __name__ == "__main__":
    main()
