# 07 · Patrones y arquitectura por capas

**Objetivo:** dejar de escribir clases sueltas y empezar a escribir un sistema. Aquí
aparecen los patrones que usarás en el proyecto final: repositorio, servicio, factory,
strategy y una separación de capas que se pueda defender en un examen.

---

## 1. Las cuatro capas

```
api/            HTTP: routers, schemas, códigos de estado
   ↓
application/    casos de uso: crear pedido, confirmar, cancelar
   ↓
domain/         reglas de negocio: Pedido, Dinero, estados, errores
   ↑
infrastructure/ SQLAlchemy, HTTP clients, email, caché
```

| Capa | Responsabilidad | Puede importar | No puede |
|---|---|---|---|
| `domain` | entidades, value objects, reglas, excepciones | solo stdlib | FastAPI, SQLAlchemy, HTTP |
| `application` | orquestar casos de uso, transacciones lógicas | `domain` | framework web, SQL |
| `infrastructure` | implementar puertos: repos, clientes | `domain`, `application` | nada de HTTP de entrada |
| `api` | traducir HTTP ↔ aplicación | `application`, `domain` (errores) | lógica de negocio |

**La regla de dependencia:** las flechas apuntan hacia dentro. `domain` no sabe que existe
una base de datos. Si mañana cambias FastAPI por Flask, el dominio no se toca.

**Cómo se comprueba en 10 segundos:** abre `domain/` y busca `import fastapi`,
`import sqlalchemy` o `requests`. Si aparece, la arquitectura ya está rota.

---

## 2. Repository

Un repositorio se comporta como una **colección** de entidades y esconde la persistencia.

```python
class RepositorioPedidos(Protocol):
    def guardar(self, pedido: Pedido) -> None: ...
    def obtener(self, id_: int) -> Pedido | None: ...
    def listar(self) -> list[Pedido]: ...
```

Detalles que importan:

- El contrato habla de **dominio** (`Pedido`), no de filas ni de `Session`.
- Devuelve `None` o lanza una excepción de dominio, no `NoResultFound` de SQLAlchemy.
- `guardar` decide si inserta o actualiza; el servicio no lo sabe.
- El mapeo ORM ↔ dominio ocurre **dentro** de infraestructura.

```python
class RepositorioPedidosSQL:
    def obtener(self, id_: int) -> Pedido | None:
        fila = self._session.get(PedidoORM, id_)
        return None if fila is None else a_dominio(fila)
```

**Anti-patrón:** un repositorio con 30 métodos (`buscar_por_cliente_y_estado_y_fecha...`).
Si necesitas consultas complejas, crea métodos con nombre de caso de uso o un objeto de
consulta aparte.

---

## 3. Servicio de aplicación

Orquesta: carga entidades, aplica reglas, guarda, notifica. **No contiene reglas de
negocio propias.**

```python
class ServicioPedidos:
    def __init__(self, pedidos: RepositorioPedidos, productos: RepositorioProductos) -> None:
        self._pedidos = pedidos
        self._productos = productos

    def confirmar(self, pedido_id: int) -> None:
        pedido = self._pedidos.obtener(pedido_id)
        if pedido is None:
            raise PedidoNoEncontrado(pedido_id)
        # La regla vive en el dominio: el servicio solo coordina.
        pedido.confirmar()
        self._pedidos.guardar(pedido)
```

**Regla para distinguir:** si la lógica se puede probar sin repositorios, va en el
dominio. Si necesita coordinar varias cosas, va en el servicio.

---

## 4. Factory

Encapsula la creación y la configuración. El resto del código no sabe qué implementación
concreta usa.

```python
def crear_repositorio(entorno: str) -> RepositorioPedidos:
    if entorno == "test":
        return RepositorioPedidosMemoria()
    if entorno == "prod":
        return RepositorioPedidosSQL(crear_session())
    raise ValueError(f"Entorno desconocido: {entorno}")
```

También es el lugar natural para el **composition root**: el único sitio donde se juntan
implementaciones concretas.

---

## 5. Strategy y DTO

- **Strategy** (módulo 05): variar un algoritmo sin tocar al cliente. Descuentos,
  impuestos, ordenamientos, políticas de envío.
- **DTO / Schema:** objetos planos para cruzar fronteras (HTTP, colas, archivos). En
  FastAPI son los modelos Pydantic. **No** son las entidades del dominio.

```
HTTP JSON  →  PedidoIn (schema)  →  Servicio  →  Pedido (dominio)  →  PedidoOut (schema)
```

Si devuelves la entidad ORM directamente, acoplas la API al esquema y filtras columnas
internas sin querer.

---

## 6. SOLID aterrizado

| Principio | Pregunta | Ejemplo en la tienda |
|---|---|---|
| **S**ingle responsibility | ¿cuántas razones hay para cambiar esta clase? | `Pedido` no manda emails |
| **O**pen/closed | ¿puedo añadir un caso sin editar el núcleo? | nueva estrategia de descuento |
| **L**iskov | ¿la subclase sustituye a la base? | `Cuadrado` sin setters (módulo 04) |
| **I**nterface segregation | ¿la interfaz pide más de lo que uso? | `LectorProductos` vs `EscritorProductos` |
| **D**ependency inversion | ¿dependo de una abstracción? | `ServicioPedidos(Protocol)` |

**Sobre "open/closed":** no significa que nunca edites código. Significa que las
variaciones previsibles (canales, descuentos, impuestos) se añaden sin tocar el servicio.

---

## 7. Antipatrones de arquitectura

| Antipatrón | Señal | Arreglo |
|---|---|---|
| Clase Dios | 800 líneas, 12 dependencias | dividir por capas |
| Dominio anémico | entidades solo con getters, reglas en el servicio | métodos en la entidad |
| Lógica en el router | `if producto.stock < ...` en el endpoint | mover al dominio/servicio |
| ORM como DTO | `response_model=PedidoORM` | schema Pydantic |
| Import circular | `servicio` ↔ `repos` | depender de puertos |
| Service locator | `container.get("repo")` dentro del método | inyectar por constructor |
| Repositorio genérico | `Repository[T]` con `query()` | repos por agregado, métodos claros |

---

## 8. Cómo saber si tu diseño está bien

1. ¿Puedo testear `Pedido.confirmar()` sin base de datos ni FastAPI? → dominio aislado.
2. ¿Puedo cambiar SQLite por Postgres tocando una sola carpeta? → puertos + infra.
3. ¿Puedo añadir un descuento nuevo sin abrir `servicio.py`? → Strategy.
4. ¿El router tiene más de 20 líneas por endpoint? → hay lógica fuera de sitio.
5. ¿Puedo explicar el flujo de un endpoint nombrando una clase por capa? → sí.

---

## Archivos del módulo

| Archivo | Qué muestra |
|---|---|
| `ejemplo_01_antes.py` | una clase Dios que hace todo (para reconocerla) |
| `ejemplo_02_capas/` | el mismo caso separado en dominio, puertos, servicio, infra y borde |
| `ejercicios.md` | 5 ejercicios que construyen el mini-backend |
| `soluciones/` | referencia + tests |

```powershell
uv run python 07_patrones/ejemplo_01_antes.py
uv run python 07_patrones/ejemplo_02_capas/main.py
uv run pytest 07_patrones
```

> Este módulo es el ensayo general del proyecto final: en `09_proyecto/` verás la misma
> estructura con FastAPI, Pydantic y SQLAlchemy.
