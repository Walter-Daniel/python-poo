# Ejercicios · 05 Polimorfismo y contratos

Criterio general: si tu servicio hace `isinstance`, `type(x) == ...` o importa una
implementación concreta, el ejercicio está mal. Depende de contratos.

---

## 1. Repositorio de productos

```python
@dataclass
class Producto:
    id: int
    nombre: str
    precio: float
    stock: int = 0
```

| Elemento | Contrato |
|---|---|
| `RepositorioProductos` | `Protocol` con `guardar`, `obtener`, `listar` |
| `RepoMemoria` | implementación en un `dict[int, Producto]` |
| `ServicioProductos` | recibe el repositorio por constructor |

`ServicioProductos`:

| Método | Comportamiento |
|---|---|
| `crear(nombre, precio, stock=0) -> Producto` | asigna ids 1, 2, 3... y guarda |
| `obtener(id) -> Producto` | si no existe → `LookupError("No existe el producto 7")` |
| `listar() -> list[Producto]` | delega en el repositorio |
| `reponer(id, cantidad) -> Producto` | suma stock; cantidad `<= 0` → `ValueError("La cantidad debe ser mayor que cero")` |

**Criterios:** `crear` dos veces asigna ids 1 y 2. El servicio funciona con cualquier
objeto que cumpla el protocolo, incluido un fake definido en el test que no hereda de
nada y registra las llamadas.

---

## 2. Strategy de descuentos

```python
class Descuento(Protocol):
    def aplicar(self, total: float) -> float: ...


def total_final(total: float, descuento: Descuento) -> float: ...
```

| Estrategia | Constructor | Resultado |
|---|---|---|
| `SinDescuento` | — | el total |
| `DescuentoPorcentaje` | `(porcentaje)` | `total * (1 - p/100)` |
| `DescuentoFijo` | `(monto)` | `total - monto` |

**Reglas:**
- el resultado nunca es negativo (mínimo `0.0`) y se redondea a 2 decimales
- `porcentaje < 0` o `> 100` → `ValueError("El porcentaje debe estar entre 0 y 100")`
- `monto < 0` → `ValueError("El monto no puede ser negativo")`

**Criterios:** `total_final(100, DescuentoPorcentaje(10)) == 90.0`;
`total_final(30, DescuentoFijo(100)) == 0.0`; `total_final` no conoce ninguna clase
concreta más allá del protocolo.

---

## 3. Exportadores con `ABC`

```python
class Exportador(ABC):
    @abstractmethod
    def exportar(self, filas: list[dict[str, object]]) -> str: ...
```

| Clase | Salida |
|---|---|
| `ExportadorCSV` | primera línea con las claves separadas por coma; luego una línea por fila |
| `ExportadorJSON` | `json.dumps(filas, ensure_ascii=False)` |

`exportar_pedidos(pedidos, exportador)` delega en `exportador.exportar(pedidos)`.

**Reglas:**
- lista vacía → `""` (ambos)
- CSV usa el orden de las claves del primer diccionario
- `Exportador()` debe lanzar `TypeError`

**Criterios:** `ExportadorCSV().exportar([{"id": 1, "total": 10.0}])` devuelve
`"id,total\n1,10.0"`. `json.loads(ExportadorJSON().exportar(filas)) == filas`.

---

## 4. Paginación genérica

```python
@dataclass(frozen=True)
class Pagina[T]:
    items: list[T]
    total: int
    pagina: int
    tamano: int
```

| Elemento | Contrato |
|---|---|
| validación | `total >= 0`, `pagina >= 1`, `tamano > 0` |
| `total_paginas` | `ceil(total / tamano)`; si `total == 0`, `0` |
| `hay_siguiente` | `pagina < total_paginas` |
| `hay_anterior` | `pagina > 1` |

**Errores:**
- `tamano <= 0` → `ValueError("El tamaño debe ser mayor que cero")`
- `pagina < 1` → `ValueError("La página debe ser mayor o igual que 1")`
- `total < 0` → `ValueError("El total no puede ser negativo")`

**Criterios:** `Pagina[int]([1, 2], total=5, pagina=1, tamano=2).total_paginas == 3` y
`hay_siguiente is True`; la de la página 3 no tiene siguiente; funciona también con
`Pagina[str]`.

---

## 5. Segregación de interfaces

```python
class LectorProductos(Protocol):
    def obtener(self, id_: int) -> Producto | None: ...
    def listar(self) -> list[Producto]: ...


class EscritorProductos(Protocol):
    def guardar(self, producto: Producto) -> None: ...
```

| Elemento | Contrato |
|---|---|
| `RepoMemoria` | implementa **ambos** protocolos |
| `ServicioConsulta` | recibe solo un `LectorProductos` |
| `buscar(id)` | `LookupError` si no existe |
| `catalogo()` | delega en `listar()` |

**Criterios:** un objeto `SoloLectura` que **solo** implementa `obtener` y `listar` debe
poder usarse con `ServicioConsulta`. Esto demuestra que el servicio no exige métodos que
no necesita (ISP).

---

```powershell
uv run pytest 05_polimorfismo
```
