"""@property: atributos calculados, validación y solo lectura.

Ejecuta:
    uv run python 02_encapsulamiento/ejemplo_01_property.py
"""

from __future__ import annotations

import math


class Circulo:
    def __init__(self, radio: float) -> None:
        # Asignamos a la property, no a _radio: así la validación no se duplica.
        self.radio = radio

    @property
    def radio(self) -> float:
        return self._radio

    @radio.setter
    def radio(self, valor: float) -> None:
        if valor <= 0:
            raise ValueError("El radio debe ser mayor que cero")
        self._radio = valor

    @property
    def diametro(self) -> float:
        return self._radio * 2

    @property
    def area(self) -> float:
        return math.pi * self._radio**2

    @property
    def perimetro(self) -> float:
        return 2 * math.pi * self._radio

    def escalar(self, factor: float) -> None:
        if factor <= 0:
            raise ValueError("El factor debe ser mayor que cero")
        self.radio = self._radio * factor


def main() -> None:
    circulo = Circulo(2)

    print("--- propiedades calculadas: se leen como atributos ---")
    print(f"radio      = {circulo.radio:.2f}")
    print(f"diámetro   = {circulo.diametro:.2f}")
    print(f"área       = {circulo.area:.2f}")
    print(f"perímetro  = {circulo.perimetro:.2f}")

    print("\n--- cambiar el radio recalcula el resto ---")
    circulo.radio = 5
    print(f"radio = {circulo.radio}, área = {circulo.area:.2f}")

    print("\n--- el setter rechaza estados inválidos ---")
    for valor in (0, -3):
        try:
            circulo.radio = valor
        except ValueError as error:
            print(f"radio = {valor}: {error}")
    print(f"el radio sigue siendo {circulo.radio}")

    print("\n--- area es de solo lectura ---")
    try:
        circulo.area = 100  # type: ignore[misc]
    except AttributeError as error:
        print(f"AttributeError: {error}")

    print("\n--- escalar usa el setter, así que también valida ---")
    circulo.escalar(2)
    print(f"tras escalar x2: radio = {circulo.radio}, área = {circulo.area:.2f}")


if __name__ == "__main__":
    main()
