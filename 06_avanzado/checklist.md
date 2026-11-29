# Checklist · 06 Avanzado

- [ ] Diseño una jerarquía de excepciones con una base común
- [ ] Guardo datos en la excepción y los uso sin parsear el mensaje
- [ ] Explico qué hace `raise ... from error`
- [ ] Sé por qué no se captura `Exception` sin motivo
- [ ] Traduzco un error de dominio a un código HTTP (al menos conceptualmente)
- [ ] Implemento `__len__`, `__iter__`, `__contains__` y `__getitem__` coherentes
- [ ] Devuelvo `NotImplemented` en operadores incompatibles
- [ ] Escribo un context manager con `__enter__`/`__exit__` y sé qué devuelve `__exit__`
- [ ] Sé qué resuelve `__slots__` y cuándo no usarlo
- [ ] Ejercicio 1 (Inventario) resuelto
- [ ] Ejercicio 2 (Carrito) resuelto
- [ ] Ejercicio 3 (Transacción) resuelto
- [ ] Ejercicio 4 (Dinero) resuelto
- [ ] Ejercicio 5 (Historial) resuelto
- [ ] `uv run pytest 06_avanzado` en verde
