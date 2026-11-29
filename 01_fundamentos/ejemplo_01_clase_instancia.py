"""Identidad, estado y atributos de clase vs de instancia.

Ejecuta:
    uv run python 01_fundamentos/ejemplo_01_clase_instancia.py
"""

from __future__ import annotations


class Producto:
    """Un producto de la tienda.

    ``iva`` es un atributo de CLASE: una sola copia compartida por todas las
    instancias. Sirve porque es un valor inmutable y global al negocio.
    """

    iva: float = 0.21

    def __init__(self, nombre: str, precio: float) -> None:
        # Atributos de INSTANCIA: cada objeto tiene los suyos.
        self.nombre = nombre
        self.precio = precio

    def precio_con_iva(self) -> float:
        return round(self.precio * (1 + self.iva), 2)


def main() -> None:
    teclado = Producto("Teclado", 49.9)
    mouse = Producto("Mouse", 19.9)

    print("--- identidad ---")
    print(f"id(teclado) = {id(teclado)}")
    print(f"id(mouse)   = {id(mouse)}")
    print(f"teclado is mouse -> {teclado is mouse}")
    print(f"isinstance(teclado, Producto) -> {isinstance(teclado, Producto)}")

    print("\n--- estado (solo lo propio de cada instancia) ---")
    print(f"teclado.__dict__ = {teclado.__dict__}")
    print(f"mouse.__dict__   = {mouse.__dict__}")

    print("\n--- el atributo de clase no está en __dict__ ---")
    print(f"'iva' in teclado.__dict__ -> {'iva' in teclado.__dict__}")
    print(f"teclado.iva = {teclado.iva}  (lo encuentra en la clase)")
    print(f"Producto.iva = {Producto.iva}")

    print("\n--- comportamiento ---")
    print(f"{teclado.nombre}: {teclado.precio_con_iva()} €")
    print(f"{mouse.nombre}: {mouse.precio_con_iva()} €")

    print("\n--- cambiar el IVA en la clase afecta a las instancias ---")
    Producto.iva = 0.10
    print(f"teclado.iva = {teclado.iva}, mouse.iva = {mouse.iva}")

    print("\n--- asignar en la instancia crea un atributo propio (sombrea) ---")
    teclado.iva = 0.04
    print(f"teclado.__dict__ = {teclado.__dict__}")
    print(f"teclado.iva = {teclado.iva}  (propio)")
    print(f"mouse.iva   = {mouse.iva}    (de la clase)")


if __name__ == "__main__":
    main()
