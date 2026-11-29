"""Soluciones de referencia · 07 Patrones y arquitectura.

Todo en un archivo para que puedas leer el flujo completo de arriba a abajo.
En el proyecto final esto vive en carpetas separadas.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Protocol


# =========================================================================
# DOMINIO
# =========================================================================
class EstadoPedido(StrEnum):
    BORRADOR = "borrador"
    CONFIRMADO = "confirmado"
    CANCELADO = "cancelado"


class ErrorDeTienda(Exception):
    pass


class ProductoNoEncontrado(ErrorDeTienda):
    def __init__(self, producto_id: int) -> None:
        super().__init__(f"Producto no encontrado: {producto_id}")
        self.producto_id = producto_id


class PedidoNoEncontrado(ErrorDeTienda):
    def __init__(self, pedido_id: int) -> None:
        super().__init__(f"Pedido no encontrado: {pedido_id}")
        self.pedido_id = pedido_id


class StockInsuficiente(ErrorDeTienda):
    def __init__(self, producto_id: int, disponible: int, solicitado: int) -> None:
        super().__init__(
            f"Stock insuficiente para producto {producto_id}: "
            f"disponible {disponible}, solicitado {solicitado}"
        )
        self.producto_id = producto_id
        self.disponible = disponible
        self.solicitado = solicitado


class PedidoVacio(ErrorDeTienda):
    def __init__(self) -> None:
        super().__init__("El pedido no tiene líneas")


class TransicionInvalida(ErrorDeTienda):
    def __init__(self, actual: EstadoPedido, accion: str) -> None:
        super().__init__(f"No se puede {accion} un pedido en estado '{actual.value}'")
        self.actual = actual
        self.accion = accion


@dataclass
class Producto:
    id: int
    nombre: str
    precio: float
    stock: int


@dataclass(frozen=True)
class LineaPedido:
    producto_id: int
    cantidad: int
    precio_unitario: float

    def __post_init__(self) -> None:
        if self.cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")

    @property
    def subtotal(self) -> float:
        return self.precio_unitario * self.cantidad


@dataclass
class Pedido:
    id: int
    cliente: str
    lineas: list[LineaPedido] = field(default_factory=list)
    estado: EstadoPedido = EstadoPedido.BORRADOR

    @property
    def total(self) -> float:
        return round(sum(linea.subtotal for linea in self.lineas), 2)

    def agregar(self, linea: LineaPedido) -> None:
        if self.estado is not EstadoPedido.BORRADOR:
            raise TransicionInvalida(self.estado, "modificar")
        self.lineas.append(linea)

    def confirmar(self) -> None:
        if self.estado is not EstadoPedido.BORRADOR:
            raise TransicionInvalida(self.estado, "confirmar")
        if not self.lineas:
            raise PedidoVacio
        self.estado = EstadoPedido.CONFIRMADO

    def cancelar(self) -> None:
        if self.estado not in (EstadoPedido.BORRADOR, EstadoPedido.CONFIRMADO):
            raise TransicionInvalida(self.estado, "cancelar")
        self.estado = EstadoPedido.CANCELADO


# =========================================================================
# PUERTOS
# =========================================================================
class RepositorioProductos(Protocol):
    def guardar(self, producto: Producto) -> None: ...
    def obtener(self, producto_id: int) -> Producto | None: ...
    def listar(self) -> list[Producto]: ...


class RepositorioPedidos(Protocol):
    def guardar(self, pedido: Pedido) -> None: ...
    def obtener(self, pedido_id: int) -> Pedido | None: ...
    def listar(self) -> list[Pedido]: ...


# =========================================================================
# INFRAESTRUCTURA EN MEMORIA
# =========================================================================
class RepoMemoriaProductos:
    def __init__(self, productos: list[Producto] | None = None) -> None:
        self._datos: dict[int, Producto] = {p.id: p for p in productos or []}

    def guardar(self, producto: Producto) -> None:
        self._datos[producto.id] = producto

    def obtener(self, producto_id: int) -> Producto | None:
        return self._datos.get(producto_id)

    def listar(self) -> list[Producto]:
        return list(self._datos.values())


class RepoMemoriaPedidos:
    def __init__(self) -> None:
        self._datos: dict[int, Pedido] = {}

    def guardar(self, pedido: Pedido) -> None:
        self._datos[pedido.id] = pedido

    def obtener(self, pedido_id: int) -> Pedido | None:
        return self._datos.get(pedido_id)

    def listar(self) -> list[Pedido]:
        return list(self._datos.values())


# =========================================================================
# SERVICIO
# =========================================================================
class ServicioPedidos:
    def __init__(self, pedidos: RepositorioPedidos, productos: RepositorioProductos) -> None:
        self._pedidos = pedidos
        self._productos = productos
        self._siguiente_id = 1

    def crear(self, cliente: str) -> Pedido:
        pedido = Pedido(id=self._siguiente_id, cliente=cliente)
        self._siguiente_id += 1
        self._pedidos.guardar(pedido)
        return pedido

    def obtener(self, pedido_id: int) -> Pedido:
        pedido = self._pedidos.obtener(pedido_id)
        if pedido is None:
            raise PedidoNoEncontrado(pedido_id)
        return pedido

    def agregar(self, pedido_id: int, producto_id: int, cantidad: int) -> Pedido:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        pedido = self.obtener(pedido_id)
        producto = self._productos.obtener(producto_id)
        if producto is None:
            raise ProductoNoEncontrado(producto_id)
        pedido.agregar(LineaPedido(producto_id, cantidad, producto.precio))
        self._pedidos.guardar(pedido)
        return pedido

    def confirmar(self, pedido_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        if not pedido.lineas:
            raise PedidoVacio

        necesarios: dict[int, int] = {}
        for linea in pedido.lineas:
            necesarios[linea.producto_id] = necesarios.get(linea.producto_id, 0) + linea.cantidad

        # Validar todo antes de mutar: o se confirma entero, o no se toca nada.
        productos: dict[int, Producto] = {}
        for producto_id, cantidad in necesarios.items():
            producto = self._productos.obtener(producto_id)
            if producto is None:
                raise ProductoNoEncontrado(producto_id)
            if producto.stock < cantidad:
                raise StockInsuficiente(producto_id, producto.stock, cantidad)
            productos[producto_id] = producto

        for producto_id, cantidad in necesarios.items():
            productos[producto_id].stock -= cantidad
            self._productos.guardar(productos[producto_id])

        pedido.confirmar()
        self._pedidos.guardar(pedido)
        return pedido

    def cancelar(self, pedido_id: int) -> Pedido:
        pedido = self.obtener(pedido_id)
        estado_previo = pedido.estado
        pedido.cancelar()
        if estado_previo is EstadoPedido.CONFIRMADO:
            for linea in pedido.lineas:
                producto = self._productos.obtener(linea.producto_id)
                if producto is not None:
                    producto.stock += linea.cantidad
                    self._productos.guardar(producto)
        self._pedidos.guardar(pedido)
        return pedido


# =========================================================================
# DESCUENTOS (STRATEGY)
# =========================================================================
class Descuento(Protocol):
    def aplicar(self, total: float) -> float: ...


class SinDescuento:
    def aplicar(self, total: float) -> float:
        return total


class DescuentoPorcentaje:
    def __init__(self, porcentaje: float) -> None:
        if not 0 <= porcentaje <= 100:
            raise ValueError("El porcentaje debe estar entre 0 y 100")
        self.porcentaje = porcentaje

    def aplicar(self, total: float) -> float:
        return total * (1 - self.porcentaje / 100)


class DescuentoPorVolumen:
    def __init__(self, umbral: float = 100, porcentaje: float = 10) -> None:
        if umbral < 0:
            raise ValueError("El umbral no puede ser negativo")
        if not 0 <= porcentaje <= 100:
            raise ValueError("El porcentaje debe estar entre 0 y 100")
        self.umbral = umbral
        self.porcentaje = porcentaje

    def aplicar(self, total: float) -> float:
        if total < self.umbral:
            return total
        return total * (1 - self.porcentaje / 100)


def total_con_descuento(pedido: Pedido, descuento: Descuento) -> float:
    return round(max(0.0, descuento.aplicar(pedido.total)), 2)


# =========================================================================
# SQLITE
# =========================================================================
class RepoSqliteProductos:
    def __init__(self, ruta: str = ":memory:") -> None:
        self._conexion = sqlite3.connect(ruta)
        self._conexion.row_factory = sqlite3.Row
        self._conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                precio REAL NOT NULL,
                stock INTEGER NOT NULL
            )
            """
        )
        self._conexion.commit()

    def guardar(self, producto: Producto) -> None:
        self._conexion.execute(
            """
            INSERT INTO productos (id, nombre, precio, stock) VALUES (?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                nombre = excluded.nombre,
                precio = excluded.precio,
                stock = excluded.stock
            """,
            (producto.id, producto.nombre, producto.precio, producto.stock),
        )
        self._conexion.commit()

    def obtener(self, producto_id: int) -> Producto | None:
        fila = self._conexion.execute(
            "SELECT id, nombre, precio, stock FROM productos WHERE id = ?",
            (producto_id,),
        ).fetchone()
        if fila is None:
            return None
        return Producto(
            id=fila["id"], nombre=fila["nombre"], precio=fila["precio"], stock=fila["stock"]
        )

    def listar(self) -> list[Producto]:
        filas = self._conexion.execute(
            "SELECT id, nombre, precio, stock FROM productos ORDER BY id"
        ).fetchall()
        return [
            Producto(id=f["id"], nombre=f["nombre"], precio=f["precio"], stock=f["stock"])
            for f in filas
        ]

    def cerrar(self) -> None:
        self._conexion.close()


# =========================================================================
# FACTORY
# =========================================================================
def crear_repositorio(entorno: str, ruta: str = ":memory:") -> RepositorioProductos:
    if entorno == "memoria":
        return RepoMemoriaProductos()
    if entorno == "sqlite":
        return RepoSqliteProductos(ruta)
    raise ValueError(f"Entorno desconocido: {entorno}")
