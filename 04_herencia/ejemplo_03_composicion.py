"""Composición vs herencia: el caso de las notificaciones.

Ejecuta:
    uv run python 04_herencia/ejemplo_03_composicion.py
"""

from __future__ import annotations


# ---------------------------------------------------------------------------
# MAL: una clase por canal + isinstance en el servicio
# ---------------------------------------------------------------------------
class Notificador:
    def enviar(self, destino: str, mensaje: str) -> str:
        raise NotImplementedError


class NotificadorEmail(Notificador):
    def enviar(self, destino: str, mensaje: str) -> str:
        return f"EMAIL a {destino}: {mensaje}"


class NotificadorSMS(Notificador):
    def enviar(self, destino: str, mensaje: str) -> str:
        return f"SMS a {destino}: {mensaje}"


class ServicioPedidosMal:
    def confirmar(self, pedido_id: int, notificador: Notificador) -> str:
        # Cada canal nuevo obliga a editar ESTE método.
        if isinstance(notificador, NotificadorEmail):
            return notificador.enviar("cliente@correo.com", f"Pedido {pedido_id} confirmado")
        elif isinstance(notificador, NotificadorSMS):
            return notificador.enviar("+34600000000", f"Pedido {pedido_id} confirmado")
        raise TypeError("Canal no soportado")


# ---------------------------------------------------------------------------
# BIEN: composición. El servicio solo conoce el método que necesita.
# ---------------------------------------------------------------------------
class NotificadorConsola:
    def __init__(self) -> None:
        self.enviados: list[tuple[str, str]] = []

    def enviar(self, destino: str, mensaje: str) -> str:
        self.enviados.append((destino, mensaje))
        return f"CONSOLA -> {destino}: {mensaje}"


class ServicioPedidos:
    def __init__(self, notificador: NotificadorConsola) -> None:
        # Dependencia inyectada: se puede cambiar sin tocar esta clase.
        self._notificador = notificador

    def confirmar(self, pedido_id: int, destino: str) -> str:
        return self._notificador.enviar(destino, f"Pedido {pedido_id} confirmado")


def main() -> None:
    print("--- MAL: el servicio decide según el tipo ---")
    servicio_mal = ServicioPedidosMal()
    print(servicio_mal.confirmar(1, NotificadorEmail()))
    print(servicio_mal.confirmar(2, NotificadorSMS()))
    try:
        servicio_mal.confirmar(3, NotificadorConsola())  # nuevo canal: hay que editar el if
    except TypeError as error:
        print(f"TypeError: {error}")

    print("\n--- BIEN: el servicio no sabe qué canal es ---")
    consola = NotificadorConsola()
    servicio = ServicioPedidos(consola)
    print(servicio.confirmar(1, "ana@correo.com"))
    print(servicio.confirmar(2, "luis@correo.com"))
    print(f"mensajes registrados: {consola.enviados}")

    print("\n--- y en un test inyectas un fake sin tocar nada ---")

    class FakeNotificador:
        def __init__(self) -> None:
            self.mensajes: list[str] = []

        def enviar(self, destino: str, mensaje: str) -> str:
            self.mensajes.append(mensaje)
            return "ok"

    fake = FakeNotificador()
    ServicioPedidos(fake).confirmar(3, "test@x.com")  # type: ignore[arg-type]
    print(f"el fake recibió: {fake.mensajes}")


if __name__ == "__main__":
    main()
