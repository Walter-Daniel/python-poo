"""ABC vs Protocol: dos formas de expresar el mismo contrato.

Ejecuta:
    uv run python 05_polimorfismo/ejemplo_01_contratos.py
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


# ---------------------------------------------------------------------------
# ABC: contrato explícito + código compartido
# ---------------------------------------------------------------------------
class Notificador(ABC):
    @abstractmethod
    def enviar(self, destino: str, mensaje: str) -> str:
        """Envía el mensaje y devuelve un recibo."""

    def enviar_a_varios(self, destinos: list[str], mensaje: str) -> list[str]:
        # Template method: el algoritmo vive aquí, el paso variable en las subclases.
        return [self.enviar(destino, mensaje) for destino in destinos]


class NotificadorEmail(Notificador):
    def enviar(self, destino: str, mensaje: str) -> str:
        return f"EMAIL -> {destino}: {mensaje}"


class NotificadorSMS(Notificador):
    def enviar(self, destino: str, mensaje: str) -> str:
        return f"SMS -> {destino}: {mensaje}"


class NotificadorIncompleto(Notificador):
    """No implementa enviar: tampoco se puede instanciar."""


# ---------------------------------------------------------------------------
# Protocol: contrato estructural, sin herencia
# ---------------------------------------------------------------------------
@runtime_checkable
class NotificadorProto(Protocol):
    def enviar(self, destino: str, mensaje: str) -> str: ...


class NotificadorArchivo:
    """No hereda de nadie: solo cumple la forma."""

    def __init__(self, ruta: str = "avisos.log") -> None:
        self.ruta = ruta
        self.lineas: list[str] = []

    def enviar(self, destino: str, mensaje: str) -> str:
        linea = f"{destino}: {mensaje}"
        self.lineas.append(linea)
        return f"ARCHIVO({self.ruta}) -> {linea}"


def avisar(notificador: NotificadorProto, destino: str, mensaje: str) -> str:
    """Acepta cualquier objeto con enviar(); no exige una jerarquía."""
    return notificador.enviar(destino, mensaje)


def main() -> None:
    print("--- ABC: contrato explícito ---")
    email = NotificadorEmail()
    print(email.enviar("ana@x.com", "Pedido confirmado"))
    print(email.enviar_a_varios(["ana@x.com", "luis@x.com"], "En camino"))

    print("\n--- no se puede instanciar una ABC incompleta ---")
    for clase in (Notificador, NotificadorIncompleto):
        try:
            clase()  # type: ignore[abstract]
        except TypeError as error:
            print(f"{clase.__name__}: {error}")

    print("\n--- Protocol: cualquier objeto con enviar() sirve ---")
    archivo = NotificadorArchivo()
    print(avisar(archivo, "sistema", "backup terminado"))
    print(avisar(NotificadorSMS(), "+34600", "código 1234"))
    print(f"isinstance(archivo, NotificadorProto) -> {isinstance(archivo, NotificadorProto)}")
    print(f"isinstance(NotificadorEmail(), Notificador) -> {isinstance(email, Notificador)}")

    print("\n--- runtime_checkable solo mira nombres de métodos ---")

    class TieneEnviarPeroMal:
        def enviar(self) -> str:  # firma incorrecta, mismo nombre
            return "?"

    print(
        f"isinstance(TieneEnviarPeroMal(), NotificadorProto) -> "
        f"{isinstance(TieneEnviarPeroMal(), NotificadorProto)}"
    )
    print("La firma la verifica mypy, no isinstance.")


if __name__ == "__main__":
    main()
