"""Composition root: el único lugar donde se juntan concreto + concreto.

Ejecuta:
    uv run python 07_patrones/ejemplo_02_capas/main.py
"""

from __future__ import annotations

from decimal import Decimal

from borde import ejecutar
from dominio import EstadoPedido, Producto
from infra import NotificadorConsola, RepoMemoriaPedidos, RepoMemoriaProductos
from servicio import ServicioPedidos


def main() -> None:
    # --- composición ---
    productos = RepoMemoriaProductos(
        [
            Producto(1, "Teclado", Decimal("49.90"), stock=5),
            Producto(2, "Mouse", Decimal("19.90"), stock=3),
            Producto(3, "Monitor", Decimal("199.00"), stock=1),
        ]
    )
    pedidos = RepoMemoriaPedidos()
    notificador = NotificadorConsola()
    servicio = ServicioPedidos(pedidos, productos, notificador)

    print("--- caso de uso feliz ---")
    pedido = servicio.crear("ana@correo.com")
    servicio.agregar(pedido.id, 1, 2)
    servicio.agregar(pedido.id, 2, 1)
    confirmado = servicio.confirmar(pedido.id)
    print(f"pedido {confirmado.id}: {confirmado.estado.value}, total {confirmado.total} €")
    print(f"stock teclado: {productos.obtener(1).stock}")  # type: ignore[union-attr]

    print("\n--- error de stock (409) ---")
    otro = servicio.crear("luis@correo.com")
    servicio.agregar(otro.id, 3, 2)
    respuesta = ejecutar(lambda: servicio.confirmar(otro.id))
    print(respuesta)

    print("\n--- cancelar un pedido confirmado devuelve el stock ---")
    respuesta = ejecutar(lambda: servicio.cancelar(pedido.id))
    print(f"estado devuelto: {respuesta['body'].estado.value}")  # type: ignore[union-attr]
    print(f"stock teclado restaurado: {productos.obtener(1).stock}")  # type: ignore[union-attr]

    print("\n--- pedido inexistente (404) ---")
    print(ejecutar(lambda: servicio.obtener(999)))

    print("\n--- modificar un pedido cancelado (409) ---")
    print(ejecutar(lambda: servicio.agregar(pedido.id, 1, 1)))

    print("\n--- pedido vacío (400) ---")
    vacio = servicio.crear("eva@correo.com")
    print(ejecutar(lambda: servicio.confirmar(vacio.id)))

    print(f"\nestado final de los pedidos: {[p.estado for p in pedidos.listar()]}")
    print(f"estados posibles: {[e.value for e in EstadoPedido]}")


if __name__ == "__main__":
    main()
