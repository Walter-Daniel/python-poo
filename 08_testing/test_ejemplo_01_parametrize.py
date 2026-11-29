"""Ejemplo 01: parametrize y casos límite.

Ejecuta:
    uv run pytest 08_testing/test_ejemplo_01_parametrize.py -v
"""

from __future__ import annotations

import pytest
from codigo_a_testear import dividir, es_mayor_de_edad


@pytest.mark.parametrize(
    ("edad", "esperado"),
    [(17, False), (18, True), (65, True), (0, False)],
    ids=["menor", "justo-18", "adulto", "bebé"],
)
def test_es_mayor_de_edad(edad: int, esperado: bool) -> None:
    assert es_mayor_de_edad(edad) is esperado


@pytest.mark.parametrize(
    ("a", "b", "esperado"),
    [(10, 2, 5.0), (1, 4, 0.25), (-9, 3, -3.0)],
)
def test_dividir(a: float, b: float, esperado: float) -> None:
    assert dividir(a, b) == pytest.approx(esperado)


def test_dividir_por_cero() -> None:
    with pytest.raises(ZeroDivisionError, match="No se puede dividir por cero"):
        dividir(1, 0)


def test_un_solo_caso_no_necesita_parametrize() -> None:
    # Si solo hay un caso, un test normal se lee mejor.
    assert dividir(0, 5) == 0
