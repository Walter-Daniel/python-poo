"""Soluciones de referencia · 04 Herencia y composición."""

from __future__ import annotations

from datetime import UTC, datetime


# --- 1. Nómina ------------------------------------------------------------
class Empleado:
    def __init__(self, nombre: str, salario_base: float) -> None:
        self.nombre = nombre
        self.salario_base = salario_base

    def calcular_pago(self) -> float:
        return self.salario_base

    def __repr__(self) -> str:
        return f"{type(self).__name__}(nombre={self.nombre!r})"


class EmpleadoFijo(Empleado):
    def __init__(self, nombre: str, salario_mensual: float) -> None:
        super().__init__(nombre, salario_mensual)

    def calcular_pago(self) -> float:
        return self.salario_base


class EmpleadoPorHora(Empleado):
    def __init__(self, nombre: str, tarifa_hora: float, horas: float) -> None:
        super().__init__(nombre, tarifa_hora)
        self.tarifa_hora = tarifa_hora
        self.horas = horas

    def calcular_pago(self) -> float:
        return self.tarifa_hora * self.horas


class EmpleadoComision(Empleado):
    def __init__(self, nombre: str, salario_base: float, ventas: float, porcentaje: float) -> None:
        super().__init__(nombre, salario_base)
        self.ventas = ventas
        self.porcentaje = porcentaje

    def calcular_pago(self) -> float:
        return self.salario_base + self.ventas * self.porcentaje / 100


def calcular_nomina(empleados: list[Empleado]) -> float:
    return round(sum(empleado.calcular_pago() for empleado in empleados), 2)


# --- 2. Rectángulo y cuadrado --------------------------------------------
class Rectangulo:
    def __init__(self, base: float, altura: float) -> None:
        self._base = base
        self._altura = altura

    @property
    def base(self) -> float:
        return self._base

    @property
    def altura(self) -> float:
        return self._altura

    @property
    def area(self) -> float:
        return self._base * self._altura

    @property
    def perimetro(self) -> float:
        return 2 * (self._base + self._altura)

    @property
    def es_cuadrado(self) -> bool:
        return self._base == self._altura

    def con_dimensiones(self, base: float, altura: float) -> Rectangulo:
        return Rectangulo(base, altura)

    def __repr__(self) -> str:
        return f"Rectangulo(base={self._base!r}, altura={self._altura!r})"


class Cuadrado(Rectangulo):
    # Sin setters, un cuadrado nunca deja de ser cuadrado: LSP se cumple.
    def __init__(self, lado: float) -> None:
        super().__init__(lado, lado)

    def con_dimensiones(self, base: float, altura: float) -> Rectangulo:
        # Devolver un cuadrado con dimensiones distintas sería inválido.
        return Rectangulo(base, altura)


# --- 3. Mixins ------------------------------------------------------------
class ConTimestamp:
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.creado_en = datetime.now(UTC)


class ConEtiquetas:
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self._etiquetas: list[str] = []

    @property
    def etiquetas(self) -> tuple[str, ...]:
        return tuple(self._etiquetas)

    def agregar_etiqueta(self, etiqueta: str) -> None:
        limpia = etiqueta.strip().lower()
        if not limpia:
            raise ValueError("La etiqueta no puede estar vacía")
        self._etiquetas.append(limpia)


class Producto(ConTimestamp, ConEtiquetas):
    def __init__(self, nombre: str) -> None:
        super().__init__()
        self.nombre = nombre


# --- 4. Composición ------------------------------------------------------
class NotificadorConsola:
    def __init__(self) -> None:
        self.enviados: list[tuple[str, str]] = []

    def enviar(self, destino: str, mensaje: str) -> str:
        self.enviados.append((destino, mensaje))
        return f"CONSOLA -> {destino}: {mensaje}"


class ServicioPedidos:
    def __init__(self, notificador: NotificadorConsola) -> None:
        self._notificador = notificador

    def confirmar(self, pedido_id: int, destino: str) -> str:
        return self._notificador.enviar(destino, f"Pedido {pedido_id} confirmado")

    def cancelar(self, pedido_id: int, destino: str) -> str:
        return self._notificador.enviar(destino, f"Pedido {pedido_id} cancelado")


# --- 5. Animales sin LSP roto -------------------------------------------
class Animal:
    def __init__(self, nombre: str) -> None:
        self.nombre = nombre

    def sonido(self) -> str:
        return "..."

    def desplazarse(self) -> str:
        return "se mueve"


class Perro(Animal):
    def sonido(self) -> str:
        return "guau"

    def desplazarse(self) -> str:
        return "corre"


class Pajaro(Animal):
    def sonido(self) -> str:
        return "pío"

    def desplazarse(self) -> str:
        return "vuela"


class Pez(Animal):
    def sonido(self) -> str:
        return "blub"

    def desplazarse(self) -> str:
        return "nada"


def describir(animales: list[Animal]) -> list[str]:
    return [f"{animal.nombre}: {animal.sonido()} y {animal.desplazarse()}" for animal in animales]
