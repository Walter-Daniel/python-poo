# 09 · Proyecto: API de gestión de pedidos

El proyecto integra todo el curso. Es una API real con capas, reglas de negocio,
persistencia, inyección de dependencias y tests. Úsala como plantilla para tu práctica.

---

## 1. Qué hace

- Catálogo de productos con precio (`Dinero`), stock y reposición.
- Pedidos con líneas que congelan el precio al agregarlas.
- Descuento por volumen (10 % desde 100 EUR) aplicado con Strategy.
- Confirmación con validación **total** del stock antes de descontar.
- Estados: `borrador → confirmado → enviado → entregado`, con cancelación desde
  `borrador` y `confirmado`.
- Cancelar un pedido confirmado devuelve el stock.
- Errores de dominio traducidos a HTTP en un único lugar.

---

## 2. Arquitectura

```
09_proyecto/
  src/tienda/
    domain/                 ← reglas puras (sin FastAPI, sin SQLAlchemy)
      dinero.py             value object inmutable (Decimal)
      producto.py           entidad con stock
      pedido.py             entidad + LineaPedido + transiciones
      estado_pedido.py      StrEnum y tabla de transiciones
      descuentos.py         Strategy (sin descuento, %, volumen)
      excepciones.py        jerarquía de errores de negocio
    application/            ← casos de uso
      puertos.py            Protocol: repositorios y notificador
      servicio_productos.py
      servicio_pedidos.py
    infrastructure/         ← detalles
      db.py                 engine, sesión, crear_tablas()
      modelos_orm.py        tablas SQLAlchemy
      mapeo.py              ORM ↔ dominio (explícito)
      repos_sql.py          implementación SQL de los puertos
      repos_memoria.py      implementación en memoria (tests)
    api/                    ← HTTP
      main.py               crear_app()
      dependencias.py       composition root + Depends
      schemas.py            DTO de entrada/salida (Pydantic)
      errores.py            ErrorDeDominio → código HTTP
      routers/              productos.py, pedidos.py
  tests/
  seed.py
```

**Regla de dependencia:** `api → application → domain` y `infrastructure → application`.
`domain` no importa nada del proyecto salvo sus propios módulos. Si abres
`domain/dinero.py` y ves `fastapi`, el diseño está roto.

---

## 3. Cómo ejecutarlo

```powershell
uv sync

# Datos de ejemplo (crea tienda.db en la raíz)
uv run python 09_proyecto/seed.py

# API con recarga automática
uv run uvicorn tienda.api.main:app --reload --app-dir 09_proyecto/src
```

- Swagger: <http://127.0.0.1:8000/docs>
- Salud: <http://127.0.0.1:8000/salud>

Configura otra base con la variable de entorno:

```powershell
$env:TIENDA_DB_URL = "sqlite:///./mi_tienda.db"
```

---

## 4. Endpoints

| Método | Ruta | Descripción | Éxito |
|---|---|---|---|
| GET | `/salud` | estado del servicio | 200 |
| GET | `/productos` | listar catálogo | 200 |
| POST | `/productos` | crear producto | 201 |
| GET | `/productos/{id}` | obtener producto | 200 |
| POST | `/productos/{id}/reponer` | sumar stock | 200 |
| GET | `/pedidos` | listar pedidos | 200 |
| POST | `/pedidos` | crear pedido | 201 |
| GET | `/pedidos/{id}` | obtener pedido | 200 |
| POST | `/pedidos/{id}/lineas` | agregar producto | 200 |
| DELETE | `/pedidos/{id}/lineas/{producto_id}` | quitar línea | 200 |
| GET | `/pedidos/{id}/total` | total con descuento | 200 |
| POST | `/pedidos/{id}/confirmar` | confirmar y descontar stock | 200 |
| POST | `/pedidos/{id}/enviar` | marcar enviado | 200 |
| POST | `/pedidos/{id}/entregar` | marcar entregado | 200 |
| POST | `/pedidos/{id}/cancelar` | cancelar (devuelve stock) | 200 |

**Errores:**

| Situación | Código | `tipo` |
|---|---|---|
| producto o pedido inexistente | 404 | `ProductoNoEncontrado` / `PedidoNoEncontrado` |
| línea inexistente en el pedido | 404 | `LineaNoEncontrada` |
| stock insuficiente | 409 | `StockInsuficiente` |
| transición inválida | 409 | `TransicionInvalida` |
| pedido vacío | 400 | `PedidoVacio` |
| cantidad inválida | 400 | `CantidadInvalida` |
| dato de dominio inválido (cliente en blanco) | 400 | `DatosInvalidos` |
| body inválido | 422 | validación de Pydantic |

Formato de error:

```json
{"detail": "Stock insuficiente para el producto 3: disponible 1, solicitado 2",
 "tipo": "StockInsuficiente"}
```

---

## 5. Flujo de ejemplo

