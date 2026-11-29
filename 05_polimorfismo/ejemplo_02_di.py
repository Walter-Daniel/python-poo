"""Inyección de dependencias por constructor.

Ejecuta:
    uv run python 05_polimorfismo/ejemplo_02_di.py
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


@dataclass
class Producto:
    id: int
    nombre: str
    precio: Decimal
    stock: int = 0


class RepositorioProductos(Protocol):
    """Puerto: lo que la aplicación necesita del almacenamiento."""

    def guardar(self, producto: Producto) -> None: ...
    def obtener(self, id_: int) -> Producto | None: ...
    def listar(self) -> list[Producto]: ...


class RepoMemoria:
    """Adaptador concreto: suficiente para tests y para empezar."""

    def __init__(self) -> None:
        self._datos: dict[int, Producto] = {}

    def guardar(self, producto: Producto) -> None:
        self._datos[producto.id] = producto

    def obtener(self, id_: int) -> Producto | None:
        return self._datos.get(id_)

    def listar(self) -> list[Producto]:
        return list(self._datos.values())


class ServicioCatalogo:
    def __init__(self, repo: RepositorioProductos) -> None:
        # Depende del PUERTO, no de RepoMemoria ni de SQL.
        self._repo = repo
        self._siguiente_id = 1

    def registrar(self, nombre: str, precio: Decimal, stock: int = 0) -> Producto:
        producto = Producto(self._siguiente_id, nombre, precio, stock)
        self._siguiente_id += 1
        self._repo.guardar(producto)
        return producto

    def obtener(self, id_: int) -> Producto:
        producto = self._repo.obtener(id_)
        if producto is None:
            raise LookupError(f"No existe el producto {id_}")
        return producto

    def listar(self) -> list[Producto]:
        return self._repo.listar()


class RepoQueFalla:
    """Doble de test: demuestra que el servicio no sabe qué implementación usa."""

    def __init__(self) -> None:
        self.llamadas: list[str] = []

    def guardar(self, producto: Producto) -> None:
        self.llamadas.append(f"guardar:{producto.id}")

    def obtener(self, id_: int) -> Producto | None:
        self.llamadas.append(f"obtener:{id_}")
        return Producto(id_, "Fantasma", Decimal("1.00"))

    def listar(self) -> list[Producto]:
        self.llamadas.append("listar")
        return []


def main() -> None:
    print("--- producción: repositorio en memoria ---")
    servicio = ServicioCatalogo(RepoMemoria())
    teclado = servicio.registrar("Teclado", Decimal("49.90"), stock=3)
    servicio.registrar("Mouse", Decimal("19.90"), stock=10)
    print(f"creado: {teclado}")
    print(f"listado: {servicio.listar()}")
    print(f"obtener(1): {servicio.obtener(1)}")

    print("\n--- test: el mismo servicio con otro adaptador ---")
    repo_falso = RepoQueFalla()
    servicio_test = ServicioCatalogo(repo_falso)
    servicio_test.registrar("Monitor", Decimal("199.00"))
    print(f"servicio_test.obtener(42) -> {servicio_test.obtener(42)}")
    print(f"llamadas al repo falso: {repo_falso.llamadas}")

    print("\n--- el servicio nunca hizo 'import sqlalchemy' ni 'if isinstance' ---")
    print(f"tipo del repo en producción: {type(servicio._repo).__name__}")
    print(f"tipo del repo en test:       {type(servicio_test._repo).__name__}")


if __name__ == "__main__":
    main()
