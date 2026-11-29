# 06 · POO avanzada con propósito

**Objetivo:** usar las herramientas "avanzadas" solo cuando resuelven un problema real:
excepciones que comunican reglas de negocio, dunders que hacen que tus objetos se
comporten como tipos nativos y context managers que garantizan limpieza.

---

## 1. Excepciones propias

Una excepción es un objeto. Una jerarquía propia permite que el código cliente atrape
categorías, no mensajes de texto.

```python
class ErrorDeTienda(Exception):
    """Base de todos los errores de negocio de la tienda."""


class ProductoNoEncontrado(ErrorDeTienda):
    def __init__(self, sku: str) -> None:
        super().__init__(f"Producto no encontrado: {sku}")
        self.sku = sku


class StockInsuficiente(ErrorDeTienda):
    def __init__(self, sku: str, disponible: int, solicitado: int) -> None:
        super().__init__(
            f"Stock insuficiente para {sku}: disponible {disponible}, solicitado {solicitado}"
        )
        self.sku = sku
        self.disponible = disponible
        self.solicitado = solicitado
```

**Por qué heredar de una base común:** el router puede hacer

```python
except ErrorDeTienda as error:
    return JSONResponse(status_code=400, content={"error": str(error)})
```

y los errores inesperados (`KeyError`, `AttributeError`) siguen subiendo como 500 en vez
de disfrazarse de error de negocio.

**Por qué guardar datos en la excepción:** quien la atrapa puede decidir sin parsear el
mensaje (`error.disponible`, `error.sku`).

### Reglas

| Regla | Motivo |
|---|---|
| Hereda de `Exception`, no de `BaseException` | `KeyboardInterrupt` y `SystemExit` no son tuyos |
| Atrapa lo específico | `except Exception: pass` esconde bugs |
| No silencies | si no puedes hacer nada útil, deja subir |
| Usa `raise ... from error` | conserva la causa original en el traceback |
| No uses excepciones para control de flujo normal | "¿existe?" no es excepcional |
| Traduce en el borde | dominio lanza `StockInsuficiente`; el router lo convierte en 409 |

```python
try:
    producto = cargar_producto(sku)
except KeyError as error:
    raise ProductoNoEncontrado(sku) from error
```

`from error` mantiene la cadena: el traceback muestra "The above exception was the direct
cause...". Sin él, pierdes el contexto.

---

## 2. `__slots__`

Por defecto cada objeto tiene un `__dict__` (un diccionario) para sus atributos. `__slots__`
declara los atributos permitidos y elimina ese diccionario.

```python
class Punto:
    __slots__ = ("x", "y")

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y
```

- Menos memoria por instancia.
- Atributos fijos: `punto.z = 1` lanza `AttributeError` (detecta typos).
- No hay `__dict__`, así que no puedes añadir atributos dinámicos.
- Con dataclasses: `@dataclass(slots=True)`, que es lo que usarás el 95 % del tiempo.

**Cuándo:** muchas instancias (miles/millones), objetos pequeños y value objects.
**Cuándo no:** si necesitas atributos dinámicos, herencia múltiple complicada o
serialización que dependa de `__dict__`.

---

## 3. Dunders: hacer que el objeto se comporte como un tipo nativo

Python traduce sintaxis a métodos especiales:

| Sintaxis | Método | Ejemplo |
|---|---|---|
| `len(x)` | `__len__` | `len(carrito)` |
| `x in obj` | `__contains__` | `"teclado" in carrito` |
| `for item in obj` | `__iter__` | `for linea in pedido` |
| `obj[i]` | `__getitem__` | `pedido[0]`, `historial[1:3]` |
| `a + b` | `__add__` | `dinero1 + dinero2` |
| `str(x)` | `__str__` | `f"{pedido}"` |
| `with obj:` | `__enter__` / `__exit__` | transacción |

**Reglas de oro:**

1. **Coherencia:** si `__len__` dice 3, `__iter__` debe producir 3 elementos.
2. **Devuelve `NotImplemented`** (no `raise`) cuando el otro operando no es compatible;
   así Python intenta la operación reflejada y termina lanzando un `TypeError` claro.
3. **No inventes semántica:** `__add__` de un `Pedido` con otro `Pedido` no significa nada.

```python
class Dinero:
    def __add__(self, otro: object) -> "Dinero":
        if not isinstance(otro, Dinero):
            return NotImplemented
        if self.moneda != otro.moneda:
            raise ValueError("No se pueden sumar monedas distintas")
        return Dinero(self.cantidad + otro.cantidad, self.moneda)
```

---

## 4. Context managers

Garantizan que la limpieza ocurre **aunque haya excepción**:

```python
class Transaccion:
    def __init__(self, db: BaseDeDatos) -> None:
        self._db = db

    def __enter__(self) -> BaseDeDatos:
        self._db.begin()
        return self._db

    def __exit__(self, tipo, valor, traceback) -> bool:
        if tipo is None:
            self._db.commit()
        else:
            self._db.rollback()
        return False  # False = NO suprimir la excepción
```

```python
with Transaccion(db) as tx:
    tx.insertar(...)
# commit si todo fue bien; rollback si hubo excepción
```

**Detalle crítico:** `__exit__` devuelve `False` (o `None`) para que la excepción se
propague. Devolver `True` la silencia, y eso casi nunca es lo que quieres.

Alternativa más corta con `contextlib`:

```python
from contextlib import contextmanager


@contextmanager
def transaccion(db):
    respaldo = db.copiar()
    try:
        yield db
        db.commit()
    except Exception:
        db.restaurar(respaldo)
        raise
```

`__del__` **no** es la alternativa: no se ejecuta cuándo esperas. Para recursos, `with` o
`try/finally`.

---

## 5. Errores típicos

- `except Exception: pass` (el peor antipatrón de Python).
- Crear diez excepciones que nadie atrapa de forma distinta.
- Lanzar `Exception("algo falló")` sin tipo propio.
- Perder la causa con `raise NuevaError()` sin `from`.
- Usar excepciones para "no encontrado" cuando el `None` es parte del contrato... y
  viceversa: devolver `None` cuando la ausencia es un error.
- `__exit__` devolviendo `True` sin querer.
- `__eq__` que lanza en vez de devolver `NotImplemented`.
- `__slots__` en una clase que necesita atributos dinámicos.
- `__len__` que cuenta una cosa e `__iter__` que recorre otra.

---

## Archivos del módulo

| Archivo | Qué muestra |
|---|---|
| `ejemplo_01_excepciones.py` | jerarquía, atributos, `from`, captura específica |
| `ejemplo_02_dunders.py` | `Carrito` iterable + `Dinero` aritmético |
| `ejemplo_03_context_manager.py` | transacción con commit/rollback |
| `ejercicios.md` | 5 ejercicios |
| `soluciones/` | referencia + tests |

```powershell
uv run python 06_avanzado/ejemplo_01_excepciones.py
uv run pytest 06_avanzado
```
