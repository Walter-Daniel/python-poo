"""Excepciones de dominio: jerarquía, contexto y traducción.

Ejecuta:
    uv run python 06_avanzado/ejemplo_01_excepciones.py
"""

from __future__ import annotations


class ErrorDeTienda(Exception):
    """Base de todos los errores de negocio. El borde HTTP atrapa esta."""


class ProductoNoEncontrado(ErrorDeTienda):
    def __init__(self, sku: str) -> None:
        super().__init__(f"Producto no encontrado: {sku}")
        self.sku = sku


class StockInsuficiente(ErrorDeTienda):
    def __init__(self, sku: str, disponible: int, solicitado: int) -> None:
        super().__init__(
            f"Stock insuficiente para {sku}: disponible {disponible}, solicitado {solicitado}"
        )
        self.sku = sku
        self.disponible = disponible
        self.solicitado = solicitado


INVENTARIO = {"TECLADO": 3, "MOUSE": 10}


def buscar_stock(sku: str) -> int:
    try:
        return INVENTARIO[sku]
    except KeyError as error:
        # from error conserva la causa original en el traceback.
        raise ProductoNoEncontrado(sku) from error


def vender(sku: str, cantidad: int) -> int:
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero")
    disponible = buscar_stock(sku)
    if cantidad > disponible:
        raise StockInsuficiente(sku, disponible, cantidad)
    INVENTARIO[sku] = disponible - cantidad
    return INVENTARIO[sku]


def main() -> None:
    print("--- una venta válida ---")
    print(f"stock tras vender 2 TECLADO: {vender('TECLADO', 2)}")

    print("\n--- error de negocio con datos, no solo texto ---")
    try:
        vender("TECLADO", 5)
    except StockInsuficiente as error:
        print(f"mensaje: {error}")
        print(
            f"datos: sku={error.sku}, disponible={error.disponible}, solicitado={error.solicitado}"
        )

    print("\n--- la base común permite atrapar la categoría ---")
    for sku, cantidad in [("MONITOR", 1), ("MOUSE", 999)]:
        try:
            vender(sku, cantidad)
        except ErrorDeTienda as error:
            print(f"{type(error).__name__}: {error}")

    print("\n--- y los errores inesperados NO se disfrazan ---")
    try:
        vender("TECLADO", 0)
    except ErrorDeTienda:
        print("esto no debería imprimirse")
    except ValueError as error:
        print(f"ValueError (bug de quien llama, no de negocio): {error}")

    print("\n--- la causa original se conserva ---")
    try:
        buscar_stock("SILLA")
    except ProductoNoEncontrado as error:
        print(f"{error} | causa: {type(error.__cause__).__name__}: {error.__cause__}")


if __name__ == "__main__":
    main()
