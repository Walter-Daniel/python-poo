"""Tests de referencia · 05 Polimorfismo y contratos."""

from __future__ import annotations

import json

import pytest
from sol_05 import (
    DescuentoFijo,
    DescuentoPorcentaje,
    Exportador,
    ExportadorCSV,
    ExportadorJSON,
    Pagina,
    Producto,
    RepoMemoria,
    ServicioConsulta,
    ServicioProductos,
    SinDescuento,
    exportar_pedidos,
    total_final,
)


class TestRepositorio:
    def test_asigna_ids_incrementales(self) -> None:
        servicio = ServicioProductos(RepoMemoria())
        primero = servicio.crear("Teclado", 10.0)
        segundo = servicio.crear("Mouse", 5.0)
        assert (primero.id, segundo.id) == (1, 2)

    def test_obtener_inexistente(self) -> None:
        servicio = ServicioProductos(RepoMemoria())
        with pytest.raises(LookupError, match="No existe el producto 7"):
            servicio.obtener(7)

    def test_listar(self) -> None:
        servicio = ServicioProductos(RepoMemoria())
        servicio.crear("Teclado", 10.0)
        servicio.crear("Mouse", 5.0)
        assert [producto.nombre for producto in servicio.listar()] == ["Teclado", "Mouse"]

    def test_reponer(self) -> None:
        servicio = ServicioProductos(RepoMemoria())
        producto = servicio.crear("Teclado", 10.0, stock=2)
        assert servicio.reponer(producto.id, 3).stock == 5

    def test_reponer_cantidad_invalida(self) -> None:
        servicio = ServicioProductos(RepoMemoria())
        producto = servicio.crear("Teclado", 10.0)
        with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
            servicio.reponer(producto.id, 0)

    def test_acepta_fake_sin_heredar(self) -> None:
        class FakeRepo:
            def __init__(self) -> None:
                self.datos: dict[int, Producto] = {}
                self.llamadas: list[str] = []

            def guardar(self, producto: Producto) -> None:
                self.llamadas.append("guardar")
                self.datos[producto.id] = producto

            def obtener(self, id_: int) -> Producto | None:
                self.llamadas.append("obtener")
                return self.datos.get(id_)

            def listar(self) -> list[Producto]:
                self.llamadas.append("listar")
                return list(self.datos.values())

        fake = FakeRepo()
        servicio = ServicioProductos(fake)  # type: ignore[arg-type]
        producto = servicio.crear("Monitor", 199.0)
        assert servicio.obtener(producto.id) == producto
        assert fake.llamadas == ["guardar", "obtener"]


class TestDescuentos:
    def test_sin_descuento(self) -> None:
        assert total_final(100, SinDescuento()) == 100.0

    def test_porcentaje(self) -> None:
        assert total_final(100, DescuentoPorcentaje(10)) == 90.0

    def test_porcentaje_del_cien(self) -> None:
        assert total_final(100, DescuentoPorcentaje(100)) == 0.0

    def test_fijo(self) -> None:
        assert total_final(50, DescuentoFijo(20)) == 30.0

    def test_fijo_no_deja_negativo(self) -> None:
        assert total_final(30, DescuentoFijo(100)) == 0.0

    def test_redondeo(self) -> None:
        assert total_final(99.99, DescuentoPorcentaje(15)) == 84.99

    @pytest.mark.parametrize("porcentaje", [-1, 101])
    def test_porcentaje_invalido(self, porcentaje: float) -> None:
        with pytest.raises(ValueError, match="entre 0 y 100"):
            DescuentoPorcentaje(porcentaje)

    def test_monto_negativo(self) -> None:
        with pytest.raises(ValueError, match="no puede ser negativo"):
            DescuentoFijo(-1)


class TestExportadores:
    def test_csv(self) -> None:
        filas = [{"id": 1, "total": 10.0}]
        assert ExportadorCSV().exportar(filas) == "id,total\n1,10.0"

    def test_csv_varias_filas(self) -> None:
        filas = [{"id": 1, "total": 10.0}, {"id": 2, "total": 20.0}]
        assert ExportadorCSV().exportar(filas) == "id,total\n1,10.0\n2,20.0"

    def test_csv_vacio(self) -> None:
        assert ExportadorCSV().exportar([]) == ""

    def test_json(self) -> None:
        filas = [{"id": 1, "cliente": "Ana"}]
        assert json.loads(ExportadorJSON().exportar(filas)) == filas

    def test_json_vacio(self) -> None:
        assert ExportadorJSON().exportar([]) == "[]"

    def test_no_se_puede_instanciar(self) -> None:
        with pytest.raises(TypeError):
            Exportador()  # type: ignore[abstract]

    def test_polimorfismo(self) -> None:
        filas = [{"id": 1}]
        assert exportar_pedidos(filas, ExportadorJSON()) == '[{"id": 1}]'

    def test_subclase_propia(self) -> None:
        class ExportadorPipe(Exportador):
            def exportar(self, filas: list[dict[str, object]]) -> str:
                return "|".join(str(fila["id"]) for fila in filas)

        assert exportar_pedidos([{"id": 1}, {"id": 2}], ExportadorPipe()) == "1|2"


class TestPagina:
    def test_total_paginas(self) -> None:
        pagina = Pagina[int]([1, 2], total=5, pagina=1, tamano=2)
        assert pagina.total_paginas == 3

    def test_hay_siguiente(self) -> None:
        assert Pagina[int]([1, 2], total=5, pagina=1, tamano=2).hay_siguiente is True
        assert Pagina[int]([5], total=5, pagina=3, tamano=2).hay_siguiente is False

    def test_hay_anterior(self) -> None:
        assert Pagina[int]([1], total=1, pagina=1, tamano=2).hay_anterior is False
        assert Pagina[int]([1], total=5, pagina=2, tamano=2).hay_anterior is True

    def test_total_cero(self) -> None:
        pagina = Pagina[int]([], total=0, pagina=1, tamano=10)
        assert pagina.total_paginas == 0
        assert pagina.hay_siguiente is False

    def test_generico_con_str(self) -> None:
        pagina = Pagina[str](["a"], total=1, pagina=1, tamano=1)
        assert pagina.items == ["a"]

    @pytest.mark.parametrize(
        ("campo", "mensaje"),
        [
            ({"tamano": 0}, "tamaño debe ser mayor que cero"),
            ({"pagina": 0}, "página debe ser mayor o igual"),
            ({"total": -1}, "total no puede ser negativo"),
        ],
    )
    def test_validaciones(self, campo: dict[str, int], mensaje: str) -> None:
        datos = {"items": [], "total": 0, "pagina": 1, "tamano": 10} | campo
        with pytest.raises(ValueError, match=mensaje):
            Pagina[int](**datos)


class TestSegregacion:
    def test_solo_lectura_satisface_al_servicio(self) -> None:
        class SoloLectura:
            def __init__(self) -> None:
                self.productos = [Producto(1, "Teclado", 10.0)]

            def obtener(self, id_: int) -> Producto | None:
                return next((p for p in self.productos if p.id == id_), None)

            def listar(self) -> list[Producto]:
                return list(self.productos)

        servicio = ServicioConsulta(SoloLectura())  # type: ignore[arg-type]
        assert servicio.buscar(1).nombre == "Teclado"
        assert len(servicio.catalogo()) == 1

    def test_buscar_inexistente(self) -> None:
        servicio = ServicioConsulta(RepoMemoria())
        with pytest.raises(LookupError, match="No existe el producto 3"):
            servicio.buscar(3)
