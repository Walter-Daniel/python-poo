"""Métodos de instancia, de clase y estáticos.

Ejecuta:
    uv run python 01_fundamentos/ejemplo_02_metodos.py
"""

from __future__ import annotations


class Producto:
    def __init__(self, nombre: str, precio: float) -> None:
        self.nombre = nombre
        self.precio = precio

    # --- método de instancia: usa self ---
    def precio_con_iva(self) -> float:
        return round(self.precio * 1.21, 2)

    # --- classmethod: constructor alternativo ---
    @classmethod
    def desde_dict(cls, datos: dict[str, str | float]) -> Producto:
        """Crea un producto a partir de un diccionario (ej. JSON de una API)."""
        return cls(nombre=str(datos["nombre"]), precio=float(datos["precio"]))

    @classmethod
    def desde_csv(cls, linea: str) -> Producto:
        """Crea un producto desde 'nombre;precio'."""
        nombre, precio = linea.split(";")
        return cls(nombre=nombre.strip(), precio=float(precio))

    # --- staticmethod: no necesita ni self ni cls ---
    @staticmethod
    def es_precio_valido(precio: float) -> bool:
        return precio > 0

    def __repr__(self) -> str:
        return f"Producto(nombre={self.nombre!r}, precio={self.precio!r})"


def main() -> None:
    normal = Producto("Monitor", 199.0)
    desde_json = Producto.desde_dict({"nombre": "Teclado", "precio": 49.9})
    desde_texto = Producto.desde_csv("Mouse; 19.90")

    print("Tres formas de crear el mismo tipo:")
    for producto in (normal, desde_json, desde_texto):
        print(f"  {producto!r} -> {producto.precio_con_iva()} €")

    print("\nEl classmethod recibe la clase, no la instancia:")
    print(f"  Producto.desde_dict es {Producto.desde_dict}")

    print("\nEl staticmethod es una función atada al tipo por contexto:")
    print(f"  ¿12.5 es válido? {Producto.es_precio_valido(12.5)}")
    print(f"  ¿-1 es válido?   {Producto.es_precio_valido(-1)}")

    print("\nOjo: también puedes llamar al staticmethod desde una instancia,")
    print("pero no recibe estado: no sabe quién es 'normal'.")
    print(f"  normal.es_precio_valido(0) -> {normal.es_precio_valido(0)}")


if __name__ == "__main__":
    main()
