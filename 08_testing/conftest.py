"""Fixtures compartidas por todos los tests de 08_testing (y subcarpetas)."""

from __future__ import annotations

import pytest
from codigo_a_testear import RepoMemoria, ServicioProductos


@pytest.fixture
def servicio() -> ServicioProductos:
    """Servicio nuevo con repositorio limpio para cada test."""
    return ServicioProductos(RepoMemoria())
