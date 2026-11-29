"""Infraestructura: implementaciones concretas de los puertos."""

from __future__ import annotations

from dominio import Pedido, Producto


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


class NotificadorConsola:
    def __init__(self) -> None:
        self.enviados: list[tuple[str, str]] = []

    def enviar(self, destino: str, mensaje: str) -> None:
        self.enviados.append((destino, mensaje))
        print(f"  [aviso] {destino}: {mensaje}")
