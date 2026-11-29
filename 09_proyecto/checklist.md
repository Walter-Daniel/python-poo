# Checklist · 09 Proyecto

## Comprensión

- [ ] Explico el flujo `POST /pedidos/{id}/confirmar` nombrando una clase por capa
- [ ] Sé qué archivos tocaría para cambiar SQLite por PostgreSQL
- [ ] Explico por qué el dominio no importa FastAPI ni SQLAlchemy
- [ ] Justifico `Dinero` como value object inmutable con `Decimal`
- [ ] Explico por qué `LineaPedido` congela el precio
- [ ] Sé por qué confirmar valida todo el stock antes de descontar
- [ ] Explico la diferencia entre `subtotal` y `total`
- [ ] Sé qué hace `dependency_overrides` en los tests de API
- [ ] Identifico la limitación del `commit` por operación y cómo la resolvería
- [ ] Puedo defender el uso de `Protocol` para los repositorios

## Verificación técnica

- [ ] `uv run pytest` pasa completo
- [ ] `uv run pytest 09_proyecto -v` muestra todos los tests del proyecto
- [ ] `uv run ruff check .` sin errores
- [ ] `uv run mypy` sin errores
- [ ] `uv run python 09_proyecto/seed.py` carga datos
- [ ] `uv run uvicorn tienda.api.main:app --reload --app-dir 09_proyecto/src` levanta
- [ ] `/docs` muestra todos los endpoints
- [ ] Probé el flujo completo con `peticiones.http` o Swagger
- [ ] Un pedido confirmado descuenta stock
- [ ] Cancelar un pedido confirmado devuelve el stock
- [ ] Confirmar sin stock devuelve 409 y no modifica nada

## Extensiones (elige al menos una)

- [ ] Paginación de productos
- [ ] Cupones con Strategy
- [ ] Costo de envío por peso
- [ ] Historial de estados del pedido
- [ ] Unit of Work
- [ ] Autenticación por API key
- [ ] Dockerfile
- [ ] CI con ruff + mypy + pytest
