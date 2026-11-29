"""Context managers: commit o rollback garantizado.

Ejecuta:
    uv run python 06_avanzado/ejemplo_03_context_manager.py
"""

from __future__ import annotations

from contextlib import contextmanager
from types import TracebackType


class BaseFalsa:
    """Simula una base de datos transaccional."""

    def __init__(self) -> None:
        self.datos: dict[str, int] = {"saldo": 100}
        self.confirmado = False
        self.revertido = False

    def commit(self) -> None:
        self.confirmado = True

    def rollback(self) -> None:
        self.revertido = True


class Transaccion:
    """Context manager clásico con __enter__ / __exit__."""

    def __init__(self, db: BaseFalsa) -> None:
        self._db = db
        self._respaldo: dict[str, int] = {}

    def __enter__(self) -> BaseFalsa:
        self._respaldo = dict(self._db.datos)
        return self._db

    def __exit__(
        self,
        tipo: type[BaseException] | None,
        valor: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        if tipo is None:
            self._db.commit()
        else:
            self._db.datos = self._respaldo
            self._db.rollback()
        return False  # NO suprimir la excepción


@contextmanager
def transaccion(db: BaseFalsa):
    """La misma idea con contextlib: menos ceremonia."""
    respaldo = dict(db.datos)
    try:
        yield db
    except Exception:
        db.datos = respaldo
        db.revertido = True
        raise
    else:
        db.confirmado = True


def main() -> None:
    print("--- todo va bien: commit ---")
    db = BaseFalsa()
    with Transaccion(db) as conexion:
        conexion.datos["saldo"] -= 30
    print(f"datos: {db.datos}, confirmado: {db.confirmado}")

    print("\n--- excepción: rollback y la excepción se propaga ---")
    db2 = BaseFalsa()
    try:
        with Transaccion(db2) as conexion:
            conexion.datos["saldo"] -= 500
            raise RuntimeError("falló el pago")
    except RuntimeError as error:
        print(f"excepción propagada: {error}")
    print(f"datos: {db2.datos}, revertido: {db2.revertido}, confirmado: {db2.confirmado}")

    print("\n--- versión con @contextmanager ---")
    db3 = BaseFalsa()
    with transaccion(db3) as conexion:
        conexion.datos["saldo"] += 50
    print(f"datos: {db3.datos}, confirmado: {db3.confirmado}")

    print("\n--- el recurso se libera aunque el bloque falle ---")
    db4 = BaseFalsa()
    try:
        with transaccion(db4) as conexion:
            conexion.datos.clear()
            raise ValueError("boom")
    except ValueError:
        pass
    print(f"datos restaurados: {db4.datos}, revertido: {db4.revertido}")


if __name__ == "__main__":
    main()
