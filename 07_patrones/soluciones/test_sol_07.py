"""Tests de referencia · 07 Patrones y arquitectura."""

from __future__ import annotations

import pytest
from sol_07 import (
    DescuentoPorcentaje,
    DescuentoPorVolumen,
    EstadoPedido,
    LineaPedido,
    Pedido,
    PedidoNoEncontrado,
    PedidoVacio,
    Producto,
    ProductoNoEncontrado,
    RepoMemoriaPedidos,
    RepoMemoriaProductos,
    RepoSqliteProductos,
    ServicioPedidos,
    SinDescuento,
    StockInsuficiente,
    TransicionInvalida,
    crear_repositorio,
    total_con_descuento,
)


def crear_servicio() -> tuple[ServicioPedidos, RepoMemoriaProductos]:
    productos = RepoMemoriaProductos(
        [
            Producto(1, "Teclado", 50.0, stock=5),
            Producto(2, "Mouse", 20.0, stock=2),
        ]
    )
    return ServicioPedidos(RepoMemoriaPedidos(), productos), productos


class TestDominioYServicio:
    def test_ids_incrementales(self) -> None:
        servicio, _ = crear_servicio()
        assert servicio.crear("ana").id == 1
        assert servicio.crear("luis").id == 2

    def test_agregar_calcula_total(self) -> None:
        servicio, _ = crear_servicio()
        pedido = servicio.crear("ana")
        servicio.agregar(pedido.id, 1, 2)
        servicio.agregar(pedido.id, 2, 1)
        assert pedido.total == pytest.approx(120.0)
        assert len(pedido.lineas) == 2

    def test_confirmar_descuenta_stock(self) -> None:
        servicio, productos = crear_servicio()
        pedido = servicio.crear("ana")
        servicio.agregar(pedido.id, 1, 2)
        confirmado = servicio.confirmar(pedido.id)
        assert confirmado.estado is EstadoPedido.CONFIRMADO
        assert productos.obtener(1).stock == 3  # type: ignore[union-attr]

    def test_confirmar_vacio(self) -> None:
        servicio, _ = crear_servicio()
        pedido = servicio.crear("ana")
        with pytest.raises(PedidoVacio):
            servicio.confirmar(pedido.id)

    def test_sin_stock_no_descuenta_nada(self) -> None:
        servicio, productos = crear_servicio()
        pedido = servicio.crear("ana")
        servicio.agregar(pedido.id, 1, 1)  # hay stock
        servicio.agregar(pedido.id, 2, 3)  # no hay stock (2 disponibles)
        with pytest.raises(StockInsuficiente) as info:
            servicio.confirmar(pedido.id)
        assert (info.value.producto_id, info.value.disponible) == (2, 2)
        assert productos.obtener(1).stock == 5  # type: ignore[union-attr]
        assert productos.obtener(2).stock == 2  # type: ignore[union-attr]
        assert pedido.estado is EstadoPedido.BORRADOR

    def test_pedido_inexistente(self) -> None:
        servicio, _ = crear_servicio()
        with pytest.raises(PedidoNoEncontrado, match="Pedido no encontrado: 99"):
            servicio.obtener(99)

    def test_producto_inexistente(self) -> None:
        servicio, _ = crear_servicio()
        pedido = servicio.crear("ana")
        with pytest.raises(ProductoNoEncontrado):
            servicio.agregar(pedido.id, 99, 1)

    def test_cantidad_invalida(self) -> None:
        servicio, _ = crear_servicio()
        pedido = servicio.crear("ana")
        with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
            servicio.agregar(pedido.id, 1, 0)

    def test_modificar_confirmado(self) -> None:
        servicio, _ = crear_servicio()
        pedido = servicio.crear("ana")
        servicio.agregar(pedido.id, 1, 1)
        servicio.confirmar(pedido.id)
        with pytest.raises(TransicionInvalida, match="estado 'confirmado'"):
            servicio.agregar(pedido.id, 1, 1)


