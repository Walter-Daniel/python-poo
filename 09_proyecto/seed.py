"""Carga productos de ejemplo en la base de datos.

Uso:
    uv run python 09_proyecto/seed.py

Es idempotente: si ya hay productos, no inserta nada.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from decimal import Decimal

from tienda.domain.dinero import Dinero
from tienda.domain.producto import Producto
from tienda.infrastructure.db import SessionLocal, crear_tablas
from tienda.infrastructure.repos_sql import RepositorioProductosSQL

PRODUCTOS = [
    ("Teclado mecánico", "49.90", 15),
    ("Mouse inalámbrico", "19.90", 30),
    ('Monitor 27"', "199.00", 8),
    ("Webcam HD", "35.50", 12),
    ("Hub USB-C", "24.00", 20),
]


def main() -> None:
    crear_tablas()
    with SessionLocal() as session:
        repo = RepositorioProductosSQL(session)
        if repo.listar():
            print("La base de datos ya tiene productos; no se inserta nada.")
            return

        for nombre, precio, stock in PRODUCTOS:
            repo.guardar(
                Producto(
                    id=None,
                    nombre=nombre,
                    precio=Dinero(Decimal(precio)),
                    stock=stock,
                )
            )

        print(f"Insertados {len(PRODUCTOS)} productos:")
        for producto in repo.listar():
            print(
                f"  [{producto.id}] {producto.nombre:<20} {producto.precio}  stock {producto.stock}"
            )


if __name__ == "__main__":
    main()
