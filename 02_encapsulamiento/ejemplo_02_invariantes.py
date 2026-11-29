"""Invariantes y estado interno: saldo protegido y carrito sin fugas.

Ejecuta:
    uv run python 02_encapsulamiento/ejemplo_02_invariantes.py
"""

from __future__ import annotations


class Cuenta:
    """Invariante: el saldo nunca es negativo y solo cambia por depositar/retirar."""

    def __init__(self, titular: str, saldo: float = 0.0) -> None:
        if saldo < 0:
            raise ValueError("El saldo inicial no puede ser negativo")
        self.titular = titular
        self._saldo = saldo
        self._movimientos: list[tuple[str, float]] = [("saldo_inicial", saldo)]

    @property
    def saldo(self) -> float:
        # Sin setter: el saldo es de solo lectura desde fuera.
        return self._saldo

    @property
    def movimientos(self) -> tuple[tuple[str, float], ...]:
        # Tupla: el cliente no puede añadir movimientos a mano.
        return tuple(self._movimientos)

    def depositar(self, monto: float) -> None:
        if monto <= 0:
            raise ValueError("El monto debe ser mayor que cero")
        self._saldo += monto
        self._movimientos.append(("deposito", monto))

    def retirar(self, monto: float) -> None:
        if monto <= 0:
            raise ValueError("El monto debe ser mayor que cero")
        if monto > self._saldo:
            raise ValueError(f"Saldo insuficiente: hay {self._saldo:.2f}")
        self._saldo -= monto
        self._movimientos.append(("retiro", monto))


class Carrito:
    def __init__(self) -> None:
        self._items: list[tuple[str, float]] = []

    @property
    def items(self) -> tuple[tuple[str, float], ...]:
        return tuple(self._items)

    @property
    def total(self) -> float:
        return round(sum(precio for _, precio in self._items), 2)

    @property
    def esta_vacio(self) -> bool:
        return not self._items

    def agregar(self, nombre: str, precio: float) -> None:
        if precio <= 0:
            raise ValueError("El precio debe ser mayor que cero")
        self._items.append((nombre, precio))

    def quitar(self, nombre: str) -> None:
        for indice, (item, _) in enumerate(self._items):
            if item == nombre:
                del self._items[indice]
                return
        raise ValueError(f"'{nombre}' no está en el carrito")


def main() -> None:
    print("--- cuenta: el invariante se mantiene pase lo que pase ---")
    cuenta = Cuenta("Ana", 100)
    cuenta.depositar(50)
    print(f"saldo: {cuenta.saldo:.2f}")

    try:
        cuenta.retirar(500)
    except ValueError as error:
        print(f"retiro rechazado: {error}")
    print(f"saldo intacto: {cuenta.saldo:.2f}")

    try:
        cuenta.saldo = 1_000_000  # type: ignore[misc]
    except AttributeError as error:
        print(f"no se puede asignar el saldo: {error}")

    print(f"movimientos: {cuenta.movimientos}")

    print("\n--- carrito: la lista interna no se filtra ---")
    carrito = Carrito()
    carrito.agregar("Teclado", 49.9)
    carrito.agregar("Mouse", 19.9)
    print(f"items: {carrito.items}, total: {carrito.total}")

    try:
        carrito.items.append(("Gratis", 0.0))  # type: ignore[attr-defined]
    except AttributeError as error:
        print(f"no se puede mutar desde fuera: {error}")

    try:
        carrito.quitar("Monitor")
    except ValueError as error:
        print(f"quitar inexistente: {error}")

    carrito.quitar("Mouse")
    print(f"tras quitar Mouse: {carrito.items}, total: {carrito.total}")


if __name__ == "__main__":
    main()
