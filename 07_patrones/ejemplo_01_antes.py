"""ANTES: una clase Dios que hace absolutamente todo.

Ejecuta:
    uv run python 07_patrones/ejemplo_01_antes.py

Señales para reconocerla:
- valida, calcula, persiste, notifica y formatea en la misma clase
- conoce detalles de la base de datos y del canal de notificación
- cualquier cambio la toca; cualquier test la necesita entera
"""

from __future__ import annotations


class GestorPedidos:
    def __init__(self) -> None:
        # "Base de datos" y configuración mezcladas con lógica de negocio.
        self.pedidos: dict[int, dict[str, object]] = {}
        self.productos: dict[int, dict[str, object]] = {
            1: {"nombre": "Teclado", "precio": 49.9, "stock": 10},
            2: {"nombre": "Mouse", "precio": 19.9, "stock": 3},
        }
        self.siguiente_id = 1
        self.emails_enviados: list[str] = []

    def crear(self, cliente: str) -> int:
        if "@" not in cliente:
            raise ValueError("cliente inválido")
        pedido_id = self.siguiente_id
        self.siguiente_id += 1
        self.pedidos[pedido_id] = {"cliente": cliente, "lineas": [], "estado": "borrador"}
        return pedido_id

    def agregar(self, pedido_id: int, producto_id: int, cantidad: int) -> None:
        pedido = self.pedidos[pedido_id]
        if pedido["estado"] != "borrador":
            raise ValueError("pedido no editable")
        producto = self.productos[producto_id]
        lineas = pedido["lineas"]
        assert isinstance(lineas, list)
        lineas.append(
            {"producto_id": producto_id, "cantidad": cantidad, "precio": producto["precio"]}
        )

    def confirmar(self, pedido_id: int) -> str:
        pedido = self.pedidos[pedido_id]
        lineas = pedido["lineas"]
        assert isinstance(lineas, list)
        if not lineas:
            raise ValueError("pedido vacío")
        total = 0.0
        for linea in lineas:
            producto = self.productos[linea["producto_id"]]
            if producto["stock"] < linea["cantidad"]:  # type: ignore[operator]
                raise ValueError("sin stock")
            total += linea["precio"] * linea["cantidad"]
        if total > 100:
            total *= 0.9
        for linea in lineas:
            producto = self.productos[linea["producto_id"]]
            producto["stock"] -= linea["cantidad"]  # type: ignore[operator]
        pedido["estado"] = "confirmado"
        # Notificación, formato y HTTP conceptual, todo aquí dentro.
        self.emails_enviados.append(f"Para {pedido['cliente']}: pedido {pedido_id} = {total:.2f} €")
        return f'{{"id": {pedido_id}, "estado": "confirmado", "total": {total:.2f}}}'


def main() -> None:
    gestor = GestorPedidos()
    pedido_id = gestor.crear("ana@correo.com")
    gestor.agregar(pedido_id, 1, 1)
    gestor.agregar(pedido_id, 2, 2)
    print(gestor.confirmar(pedido_id))
    print(f"emails: {gestor.emails_enviados}")
    print(f"stock: {gestor.productos}")

    print("\nProblemas:")
    print("- para testear 'sin stock' hay que construir todo el gestor")
    print("- cambiar el canal de notificación obliga a editar esta clase")
    print("- el cálculo del descuento no se puede reutilizar")
    print("- la respuesta HTTP está incrustada en el dominio")
    print("- mañana el pedido tendrá más estados y esta clase crecerá sin límite")


if __name__ == "__main__":
    main()
