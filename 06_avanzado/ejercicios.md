# Ejercicios · 06 POO avanzada

---

## 1. Jerarquía de errores de inventario

```python
class ErrorInventario(Exception): ...


class ProductoNoEncontrado(ErrorInventario): ...


class StockInsuficiente(ErrorInventario): ...
```

| Error | Constructor | Mensaje |
|---|---|---|
| `ProductoNoEncontrado` | `(sku)` | `f"Producto no encontrado: {sku}"` |
| `StockInsuficiente` | `(sku, disponible, solicitado)` | `f"Stock insuficiente para {sku}: disponible {disponible}, solicitado {solicitado}"` |

Ambos guardan sus datos como atributos (`sku`, `disponible`, `solicitado`).

```python
def vender(inventario: dict[str, int], sku: str, cantidad: int) -> int:
    """Descuenta stock y devuelve el nuevo valor."""
```

**Reglas:**
- `cantidad <= 0` → `ValueError("La cantidad debe ser mayor que cero")`
- `sku` no está en el inventario → `ProductoNoEncontrado(sku)`
- `cantidad > stock` → `StockInsuficiente(sku, stock, cantidad)`
- si falla, el inventario **no cambia**

**Criterios:** `except ErrorInventario` atrapa los dos errores propios y no atrapa el
`ValueError`. `error.disponible` está disponible sin parsear el mensaje.

---

## 2. Carrito con dunders

| Sintaxis | Comportamiento |
|---|---|
| `len(carrito)` | cantidad de ítems |
| `for nombre, precio in carrito` | recorre tuplas `(nombre, precio)` |
| `"Teclado" in carrito` | busca por nombre |
| `carrito[0]` | accede por índice |
| `carrito.total` | suma de precios |

**Criterios:** `len` y `list` son coherentes (mismo número de elementos). Un carrito
vacío tiene `len == 0`, `total == 0` y no contiene nada. `carrito[5]` lanza `IndexError`.

---

## 3. Transacción con context manager

```python
class BaseFalsa:
    def __init__(self) -> None:
        self.datos: dict[str, int] = {"saldo": 100}
        self.confirmado = False
        self.revertido = False

    def commit(self) -> None: ...
    def rollback(self) -> None: ...


class Transaccion:
    def __init__(self, db: BaseFalsa) -> None: ...
    def __enter__(self) -> BaseFalsa: ...
    def __exit__(self, tipo, valor, traceback) -> bool: ...
```

**Comportamiento:**
- `__enter__` guarda una copia de `db.datos` y devuelve `db`
- sin excepción → `db.commit()` (`confirmado = True`)
- con excepción → restaura `db.datos`, `revertido = True` y **no** la suprime

**Criterios:** si el bloque lanza `RuntimeError`, este se propaga y los datos quedan como
antes. Si no hay excepción, los cambios persisten y `confirmado` es `True`.

---

## 4. `Dinero` aritmético

```python
@dataclass(frozen=True, slots=True)
class Dinero:
    cantidad: Decimal
    moneda: str = "EUR"
```

| Operación | Comportamiento |
|---|---|
| `a + b`, `a - b` | mismo tipo y moneda; si la moneda difiere → `ValueError("No se pueden operar monedas distintas")` |
| `a * n` | `n` es `int` o `Decimal` |
| operando incompatible | devuelve `NotImplemented` (Python acaba lanzando `TypeError`) |
| cantidad negativa | `ValueError("La cantidad no puede ser negativa")` |
| `str(a)` | `"10.00 EUR"` |

**Criterios:** `Dinero(D("10")) + "x"` lanza `TypeError`, no `AttributeError`.
`Dinero(D("10")).__add__("x") is NotImplemented` es `True`.
`Dinero(D("5")) - Dinero(D("10"))` lanza `ValueError` por cantidad negativa.

---

## 5. `Historial` como secuencia

```python
class Historial:
    def agregar(self, evento: str) -> None: ...
```

| Sintaxis | Comportamiento |
|---|---|
| `len(historial)` | número de eventos |
| `for evento in historial` | recorre en orden de inserción |
| `historial[0]` | primero |
| `historial[-1]` | último |
| `historial[1:3]` | rebanada (lista) |
| `historial.ultimo` | property con el último evento (`None` si vacío) |

**Criterios:** `historial[99]` lanza `IndexError`; `list(historial)` devuelve los eventos
en orden; mutar el resultado de una rebanada no altera el historial.

---

```powershell
uv run pytest 06_avanzado
```
