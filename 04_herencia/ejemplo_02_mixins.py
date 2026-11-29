"""Mixins: capacidades ortogonales y herencia cooperativa.

Ejecuta:
    uv run python 04_herencia/ejemplo_02_mixins.py
"""

from __future__ import annotations

from datetime import UTC, datetime


class ConTimestamp:
    """Mixin: añade la fecha de creación. No sabe qué clase lo usa."""

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)  # coopera con el resto de la cadena
        self.creado_en = datetime.now(UTC)


class ConEtiquetas:
    """Mixin: añade etiquetas y las protege."""

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self._etiquetas: list[str] = []

    @property
    def etiquetas(self) -> tuple[str, ...]:
        return tuple(self._etiquetas)

    def agregar_etiqueta(self, etiqueta: str) -> None:
        if not etiqueta.strip():
            raise ValueError("La etiqueta no puede estar vacía")
        self._etiquetas.append(etiqueta.strip().lower())


class Producto(ConTimestamp, ConEtiquetas):
    def __init__(self, nombre: str) -> None:
        super().__init__()
        self.nombre = nombre

    def __repr__(self) -> str:
        return f"Producto(nombre={self.nombre!r}, etiquetas={self.etiquetas!r})"


class Pedido(ConTimestamp):
    def __init__(self, cliente: str) -> None:
        super().__init__()
        self.cliente = cliente


def main() -> None:
    print("--- un objeto, dos mixins ---")
    producto = Producto("Teclado")
    producto.agregar_etiqueta("  Gamer ")
    producto.agregar_etiqueta("OFERTA")
    print(producto)
    print(f"creado_en: {producto.creado_en.isoformat()}")

    print("\n--- MRO: dónde se resuelve cada cosa ---")
    for clase in Producto.__mro__:
        print(f"  {clase.__name__}")

    print("\n--- el mixin no depende de la clase que lo usa ---")
    pedido = Pedido("Ana")
    print(f"Pedido tiene timestamp: {pedido.creado_en.isoformat()}")
    print(f"Pedido tiene etiquetas: {hasattr(pedido, 'etiquetas')}")

    print("\n--- las etiquetas están protegidas ---")
    try:
        producto.etiquetas.append("hack")  # type: ignore[attr-defined]
    except AttributeError as error:
        print(f"AttributeError: {error}")

    print("\n--- quitar un mixin no obliga a tocar la clase ---")
    print("Producto(ConTimestamp) seguiría funcionando, solo sin etiquetas.")


if __name__ == "__main__":
    main()
