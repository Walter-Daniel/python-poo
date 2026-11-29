# 08 · Testing de código orientado a objetos

**Objetivo:** escribir tests que te permitan refactorizar sin miedo. En POO esto importa
el doble: si tus clases están bien separadas, se testean solas; si no, cada test necesita
media aplicación.

---

## 1. Qué testear y en qué capa

```
        ▲  pocos, lentos
        │  API (TestClient)        status codes, validación, serialización
        │  Integración (SQLite)    mapeo ORM ↔ dominio, SQL
        │  Servicio (fakes)        orquestación, transacciones lógicas
        ▼  muchos, rápidos
           Dominio (puro)          invariantes, cálculos, transiciones
```

| Capa | Qué se prueba | Con qué |
|---|---|---|
| Dominio | reglas, validaciones, transiciones | nada: objetos puros |
| Servicio | coordinación, orden de operaciones | repositorios fake |
| Repositorio | SQL, mapeo | base real en memoria / `tmp_path` |
| API | rutas, errores HTTP, schemas | `TestClient` |

**Señal de buen diseño:** el dominio se testea sin base de datos, sin red y sin FastAPI.
Si no puedes, la lógica está en el sitio equivocado.

---

## 2. pytest en 30 segundos

```python
# test_cuenta.py
from decimal import Decimal

import pytest

from tienda.domain.cuenta import Cuenta


def test_depositar_aumenta_el_saldo() -> None:
    cuenta = Cuenta("Ana", Decimal("100"))

    cuenta.depositar(Decimal("50"))

    assert cuenta.saldo == Decimal("150")


def test_retirar_mas_que_el_saldo_falla() -> None:
    cuenta = Cuenta("Ana", Decimal("100"))

    with pytest.raises(ValueError, match="Saldo insuficiente"):
        cuenta.retirar(Decimal("200"))

    assert cuenta.saldo == Decimal("100")
```

- Descubre archivos `test_*.py` y funciones `test_*`.
- `assert` normal: pytest reescribe la expresión y te muestra los valores.
- `pytest.raises(Tipo, match="regex")` verifica tipo **y** mensaje.
- `approx` para floats: `assert total == pytest.approx(69.8)`.

### Nombres

`test_retirar_mas_que_el_saldo_falla` documenta el comportamiento. `test_retirar_2` no.
Cuando un test falla, el nombre debe decirte qué se rompió sin abrir el archivo.

### Arrange · Act · Assert

```python
def test_confirmar_descuenta_stock() -> None:
    # arrange
    servicio, productos = crear_servicio()
    pedido = servicio.crear("ana")
    servicio.agregar(pedido.id, 1, 2)

    # act
    servicio.confirmar(pedido.id)

    # assert
    assert productos.obtener(1).stock == 3
```

Un test, un comportamiento. Si necesitas dos `act`, probablemente son dos tests.

---

## 3. `parametrize`: muchos casos, un test

```python
@pytest.mark.parametrize(
    ("edad", "esperado"),
    [(17, False), (18, True), (65, True), (0, False)],
    ids=["menor", "justo-18", "adulto-mayor", "bebé"],
)
def test_es_mayor_de_edad(edad: int, esperado: bool) -> None:
    assert es_mayor_de_edad(edad) is esperado
```

Los `ids` hacen que el reporte se lea como una lista de casos. Úsalo para validaciones y
casos límite; no para esconder diez comportamientos distintos en una tabla.

---

## 4. Fixtures

Una fixture es un dato o entorno preparado que pytest inyecta por nombre.

```python
@pytest.fixture
def servicio() -> ServicioProductos:
    return ServicioProductos(RepoMemoria())


def test_crear_producto(servicio: ServicioProductos) -> None:
    producto = servicio.crear("Teclado", 49.9)
    assert producto.id == 1
```

- Scope por defecto: **function** (instancia nueva por test). Aísla los tests.
- `conftest.py` comparte fixtures con todo el directorio y subdirectorios.
- `yield` para limpiar:

```python
@pytest.fixture
def conexion():
    con = crear_conexion()
    yield con
    con.close()
```

**Regla:** una fixture por recurso, no una fixture "helper" que hace siete cosas.

---

## 5. Fakes, stubs y mocks

| Doble | Qué hace | Cuándo |
|---|---|---|
| **Stub** | devuelve datos fijos | simular una respuesta |
| **Fake** | implementación simplificada pero real | repositorio en memoria |
| **Mock** | registra llamadas y verifica interacciones | comprobar que se envió un email |

```python
class RepoMemoria:
    def __init__(self) -> None:
        self._datos: dict[int, Producto] = {}

    def guardar(self, producto: Producto) -> None:
        self._datos[producto.id] = producto

    def obtener(self, id_: int) -> Producto | None:
        return self._datos.get(id_)

    def listar(self) -> list[Producto]:
        return list(self._datos.values())
```

Un fake respeta el contrato y se comporta como el real (en pequeño). El servicio se testea
igual que en producción, sin `Mock()` por todas partes.

**Cuándo mockear:** dependencias externas que no controlas (SMTP, pasarela de pago, HTTP).
**Cuándo no:** tu propio dominio, tus repositorios, tus servicios. Ahí un fake es más
honesto y menos frágil.

**Anti-test:** `mock.assert_called_once_with(...)` para todo. Verifica *cómo* se hizo, no
*qué* se logró. Se rompe con cada refactor aunque el comportamiento sea correcto.

---

## 6. Testear la API

```python
from fastapi.testclient import TestClient

from tienda.api.main import crear_app


def test_crear_producto() -> None:
    cliente = TestClient(crear_app())

    respuesta = cliente.post("/productos", json={"nombre": "Teclado", "precio": 49.9})

    assert respuesta.status_code == 201
    assert respuesta.json()["nombre"] == "Teclado"
```

- Una app nueva por test (o `dependency_overrides` para inyectar fakes).
- Prueba el **contrato HTTP**: código, forma del JSON, validación (422), errores (404/409).
- No repitas en la API las reglas que ya probaste en el dominio.

```python
app.dependency_overrides[get_servicio] = lambda: servicio_fake
```

---

## 7. Cobertura

`pytest --cov` mide líneas ejecutadas, no comportamiento probado. 100 % de cobertura con
tests triviales sigue siendo mala suite. Persigue:

1. Todos los invariantes del dominio.
2. Todos los caminos de error de negocio.
3. Los bordes (`0`, negativo, vacío, duplicado).
4. Los casos que ya te rompieron una vez (test de regresión).

---

## 8. Señales de una mala suite

- Tests que fallan según el orden de ejecución (estado compartido).
- Un test que necesita 8 mocks para correr.
- `sleep()` para esperar algo.
- Tests que verifican métodos privados (`_calcular`) en vez de comportamiento.
- `assert resultado is not None` como única comprobación.
- Tests duplicados con datos ligeramente distintos (usa `parametrize`).
- Probar en la API lo que ya está probado en el dominio.

---

## Archivos del módulo

| Archivo | Qué muestra |
|---|---|
| `codigo_a_testear.py` | código base de los ejercicios (dominio, servicio y API) |
| `conftest.py` | fixture compartida `servicio` |
| `test_ejemplo_01_parametrize.py` | casos límite con `parametrize` |
| `test_ejemplo_02_fixtures_fakes.py` | fixture + fake repo + service |
| `test_ejemplo_03_api.py` | `TestClient`, validación de entrada y errores HTTP |
| `ejercicios.md` | 5 encargos de testing |
| `soluciones/test_sol_08.py` | suite de referencia |

```powershell
uv run pytest 08_testing -v
```
