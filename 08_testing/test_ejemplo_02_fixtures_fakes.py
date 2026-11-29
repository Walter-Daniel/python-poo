"""Ejemplo 02: fixtures, fakes y testeo de servicio.

Ejecuta:
    uv run pytest 08_testing/test_ejemplo_02_fixtures_fakes.py -v
"""

from __future__ import annotations

import pytest
from codigo_a_testear import ServicioProductos


def test_crear_producto(servicio: ServicioProductos) -> None:
    producto = servicio.crear("Teclado", 49.9, stock=3)
    assert producto.id == 1
    assert servicio.obtener(1) == producto


def test_ids_incrementales(servicio: ServicioProductos) -> None:
    primero = servicio.crear("Teclado", 49.9)
    segundo = servicio.crear("Mouse", 19.9)
    assert (primero.id, segundo.id) == (1, 2)


def test_cada_test_tiene_su_propio_servicio(servicio: ServicioProductos) -> None:
    # Este test no ve el producto creado en los anteriores: la fixture es function-scoped.
    assert servicio.listar() == []


def test_vender_sin_stock_no_modifica() -> None:
    class RepoQueRegistra:
        def __init__(self) -> None:
            self.datos: dict[int, object] = {}
            self.guardados: list[int] = []

        def guardar(self, producto: object) -> None:
            self.guardados.append(producto.id)  # type: ignore[attr-defined]
            self.datos[producto.id] = producto  # type: ignore[attr-defined]

        def obtener(self, producto_id: int) -> object | None:
            return self.datos.get(producto_id)

        def listar(self) -> list[object]:
            return list(self.datos.values())

    repo = RepoQueRegistra()
    servicio = ServicioProductos(repo)  # type: ignore[arg-type]
    servicio.crear("Teclado", 49.9, stock=1)
    repo.guardados.clear()

    with pytest.raises(ValueError, match="Stock insuficiente"):
        servicio.vender(1, 2)

    # El fake demuestra que, al fallar, no se guardó nada nuevo.
    assert repo.guardados == []


def test_producto_inexistente(servicio: ServicioProductos) -> None:
    with pytest.raises(LookupError, match="Producto no encontrado: 9"):
        servicio.obtener(9)