class TestDescuentos:
    def test_pedido_de_cien(self) -> None:
        pedido = Pedido(1, "ana", [LineaPedido(1, 2, 50.0)])
        assert pedido.total == pytest.approx(100.0)

    def test_sin_descuento(self) -> None:
        pedido = Pedido(1, "ana", [LineaPedido(1, 2, 50.0)])
        assert total_con_descuento(pedido, SinDescuento()) == pytest.approx(100.0)

    def test_porcentaje(self) -> None:
        pedido = Pedido(1, "ana", [LineaPedido(1, 2, 50.0)])
        assert total_con_descuento(pedido, DescuentoPorcentaje(10)) == pytest.approx(90.0)

    def test_volumen_se_aplica(self) -> None:
        pedido = Pedido(1, "ana", [LineaPedido(1, 2, 50.0)])
        assert total_con_descuento(pedido, DescuentoPorVolumen()) == pytest.approx(90.0)

    def test_volumen_no_se_aplica(self) -> None:
        pedido = Pedido(1, "ana", [LineaPedido(1, 1, 50.0)])
        assert total_con_descuento(pedido, DescuentoPorVolumen()) == pytest.approx(50.0)

    def test_no_negativo(self) -> None:
        pedido = Pedido(1, "ana", [LineaPedido(1, 1, 10.0)])
        assert total_con_descuento(pedido, DescuentoPorcentaje(100)) == 0.0

    @pytest.mark.parametrize("porcentaje", [-1, 101])
    def test_porcentaje_invalido(self, porcentaje: float) -> None:
        with pytest.raises(ValueError, match="entre 0 y 100"):
            DescuentoPorcentaje(porcentaje)

    def test_umbral_invalido(self) -> None:
        with pytest.raises(ValueError, match="umbral no puede ser negativo"):
            DescuentoPorVolumen(umbral=-1)


class TestRepoSqlite:
    def test_roundtrip(self) -> None:
        repo = RepoSqliteProductos()
        repo.guardar(Producto(1, "Teclado", 49.9, 5))
        recuperado = repo.obtener(1)
        assert recuperado == Producto(1, "Teclado", 49.9, 5)
        repo.cerrar()

    def test_inexistente(self) -> None:
        repo = RepoSqliteProductos()
        assert repo.obtener(99) is None
        repo.cerrar()

    def test_listar_ordenado(self) -> None:
        repo = RepoSqliteProductos()
        repo.guardar(Producto(2, "Mouse", 19.9, 3))
        repo.guardar(Producto(1, "Teclado", 49.9, 5))
        assert [p.id for p in repo.listar()] == [1, 2]
        repo.cerrar()

    def test_upsert(self) -> None:
        repo = RepoSqliteProductos()
        repo.guardar(Producto(1, "Teclado", 49.9, 5))
        repo.guardar(Producto(1, "Teclado gamer", 59.9, 2))
        assert repo.obtener(1) == Producto(1, "Teclado gamer", 59.9, 2)
        assert len(repo.listar()) == 1
        repo.cerrar()

    def test_servicio_con_sqlite(self) -> None:
        repo = RepoSqliteProductos()
        repo.guardar(Producto(1, "Teclado", 50.0, 2))
        servicio = ServicioPedidos(RepoMemoriaPedidos(), repo)
        pedido = servicio.crear("ana")
        servicio.agregar(pedido.id, 1, 2)
        servicio.confirmar(pedido.id)
        assert repo.obtener(1).stock == 0  # type: ignore[union-attr]
        repo.cerrar()


class TestFactory:
    def test_memoria(self) -> None:
        assert isinstance(crear_repositorio("memoria"), RepoMemoriaProductos)

    def test_sqlite(self) -> None:
        repo = crear_repositorio("sqlite")
        assert isinstance(repo, RepoSqliteProductos)
        repo.guardar(Producto(1, "X", 1.0, 1))  # type: ignore[attr-defined]
        repo.cerrar()  # type: ignore[attr-defined]

    def test_entorno_desconocido(self) -> None:
        with pytest.raises(ValueError, match="Entorno desconocido: producción"):
            crear_repositorio("producción")


class TestCancelar:
    def test_cancelar_borrador_no_toca_stock(self) -> None:
        servicio, productos = crear_servicio()
        pedido = servicio.crear("ana")
        servicio.agregar(pedido.id, 1, 2)
        cancelado = servicio.cancelar(pedido.id)
        assert cancelado.estado is EstadoPedido.CANCELADO
        assert productos.obtener(1).stock == 5  # type: ignore[union-attr]

    def test_cancelar_confirmado_devuelve_stock(self) -> None:
        servicio, productos = crear_servicio()
        pedido = servicio.crear("ana")
        servicio.agregar(pedido.id, 1, 2)
        servicio.agregar(pedido.id, 2, 1)
        servicio.confirmar(pedido.id)
        assert productos.obtener(1).stock == 3  # type: ignore[union-attr]
        assert productos.obtener(2).stock == 1  # type: ignore[union-attr]
        servicio.cancelar(pedido.id)
        assert productos.obtener(1).stock == 5  # type: ignore[union-attr]
        assert productos.obtener(2).stock == 2  # type: ignore[union-attr]

    def test_cancelar_dos_veces(self) -> None:
        servicio, _ = crear_servicio()
        pedido = servicio.crear("ana")
        servicio.cancelar(pedido.id)
        with pytest.raises(TransicionInvalida, match="cancelar"):
            servicio.cancelar(pedido.id)