```http
POST /productos            {"nombre": "Teclado", "precio": "49.90", "stock": 5}
POST /pedidos              {"cliente": "ana@correo.com"}
POST /pedidos/1/lineas     {"producto_id": 1, "cantidad": 3}
GET  /pedidos/1/total      →  {"cantidad": "134.73", "moneda": "EUR"}
POST /pedidos/1/confirmar  →  estado "confirmado", stock del producto baja a 2
POST /pedidos/1/enviar     →  estado "enviado"
POST /pedidos/1/entregar   →  estado "entregado"
```

Detalle del descuento: 3 × 49.90 = 149.70 de subtotal; 10 % por volumen → 134.73.
`subtotal` y `total` aparecen separados en la respuesta para que se vea la diferencia.

El archivo `peticiones.http` contiene todas las llamadas listas para VS Code (REST Client)
o JetBrains HTTP Client.

---

## 6. Decisiones de diseño

| Decisión | Por qué |
|---|---|
| `Dinero` con `Decimal` y `frozen=True` | nada de floats; inmutable y hashable |
| Precio en **centavos** en la base | evita decimales flotantes en SQLite; el mapeo convierte |
| `LineaPedido` congela el precio | un cambio de precio no altera pedidos existentes |
| Confirmar valida transición y stock antes de mutar | evita descontar dos veces y no deja pedidos a medio confirmar |
| Cancelar restaura stock solo si estaba confirmado | el stock se descuenta al confirmar, no al agregar |
| `Protocol` para puertos | el dominio no depende de SQLAlchemy |
| Repositorios hacen `commit` por operación | simplificación didáctica; en producción, Unit of Work |
| Errores mapeados en `api/errores.py` | un solo lugar; el dominio no conoce HTTP |
| DTOs separados del ORM | no se filtra el esquema ni se acopla la API |
| `crear_app()` factory | tests con base aislada y `dependency_overrides` |

**Limitaciones conocidas (y cómo seguirlas):**

1. Sin Unit of Work: confirmar un pedido con varios productos hace varios commits.
   Si el segundo falla, el primero queda aplicado. La validación previa reduce el riesgo.
2. Sin autenticación ni permisos.
3. Sin paginación.
4. Sin migraciones (Alembic); las tablas se crean con `create_all`.
5. El `NotificadorConsola` solo registra en memoria.

---

## 7. Tests

```powershell
uv run pytest 09_proyecto -v
```

| Archivo | Qué cubre |
|---|---|
| `test_dinero.py` | value object: redondeo, moneda, aritmética, hash |
| `test_pedido.py` | líneas, acumulación, totales, transiciones |
| `test_servicio_pedidos.py` | casos de uso con repos en memoria y fake notifier |
| `test_repos_sql.py` | mapeo ORM ↔ dominio y persistencia real en SQLite |
| `test_api_productos.py` | CRUD, validación, 404 |
| `test_api_pedidos.py` | flujo completo, descuento, stock, 409/400/404 |

Los tests de API usan `dependency_overrides` para inyectar una base SQLite en memoria por
test. Ningún test toca `tienda.db`.

---

## 8. Extensiones para tu práctica

Ordenadas por dificultad. Cada una debería poder hacerse **sin romper** los tests actuales.

1. **Búsqueda y paginación** de productos (`?q=teclado&pagina=1&tamano=10`) con un
   `Pagina[Producto]` (módulo 05).
2. **Cupones**: un `Descuento` más que lea un código; validar vigencia y un solo uso.
   (Strategy + dominio, sin tocar el servicio.)
3. **Costo de envío** por peso y destino, con Strategy. Agregar `peso` a `Producto`.
4. **Historial de estados**: tabla `eventos_pedido` y endpoint `GET /pedidos/{id}/eventos`.
5. **Unit of Work**: una clase que agrupe la sesión y haga `commit`/`rollback` una vez por
   caso de uso.
6. **Autenticación** con API key en un header y un `Depends` que la valide.
7. **Manejo de idempotencia** en `POST /pedidos` con una clave de idempotencia.
8. **Dockerfile + docker-compose** con Postgres y migraciones Alembic.
9. **CI** con GitHub Actions: `ruff`, `mypy`, `pytest` en cada push.

Antes de empezar una extensión, escribe el test que falla. Después implementa. Es la forma
más rápida de no romper lo que ya funciona.

---

## 9. Defensa del diseño (para el oral)

Preguntas que deberías poder responder:

1. ¿Por qué `Dinero` es un value object y `Producto` una entidad?
2. ¿Por qué el servicio no valida el stock dentro de un `if` de negocio, sino que llama a
   `pedido.confirmar()` / `producto.descontar()`?
3. ¿Qué pasaría si mañana cambias SQLite por PostgreSQL? ¿Qué archivos tocas?
4. ¿Por qué la API no devuelve `PedidoORM`?
5. ¿Dónde se traduce `StockInsuficiente` a 409 y por qué ahí?
6. ¿Qué ventaja tiene `RepositorioPedidos` como `Protocol` para los tests?
7. ¿Qué riesgo tiene el `commit` por operación y cómo lo resolverías?
8. ¿Por qué la cancelación necesita mirar el estado previo?
