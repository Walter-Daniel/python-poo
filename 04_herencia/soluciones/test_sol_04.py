"""Tests de referencia · 04 Herencia y composición."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from sol_04 import (
    Animal,
    ConEtiquetas,
    ConTimestamp,
    Cuadrado,
    Empleado,
    EmpleadoComision,
    EmpleadoFijo,
    EmpleadoPorHora,
    NotificadorConsola,
    Pajaro,
    Perro,
    Pez,
    Producto,
    Rectangulo,
    ServicioPedidos,
    calcular_nomina,
    describir,
)


class TestNomina:
    def test_pago_fijo(self) -> None:
        assert EmpleadoFijo("Ana", 2000).calcular_pago() == pytest.approx(2000)

    def test_pago_por_hora(self) -> None:
        assert EmpleadoPorHora("Luis", 15, 8).calcular_pago() == pytest.approx(120)

    def test_pago_con_comision(self) -> None:
        empleado = EmpleadoComision("Eva", 1000, 5000, 10)
        assert empleado.calcular_pago() == pytest.approx(1500)

    def test_nomina_suma_todos(self) -> None:
        empleados: list[Empleado] = [
            EmpleadoFijo("Ana", 2000),
            EmpleadoPorHora("Luis", 15, 8),
            EmpleadoComision("Eva", 1000, 5000, 10),
        ]
        assert calcular_nomina(empleados) == pytest.approx(3620)

    def test_por_hora_guarda_tarifa(self) -> None:
        empleado = EmpleadoPorHora("Luis", 15, 8)
        assert empleado.tarifa_hora == 15
        assert empleado.horas == 8

    def test_es_subclase(self) -> None:
        assert isinstance(EmpleadoPorHora("Luis", 15, 8), Empleado)


class TestRectangulo:
    def test_area_y_perimetro(self) -> None:
        rectangulo = Rectangulo(4, 3)
        assert rectangulo.area == 12
        assert rectangulo.perimetro == 14

    def test_es_cuadrado(self) -> None:
        assert Rectangulo(4, 3).es_cuadrado is False
        assert Cuadrado(3).es_cuadrado is True

    def test_cuadrado_es_rectangulo(self) -> None:
        cuadrado = Cuadrado(2)
        assert isinstance(cuadrado, Rectangulo)
        assert cuadrado.area == 4

    def test_solo_lectura(self) -> None:
        with pytest.raises(AttributeError):
            Cuadrado(2).base = 10  # type: ignore[misc]

    def test_con_dimensiones_no_muta(self) -> None:
        rectangulo = Rectangulo(4, 3)
        nuevo = rectangulo.con_dimensiones(5, 5)
        assert rectangulo.area == 12
        assert nuevo.area == 25

    def test_cuadrado_con_dimensiones_devuelve_rectangulo(self) -> None:
        nuevo = Cuadrado(2).con_dimensiones(5, 3)
        assert type(nuevo) is Rectangulo
        assert nuevo.area == 15


class TestMixins:
    def test_timestamp(self) -> None:
        producto = Producto("Teclado")
        assert isinstance(producto.creado_en, datetime)
        assert producto.creado_en.tzinfo is UTC

    def test_etiquetas_iniciales(self) -> None:
        assert Producto("Teclado").etiquetas == ()

    def test_agregar_etiqueta_normaliza(self) -> None:
        producto = Producto("Teclado")
        producto.agregar_etiqueta("  Gamer ")
        assert producto.etiquetas == ("gamer",)

    def test_etiqueta_vacia(self) -> None:
        with pytest.raises(ValueError, match="no puede estar vacía"):
            Producto("Teclado").agregar_etiqueta("   ")

    def test_etiquetas_no_mutables(self) -> None:
        producto = Producto("Teclado")
        with pytest.raises(AttributeError):
            producto.etiquetas.append("x")  # type: ignore[attr-defined]

    def test_mro_cooperativo(self) -> None:
        assert Producto.__mro__[:3] == (Producto, ConTimestamp, ConEtiquetas)


class TestComposicion:
    def test_confirmar(self) -> None:
        notificador = NotificadorConsola()
        servicio = ServicioPedidos(notificador)
        respuesta = servicio.confirmar(7, "ana@x.com")
        assert respuesta == "CONSOLA -> ana@x.com: Pedido 7 confirmado"
        assert notificador.enviados == [("ana@x.com", "Pedido 7 confirmado")]

    def test_cancelar(self) -> None:
        notificador = NotificadorConsola()
        ServicioPedidos(notificador).cancelar(7, "ana@x.com")
        assert notificador.enviados == [("ana@x.com", "Pedido 7 cancelado")]

    def test_acepta_cualquier_notificador(self) -> None:
        class Fake:
            def __init__(self) -> None:
                self.llamadas: list[tuple[str, str]] = []

            def enviar(self, destino: str, mensaje: str) -> str:
                self.llamadas.append((destino, mensaje))
                return "ok"

        fake = Fake()
        assert ServicioPedidos(fake).confirmar(1, "x") == "ok"  # type: ignore[arg-type]
        assert len(fake.llamadas) == 1


class TestAnimales:
    def test_sonidos_y_desplazamientos(self) -> None:
        assert Perro("Toby").sonido() == "guau"
        assert Perro("Toby").desplazarse() == "corre"
        assert Pajaro("Pío").desplazarse() == "vuela"
        assert Pez("Nemo").desplazarse() == "nada"

    def test_describir(self) -> None:
        animales = [Perro("Toby"), Pajaro("Pío"), Pez("Nemo")]
        assert describir(animales) == [
            "Toby: guau y corre",
            "Pío: pío y vuela",
            "Nemo: blub y nada",
        ]

    def test_base_no_promete_volar(self) -> None:
        assert not hasattr(Animal, "volar")
        assert Animal("Genérico").sonido() == "..."
        assert Animal("Genérico").desplazarse() == "se mueve"
