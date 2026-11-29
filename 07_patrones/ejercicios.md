# Ejercicios · 07 Patrones y arquitectura

Los cinco ejercicios construyen el mismo mini-backend de pedidos. Si los haces en orden,
al terminar tienes el ensayo general del proyecto final.

Estructura sugerida (puedes usar un solo archivo si prefieres):

```
mi_backend/
  dominio.py      # 1
  puertos.py      # 1
  servicio.py     # 1
  descuentos.py   # 2
  repos_sqlite.py # 3 + 4
  borde.py        # opcional
```

---

## 1. Dominio + repositorio + servicio

### Dominio

```python
class EstadoPedido(StrEnum):
    BORRADOR = "borrador"
    CONFIRMADO = "confirmado"
    CANCELADO = "cancelado"


class ErrorDeTienda(Exception): ...


class ProductoNoEncontrado(ErrorDeTienda): ...


class PedidoNoEncontrado(ErrorDeTienda): ...


class StockInsuficiente(ErrorDeTienda): ...


class PedidoVacio(ErrorDeTienda): ...


class TransicionInvalida(ErrorDeTienda): ...


@dataclass
class Producto:
    id: int
    nombre: str
    precio: float
    stock: int


@dataclass(frozen=True)
class LineaPedido:
    producto_id: int
    cantidad: int
    precio_unitario: float


@dataclass
class Pedido:
    id: int
    cliente: str
    lineas: list[LineaPedido] = field(default_factory=list)
    estado: EstadoPedido = EstadoPedido.BORRADOR
```

Reglas de `Pedido`:
- `total` → suma de subtotales
- `agregar(linea)` → solo en `BORRADOR`; si no, `TransicionInvalida(estado, "modificar")`
- `confirmar()` → solo desde `BORRADOR`; sin líneas → `PedidoVacio`; pasa a `CONFIRMADO`
- `cancelar()` → desde `BORRADOR` o `CONFIRMADO`; si no, `TransicionInvalida(estado, "cancelar")`
- `LineaPedido` con `cantidad <= 0` → `ValueError("La cantidad debe ser mayor que cero")`

### Puertos y memoria

`RepositorioProductos` y `RepositorioPedidos` como `Protocol` con `guardar`, `obtener`,
`listar`. Implementa ambos en memoria con un `dict`.

### Servicio

```python
class ServicioPedidos:
    def __init__(self, pedidos, productos) -> None: ...
```

| Método | Comportamiento |
|---|---|
| `crear(cliente)` | ids 1, 2, 3...; guarda y devuelve el pedido |
| `obtener(id)` | `PedidoNoEncontrado` si no existe |
| `agregar(id, producto_id, cantidad)` | valida cantidad y producto; delega en `pedido.agregar` |
| `confirmar(id)` | **valida todo el stock antes de descontar**, confirma y guarda |
| `cancelar(id)` | cancela; si estaba `CONFIRMADO`, devuelve el stock |

**Criterio clave:** si una línea no tiene stock, **ningún** producto se descuenta y el
pedido sigue en `BORRADOR`. El servicio valida primero, muta después.

---

## 2. Strategy de descuentos

```python
class Descuento(Protocol):
    def aplicar(self, total: float) -> float: ...


def total_con_descuento(pedido: Pedido, descuento: Descuento) -> float: ...
```

| Estrategia | Regla |
|---|---|
| `SinDescuento` | devuelve el total |
| `DescuentoPorcentaje(porcentaje)` | `porcentaje` entre 0 y 100 |
| `DescuentoPorVolumen(umbral=100, porcentaje=10)` | aplica el porcentaje solo si `total >= umbral` |

**Reglas:** resultado nunca negativo, redondeado a 2 decimales.
`DescuentoPorcentaje(-1)` y `DescuentoPorVolumen(umbral=-1)` → `ValueError`.

**Criterios:** añadir un descuento nuevo no requiere tocar `total_con_descuento` ni el
servicio.

---

## 3. Repositorio SQLite

```python
class RepoSqliteProductos:
    def __init__(self, ruta: str = ":memory:") -> None: ...
    def guardar(self, producto: Producto) -> None: ...
    def obtener(self, producto_id: int) -> Producto | None: ...
    def listar(self) -> list[Producto]: ...
    def cerrar(self) -> None: ...
```

- tabla `productos(id INTEGER PRIMARY KEY, nombre TEXT, precio REAL, stock INTEGER)`
- `guardar` hace *upsert*: si el id existe, actualiza
- `obtener` devuelve `None` si no existe
- usa `sqlite3` de la biblioteca estándar

**Criterios:** guardar, recuperar y actualizar funcionan con `:memory:`; el servicio del
ejercicio 1 funciona igual con este repositorio (mismo protocolo).

---

## 4. Factory de repositorios

```python
def crear_repositorio(entorno: str, ruta: str = ":memory:") -> RepositorioProductos: ...
```

| `entorno` | Devuelve |
|---|---|
| `"memoria"` | `RepoMemoriaProductos()` |
| `"sqlite"` | `RepoSqliteProductos(ruta)` |
| otro | `ValueError(f"Entorno desconocido: {entorno}")` |

**Criterios:** el tipo devuelto cumple el `Protocol`; `crear_repositorio("memoria")` no
abre conexiones.

---

## 5. Cancelar con devolución de stock

Implementa `ServicioPedidos.cancelar(id)` con estas reglas:

| Estado previo | Efecto |
|---|---|
| `BORRADOR` | pasa a `CANCELADO`; stock intacto |
| `CONFIRMADO` | pasa a `CANCELADO`; **devuelve** el stock de cada línea |
| `CANCELADO` | `TransicionInvalida` |

**Criterios:** cancelar dos veces lanza `TransicionInvalida`; cancelar un pedido
confirmado deja el stock exactamente como estaba antes de confirmarlo; cancelar un
borrador no suma stock (nunca se descontó).

---

```powershell
uv run pytest 07_patrones
```
