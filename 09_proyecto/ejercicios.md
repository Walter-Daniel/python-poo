# Ejercicios · 09 Proyecto

Tres niveles. No pases al siguiente hasta que el anterior esté en verde.

---

## Nivel 1 · Leer y romper (1-2 horas)

1. Ejecuta `uv run python 09_proyecto/seed.py` y levanta la API.
2. Prueba el flujo completo en `/docs`: crear pedido, agregar 3 teclados, ver el total,
   confirmar, enviar, entregar.
3. Comprueba en `GET /productos` que el stock bajó. Luego crea otro pedido, confírmalo y
   cancélalo: el stock debe volver.
4. Fuerza un 409: pide más unidades de las que hay. Explica qué pasa con el stock de los
   demás productos del pedido.
5. Fuerza un 422: manda `cantidad: 0` y `precio: -5`. ¿Quién valida, Pydantic o el
   dominio?
6. Abre `tienda.db` con cualquier visor SQLite y mira las tablas. ¿Dónde está el dinero?
   ¿Por qué en centavos?
7. Cambia el descuento de `dependencias.py` a 20 % desde 50 EUR **sin tocar** el dominio.
   Verifica con un test existente que ahora falla y explica por qué.

**Entregable:** un párrafo por punto, con la evidencia (código de estado, JSON, captura).

---

## Nivel 2 · Extensiones guiadas (una o dos)

Elige **una** y hazla con tests. No vale tocar el dominio para acomodar la API.

### A. Paginación de productos

- `GET /productos?pagina=1&tamano=5`
- Devuelve `items`, `total`, `pagina`, `pagina_tamano`, `hay_siguiente`.
- Reutiliza el `Pagina[T]` del módulo 05.
- Tests: página vacía, última página, `tamano` inválido.

### B. Cupones

- `POST /pedidos/{id}/cupon` con `{"codigo": "VERANO10"}`.
- `DescuentoPorCupon` implementa `Descuento`; valida vigencia y un solo uso por pedido.
- El pedido debe recordar el cupón aplicado (nuevo campo o tabla).
- Tests: cupón válido, vencido, repetido, inexistente (404/409).

### C. Costo de envío

- Agrega `peso_gramos` a `Producto`.
- `CostoEnvio` como Strategy: gratis desde 100 EUR, si no 4.95 + 0.50 por kg.
- El total del pedido pasa a incluir envío.
- Tests: borde en 100, pedido pesado, pedido vacío.

### D. Historial de estados

- Tabla `eventos_pedido(id, pedido_id, estado_anterior, estado_nuevo, creado_en)`.
- Cada transición del servicio registra un evento.
- `GET /pedidos/{id}/eventos` devuelve la línea de tiempo.
- Tests: flujo completo, cancelación, transición inválida no registra nada.

### E. Unit of Work

- `UnidadDeTrabajo` con `commit()` y `rollback()`.
- Los repositorios dejan de hacer `commit`; el servicio decide.
- `confirmar` debe ser atómico: si falla el segundo producto, no se descuenta el primero.
- Tests: forzar un fallo a mitad y comprobar que el stock no cambió.

---

## Nivel 3 · Defensa y refactor

1. **Refactor de descuentos:** hoy `DESCUENTO` es global en `dependencias.py`. Hazlo
   configurable por variable de entorno sin que el dominio sepa de entorno.
2. **Sustituye SQLite por PostgreSQL** en una rama. Enumera los archivos tocados. Si son
   más de tres, justifica por qué.
3. **Elimina `NotificadorConsola`** y crea un `NotificadorEmail` que use un cliente HTTP
   falso. El servicio no debe cambiar.
4. **Endurece mypy**: activa `disallow_untyped_defs` y corrige lo que aparezca.
5. **Escribe el diagrama de capas** (Mermaid o dibujo) y marca con flechas qué importa a
   qué. Verifica cada flecha contra el código.

---

## Rúbrica de autoevaluación (100 puntos)

| Criterio | Puntos | Cómo se comprueba |
|---|---|---|
| Dominio aislado (sin FastAPI/SQLAlchemy) | 15 | `grep` de imports en `domain/` |
| Reglas de negocio en el dominio, no en el router | 15 | leer routers y servicio |
| Dinero con `Decimal`, sin floats | 10 | `grep float` en dominio |
| Repositorios detrás de `Protocol` | 10 | `puertos.py` + implementaciones |
| Errores de dominio mapeados en un solo lugar | 10 | `api/errores.py` |
| Confirmación atómica (valida antes de mutar) | 10 | test de stock insuficiente |
| DTOs separados del ORM | 5 | `schemas.py` |
| Tests por capa | 15 | dominio, servicio con fakes, API |
| `ruff`, `mypy` y `pytest` en verde | 10 | comandos |

**Menos de 60:** vuelve a los módulos 05 y 07 antes de seguir.
**90 o más:** estás listo para defenderla. Prepara las preguntas del README.
