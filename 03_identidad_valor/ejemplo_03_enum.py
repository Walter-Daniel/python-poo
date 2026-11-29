"""Estados con Enum y transiciones válidas.

Ejecuta:
    uv run python 03_identidad_valor/ejemplo_03_enum.py
"""

from __future__ import annotations

from enum import StrEnum


class EstadoPedido(StrEnum):
    BORRADOR = "borrador"
    CONFIRMADO = "confirmado"
    ENVIADO = "enviado"
    ENTREGADO = "entregado"
    CANCELADO = "cancelado"


# Las reglas de transición son datos, no una cadena de if repartida por el código.
TRANSICIONES: dict[EstadoPedido, set[EstadoPedido]] = {
    EstadoPedido.BORRADOR: {EstadoPedido.CONFIRMADO, EstadoPedido.CANCELADO},
    EstadoPedido.CONFIRMADO: {EstadoPedido.ENVIADO, EstadoPedido.CANCELADO},
    EstadoPedido.ENVIADO: {EstadoPedido.ENTREGADO},
    EstadoPedido.ENTREGADO: set(),
    EstadoPedido.CANCELADO: set(),
}


def puede_transicionar(actual: EstadoPedido, nuevo: EstadoPedido) -> bool:
    return nuevo in TRANSICIONES[actual]


def main() -> None:
    print("--- los estados son valores cerrados ---")
    print(f"listado: {[estado.value for estado in EstadoPedido]}")
    print(f"EstadoPedido('enviado') -> {EstadoPedido('enviado')!r}")
    print(f"es str: {isinstance(EstadoPedido.ENVIADO, str)}")
    print(f"comparación directa: {EstadoPedido.ENVIADO == 'enviado'}")

    print("\n--- transiciones válidas e inválidas ---")
    for actual, nuevo in [
        (EstadoPedido.BORRADOR, EstadoPedido.CONFIRMADO),
        (EstadoPedido.CONFIRMADO, EstadoPedido.ENVIADO),
        (EstadoPedido.ENVIADO, EstadoPedido.ENTREGADO),
        (EstadoPedido.ENTREGADO, EstadoPedido.CANCELADO),
        (EstadoPedido.BORRADOR, EstadoPedido.ENVIADO),
    ]:
        veredicto = "OK" if puede_transicionar(actual, nuevo) else "RECHAZADA"
        print(f"  {actual.value:>10} -> {nuevo.value:<10} {veredicto}")

    print("\n--- un valor inválido falla al construirse, no tres capas después ---")
    try:
        EstadoPedido("pagado")
    except ValueError as error:
        print(f"ValueError: {error}")


if __name__ == "__main__":
    main()
