"""Soluciones de referencia · 02 Encapsulamiento."""

from __future__ import annotations


class Producto:
    def __init__(self, nombre: str, precio: float, stock: int = 0) -> None:
        self.nombre = nombre
        self.precio = precio  # pasa por el setter
        self.stock = stock

    @property
    def precio(self) -> float:
        return self._precio

    @precio.setter
    def precio(self, valor: float) -> None:
        if valor <= 0:
            raise ValueError("El precio debe ser mayor que cero")
        self._precio = valor

    @property
    def stock(self) -> int:
        return self._stock

    @stock.setter
    def stock(self, valor: int) -> None:
        if valor < 0:
            raise ValueError("El stock no puede ser negativo")
        self._stock = valor

    @property
    def valor_inventario(self) -> float:
        return self._precio * self._stock

    def vender(self, cantidad: int) -> int:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        if cantidad > self._stock:
            raise ValueError("Stock insuficiente")
        self._stock -= cantidad
        return self._stock

    def reponer(self, cantidad: int) -> int:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        self._stock += cantidad
        return self._stock

    def __repr__(self) -> str:
        return f"Producto(nombre={self.nombre!r}, precio={self._precio!r}, stock={self._stock!r})"


class Rango:
    def __init__(self, inicio: int, fin: int) -> None:
        if inicio > fin:
            raise ValueError("El inicio no puede ser mayor que el fin")
        self._inicio = inicio
        self._fin = fin

    @property
    def inicio(self) -> int:
        return self._inicio

    @property
    def fin(self) -> int:
        return self._fin

    @property
    def longitud(self) -> int:
        return self._fin - self._inicio

    def contiene(self, valor: int) -> bool:
        return self._inicio <= valor <= self._fin

    def __repr__(self) -> str:
        return f"Rango(inicio={self._inicio!r}, fin={self._fin!r})"


class Password:
    def __init__(self, valor: str) -> None:
        self.valor = valor

    @property
    def valor(self) -> str:
        # Sin getter útil: la contraseña no se lee, solo se verifica.
        raise AttributeError("La contraseña no se puede leer")

    @valor.setter
    def valor(self, nuevo: str) -> None:
        if len(nuevo) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        if not any(caracter.isdigit() for caracter in nuevo):
            raise ValueError("La contraseña debe contener al menos un número")
        if not any(caracter.isupper() for caracter in nuevo):
            raise ValueError("La contraseña debe contener al menos una mayúscula")
        self._valor = nuevo

    def verificar(self, candidato: str) -> bool:
        return candidato == self._valor

    def __repr__(self) -> str:
        return "Password(********)"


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

    @property
    def cantidad_items(self) -> int:
        return len(self._items)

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


class Cuenta:
    def __init__(self, titular: str, saldo: float = 0.0) -> None:
        if saldo < 0:
            raise ValueError("El saldo inicial no puede ser negativo")
        self.titular = titular
        self._saldo = saldo
        self._historial: list[tuple[str, float]] = [("saldo_inicial", saldo)]

    @property
    def saldo(self) -> float:
        return self._saldo

    @property
    def historial(self) -> tuple[tuple[str, float], ...]:
        return tuple(self._historial)

    def depositar(self, monto: float) -> None:
        if monto <= 0:
            raise ValueError("El monto debe ser mayor que cero")
        self._saldo += monto
        self._historial.append(("deposito", monto))

    def retirar(self, monto: float) -> None:
        if monto <= 0:
            raise ValueError("El monto debe ser mayor que cero")
        if monto > self._saldo:
            raise ValueError("Saldo insuficiente")
        self._saldo -= monto
        self._historial.append(("retiro", monto))

    def transferir(self, destino: Cuenta, monto: float) -> None:
        # Si retirar falla, no se toca la cuenta destino: el estado queda consistente.
        self.retirar(monto)
        destino.depositar(monto)

    def __repr__(self) -> str:
        return f"Cuenta(titular={self.titular!r}, saldo={self._saldo!r})"
