# Ejercicios · 03 Identidad y valor

Usa `Decimal` para dinero **siempre**. Nada de `float` en este módulo.

---

## 1. `Dinero` (value object)

```python
@dataclass(frozen=True, slots=True)
class Dinero:
    cantidad: Decimal
    moneda: str = "EUR"
```

| Elemento | Contrato |
|---|---|
| `__post_init__` | valida y normaliza |
| `__add__(otro)` | suma; moneda distinta → `ValueError("No se pueden operar monedas distintas")` |
| `__sub__(otro)` | resta; misma regla de moneda |
| `__mul__(factor)` | multiplica por `int` o `Decimal` |
| `es_cero` | property `bool` |
| `__str__` | `"10.00 EUR"` |

**Reglas de normalización:**
- `cantidad < 0` → `ValueError("La cantidad no puede ser negativa")`
- redondear a 2 decimales con `ROUND_HALF_UP` (`10.505` → `10.51`)
- `moneda` en mayúsculas (`"eur"` → `"EUR"`)

**Criterios:** `Dinero(Decimal("10")) == Dinero(Decimal("10.00"))`; `hash` funciona;
`Dinero(Decimal("10")) + Dinero(Decimal("5.5")) == Dinero(Decimal("15.50"))`;
`Dinero(Decimal("10")) * 3 == Dinero(Decimal("30"))`.

---

## 2. `Email` (value object)

```python
@dataclass(frozen=True, slots=True)
class Email:
    valor: str
```

| Elemento | Contrato |
|---|---|
| `__post_init__` | `strip()`, `lower()`, valida y guarda el valor normalizado |
| válido | algo antes de `@`, algo después, un punto en el dominio, sin espacios |

**Errores:** `ValueError("Email inválido")` para `""`, `"ana"`, `"ana@"`, `"ana@correo"`,
`"ana correo@x.com"`.

**Criterios:** `Email("  Ana@Correo.COM ").valor == "ana@correo.com"`; es inmutable;
dos emails iguales son iguales y comparten hash.

---

## 3. `Producto` (entidad)

```python
@dataclass(eq=False)
class Producto:
    id: int
    nombre: str
    precio: Decimal
```

| Elemento | Contrato |
|---|---|
| `__eq__` | iguales si y solo si mismo `id` |
| `__eq__` con otro tipo | `NotImplemented` |
| `__hash__` | `hash(self.id)` |
| `__repr__` | el de dataclass (`Producto(id=1, ...)`) |

**Criterios:** dos productos con el mismo `id` y distinto nombre son iguales y colapsan
en un `set`. `producto == "1"` es `False`, no una excepción.

---

## 4. Estados de pedido

```python
class EstadoPedido(StrEnum):
    BORRADOR = "borrador"
    CONFIRMADO = "confirmado"
    ENVIADO = "enviado"
    ENTREGADO = "entregado"
    CANCELADO = "cancelado"
```

| Transición | ¿Válida? |
|---|---|
| BORRADOR → CONFIRMADO | sí |
| BORRADOR → CANCELADO | sí |
| CONFIRMADO → ENVIADO | sí |
| CONFIRMADO → CANCELADO | sí |
| ENVIADO → ENTREGADO | sí |
| cualquier otra | no |

Implementa `puede_transicionar(actual: EstadoPedido, nuevo: EstadoPedido) -> bool`.

**Criterios:** `EstadoPedido("pagado")` lanza `ValueError`; `ENTREGADO` y `CANCELADO` no
admiten ninguna transición; `EstadoPedido.ENVIADO == "enviado"` es `True`.

---

## 5. `LineaPedido` (value object)

```python
@dataclass(frozen=True, slots=True)
class LineaPedido:
    producto_id: int
    cantidad: int
    precio_unitario: Decimal
```

| Elemento | Contrato |
|---|---|
| `__post_init__` | `cantidad > 0`, `precio_unitario >= 0` |
| `subtotal` | property: `cantidad * precio_unitario` redondeado a 2 decimales |
| `con_cantidad(nueva)` | devuelve una **nueva** línea con otra cantidad |

**Errores:**
- `cantidad <= 0` → `ValueError("La cantidad debe ser mayor que cero")`
- `precio_unitario < 0` → `ValueError("El precio no puede ser negativo")`

**Criterios:** `LineaPedido(1, 3, Decimal("19.90")).subtotal == Decimal("59.70")`;
`con_cantidad` no muta la original; es hashable.

---

```powershell
uv run pytest 03_identidad_valor
```
