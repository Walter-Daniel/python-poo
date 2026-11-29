# 03 · Identidad, valor e inmutabilidad

**Objetivo:** decidir cuándo dos objetos son "el mismo" y cuándo son "iguales", proteger
el dinero de los floats y modelar estados con `Enum`. Este módulo es el que más cambia
la calidad de un backend.

---

## 1. `==` no es `is`

| Operador | Pregunta | Se puede sobrescribir |
|---|---|---|
| `is` | ¿es el mismo objeto en memoria? | no |
| `==` | ¿son iguales según el tipo? | sí, con `__eq__` |

Por defecto, `==` hace lo mismo que `is`. Dos objetos con los mismos datos pero creados
por separado son distintos:

```python
class Producto:
    def __init__(self, id_: int) -> None:
        self.id = id_


Producto(1) == Producto(1)  # False (identidad)
```

Eso casi nunca es lo que quieres en un backend.

---

## 2. `__eq__` y `__hash__` van juntos

```python
class Producto:
    def __init__(self, id_: int, nombre: str) -> None:
        self.id = id_
        self.nombre = nombre

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Producto):
            return NotImplemented
        return self.id == otro.id

    def __hash__(self) -> int:
        return hash(self.id)
```

**El contrato:**

1. Si `a == b`, entonces `hash(a) == hash(b)`.
2. `hash` debe ser estable mientras el objeto viva.
3. `__eq__` debe ser reflexivo, simétrico y transitivo.

**La trampa:** si defines `__eq__` y no defines `__hash__`, Python pone `__hash__ = None`
y el objeto deja de poder usarse en `set` o como clave de `dict`:

```python
class Punto:
    def __init__(self, x: int) -> None:
        self.x = x

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, Punto) and self.x == otro.x


hash(Punto(1))  # TypeError: unhashable type: 'Punto'
```

**Regla:** objeto **mutable** → define `__eq__` pero deja que sea *unhashable*. Objeto
**inmutable** → define `__eq__` **y** `__hash__`.

Si un objeto mutable cambia después de usarse como clave, su hash cambia y la clave
"desaparece" del diccionario. Es un bug silencioso y brutal.

---

## 3. Entidad vs Value Object

| | Entidad | Value Object |
|---|---|---|
| Se define por | su **identidad** (`id`) | su **valor** |
| ¿Mutable? | normalmente sí | no, inmutable |
| Igualdad | mismo `id` | mismos valores |
| Ejemplos | `Producto`, `Pedido`, `Cliente` | `Dinero`, `Email`, `ISBN`, `Rango` |
| Hash | por `id` | por todos los campos |

```python
# Dos productos con el mismo id son el MISMO producto, aunque el nombre esté mal escrito.
Producto(id=7, nombre="Teclado") == Producto(id=7, nombre="Teclado gamer")

# Dos billetes de 10 € son intercambiables: no importa cuál tengas.
Dinero(Decimal("10.00"), "EUR") == Dinero(Decimal("10.00"), "EUR")
```

**Por qué importa en un backend:** si `Dinero` es un value object validado, es imposible
mandar `"diez euros"` a la base de datos. La validación ocurre una vez, al construir.

### Nunca uses `float` para dinero

```python
0.1 + 0.2 == 0.3  # False
```

`float` es binario y no representa exactamente los decimales. Usa `Decimal`:

```python
from decimal import Decimal

Decimal("0.1") + Decimal("0.2") == Decimal("0.3")  # True
```

---

## 4. `@dataclass`

Genera `__init__`, `__repr__` y `__eq__` por ti, y opcionalmente más.

```python
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Dinero:
    cantidad: Decimal
    moneda: str = "EUR"

    def __post_init__(self) -> None:
        # Validación después del __init__ generado.
        if self.cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
```

| Opción | Efecto | Cuándo |
|---|---|---|
| `frozen=True` | inmutable; `__hash__` coherente | value objects |
| `slots=True` | sin `__dict__`; menos memoria, atributos fijos | muchas instancias |
| `field(default_factory=list)` | default mutable seguro | listas/dicts |
| `__post_init__` | validar o normalizar tras el init | casi siempre |
| `kw_only=True` | obliga a usar nombres | clases con muchos campos |
| `order=True` | genera `<`, `<=`, `>` | cuando el orden tiene sentido |

**`frozen=True` y `__post_init__`:** para modificar un campo en un objeto congelado hay
que usar `object.__setattr__(self, "campo", valor)`. Es feo a propósito: normalizar debe
ser la excepción, no la regla.

**Trampa clásica:**

```python
@dataclass
class Pedido:
    lineas: list[str] = []  # ValueError al definir la clase: mutable por defecto
```

Python lo prohíbe porque ese `[]` se compartiría entre todas las instancias (el bug del
módulo 01). Se escribe:

```python
    lineas: list[str] = field(default_factory=list)
```

**Cuándo NO usar dataclass:** si el `__init__` tiene lógica compleja, si necesitas
controlar cada asignación o si la clase tiene mucha responsabilidad. Una dataclass es
para datos, no para comportamiento pesado.

---

## 5. `Enum`: estados con un conjunto cerrado

```python
from enum import StrEnum


class EstadoPedido(StrEnum):
    BORRADOR = "borrador"
    CONFIRMADO = "confirmado"
    ENVIADO = "enviado"
    ENTREGADO = "entregado"
    CANCELADO = "cancelado"
```

Ventajas: no hay strings mágicos, el editor autocompleta, `isinstance` y comparaciones
son seguras y un valor inválido falla al construirse.

```python
pedido.estado = EstadoPedido.CONFIRMADO
if pedido.estado is EstadoPedido.CANCELADO:
    ...
```

`StrEnum` (3.11+) hace que el valor sea también un `str`, útil para JSON y bases de datos.

**Las transiciones también son dominio:**

```python
TRANSICIONES = {
    EstadoPedido.BORRADOR: {EstadoPedido.CONFIRMADO, EstadoPedido.CANCELADO},
    EstadoPedido.CONFIRMADO: {EstadoPedido.ENVIADO, EstadoPedido.CANCELADO},
    ...
}
```

Modelar las transiciones como datos evita cadenas de `if` repartidas por el código.

---

## 6. Errores típicos

- Usar `==` esperando comparación por valor y obtener identidad.
- Definir `__eq__` sin `__hash__` y romper `set`/`dict`.
- Hacer hashable un objeto mutable.
- Comparar entidades por todos sus campos (dos pedidos iguales con distinto `id` no son
  el mismo pedido).
- Usar `float` para precios.
- `list = []` como default de dataclass.
- Usar strings sueltos para estados (`"confirmado"` con tilde y sin tilde).
- Olvidar `__post_init__` y permitir value objects inválidos.

---

## Archivos del módulo

| Archivo | Qué muestra |
|---|---|
| `ejemplo_01_eq_hash.py` | identidad vs igualdad, hash, entidad por `id` |
| `ejemplo_02_dataclasses.py` | `Dinero` inmutable, `default_factory`, `__post_init__` |
| `ejemplo_03_enum.py` | estados y transiciones válidas |
| `ejercicios.md` | 5 ejercicios |
| `soluciones/` | referencia + tests |

```powershell
uv run python 03_identidad_valor/ejemplo_02_dataclasses.py
uv run pytest 03_identidad_valor
```
