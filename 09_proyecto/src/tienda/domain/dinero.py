"""Value object para importes monetarios."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from types import NotImplementedType

from tienda.domain.excepciones import MonedaIncompatible

CENTIMOS = Decimal("0.01")
MONEDA_POR_DEFECTO = "EUR"


@dataclass(frozen=True, slots=True)
class Dinero:
    """Importe inmutable con moneda.

    - Siempre tiene 2 decimales (redondeo half-up).
    - La moneda se normaliza a mayúsculas.
    - Se compara y se hashea por valor.
    """

    cantidad: Decimal
    moneda: str = MONEDA_POR_DEFECTO

    def __post_init__(self) -> None:
        if self.cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
        if not self.moneda.strip():
            raise ValueError("La moneda no puede estar vacía")
        object.__setattr__(
            self,
            "cantidad",
            self.cantidad.quantize(CENTIMOS, rounding=ROUND_HALF_UP),
        )
        object.__setattr__(self, "moneda", self.moneda.strip().upper())

    @classmethod
    def cero(cls, moneda: str = MONEDA_POR_DEFECTO) -> "Dinero":
        return cls(Decimal("0"), moneda)

    @property
    def es_cero(self) -> bool:
        return self.cantidad == 0

    def _verificar_moneda(self, otro: "Dinero") -> None:
        if self.moneda != otro.moneda:
            raise MonedaIncompatible(self.moneda, otro.moneda)

    def __add__(self, otro: object) -> "Dinero | NotImplementedType":
        if not isinstance(otro, Dinero):
            return NotImplemented
        self._verificar_moneda(otro)
        return Dinero(self.cantidad + otro.cantidad, self.moneda)

    def __sub__(self, otro: object) -> "Dinero | NotImplementedType":
        if not isinstance(otro, Dinero):
            return NotImplemented
        self._verificar_moneda(otro)
        return Dinero(self.cantidad - otro.cantidad, self.moneda)

    def __mul__(self, factor: object) -> "Dinero | NotImplementedType":
        if isinstance(factor, bool) or not isinstance(factor, (int, Decimal)):
            return NotImplemented
        return Dinero(self.cantidad * factor, self.moneda)

    def __str__(self) -> str:
        return f"{self.cantidad:.2f} {self.moneda}"
