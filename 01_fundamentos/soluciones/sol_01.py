"""Soluciones de referencia · 01 Fundamentos."""

from __future__ import annotations


class Termometro:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius

    def a_fahrenheit(self) -> float:
        return self.celsius * 9 / 5 + 32

    def a_kelvin(self) -> float:
        return self.celsius + 273.15

    @classmethod
    def desde_fahrenheit(cls, fahrenheit: float) -> Termometro:
        return cls((fahrenheit - 32) * 5 / 9)

    @classmethod
    def desde_kelvin(cls, kelvin: float) -> Termometro:
        return cls(kelvin - 273.15)

    def __repr__(self) -> str:
        return f"Termometro(celsius={self.celsius!r})"


class Producto:
    def __init__(self, nombre: str, precio: float, stock: int = 0) -> None:
        self.nombre = nombre
        self.precio = precio
        self.stock = stock

    def valor_inventario(self) -> float:
        return self.precio * self.stock

    def hay_stock(self, cantidad: int) -> bool:
        return self.stock >= cantidad

    @classmethod
    def desde_dict(cls, datos: dict[str, str | float | int]) -> Producto:
        return cls(
            nombre=str(datos["nombre"]),
            precio=float(datos["precio"]),
            stock=int(datos.get("stock", 0)),
        )

    def __repr__(self) -> str:
        return f"Producto(nombre={self.nombre!r}, precio={self.precio!r}, stock={self.stock!r})"


class ContadorInstancias:
    _total: int = 0

    def __init__(self) -> None:
        # type(self) apunta a la clase real, incluso en subclases.
        # Con self._total += 1 crearíamos un atributo de instancia.
        type(self)._total += 1

    @classmethod
    def total_creados(cls) -> int:
        return cls._total

    @classmethod
    def reiniciar(cls) -> None:
        cls._total = 0


class Rectangulo:
    def __init__(self, base: float, altura: float) -> None:
        self.base = base
        self.altura = altura

    def area(self) -> float:
        return self.base * self.altura

    def perimetro(self) -> float:
        return 2 * (self.base + self.altura)

    def es_cuadrado(self) -> bool:
        return self.base == self.altura

    @classmethod
    def cuadrado(cls, lado: float) -> Rectangulo:
        return cls(base=lado, altura=lado)

    def escalar(self, factor: float) -> Rectangulo:
        return Rectangulo(base=self.base * factor, altura=self.altura * factor)

    def __repr__(self) -> str:
        return f"Rectangulo(base={self.base!r}, altura={self.altura!r})"


class CuentaBancaria:
    def __init__(self, titular: str, saldo: float = 0.0) -> None:
        self.titular = titular
        self.saldo = saldo

    def depositar(self, monto: float) -> float:
        if not self.es_monto_valido(monto):
            raise ValueError("El monto debe ser mayor que cero")
        self.saldo += monto
        return self.saldo

    def retirar(self, monto: float) -> float:
        if not self.es_monto_valido(monto):
            raise ValueError("El monto debe ser mayor que cero")
        if monto > self.saldo:
            raise ValueError("Saldo insuficiente")
        self.saldo -= monto
        return self.saldo

    @staticmethod
    def es_monto_valido(monto: float) -> bool:
        return monto > 0

    def __repr__(self) -> str:
        return f"CuentaBancaria(titular={self.titular!r}, saldo={self.saldo!r})"
