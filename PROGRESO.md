# Progreso

Marca una casilla solo cuando puedas **explicarlo en voz alta sin mirar** y hayas hecho
los ejercicios. Los tests de `soluciones/` son tu red de seguridad, no tu meta.

## 00 · Setup

- [ ] `uv sync` funciona y `.venv` existe
- [ ] Sé qué hace `uv run` y por qué no hay que activar el venv a mano
- [ ] `uv run pytest`, `uv run ruff check .` y `uv run mypy` corren
- [ ] Entiendo la estructura `src/` y por qué el código no va en la raíz

## 01 · Fundamentos

- [ ] Distingo clase, instancia y objeto con un ejemplo propio
- [ ] Sé por qué `__init__` no es el constructor y qué hace `__new__`
- [ ] Explico el bug del atributo de clase mutable
- [ ] Sé cuándo usar `@classmethod`, `@staticmethod` o función libre
- [ ] Escribo un `__repr__` útil para depurar
- [ ] Ejercicios 1-5 resueltos

## 02 · Encapsulamiento

- [ ] Explico `_` vs `__` y por qué `__` no es seguridad
- [ ] Escribo una `@property` calculada y otra con setter validador
- [ ] Defino el invariante de una clase y lo hago cumplir en todos los caminos
- [ ] No expongo listas internas mutables
- [ ] Reconozco el antipatrón getter/setter trivial
- [ ] Ejercicios 1-5 resueltos

## 03 · Identidad y valor

- [ ] Explico la diferencia entre entidad y value object con `Producto` y `Dinero`
- [ ] Sé por qué `__eq__` y `__hash__` van juntos
- [ ] Uso `@dataclass(frozen=True, slots=True)` con criterio
- [ ] Uso `field(default_factory=...)` en vez de un mutable por defecto
- [ ] Modelo estados con `Enum` y transiciones válidas
- [ ] Ejercicios 1-5 resueltos

## 04 · Herencia

- [ ] Explico `super()` y el MRO de un diamante
- [ ] Sé cuándo un mixin es apropiado y cuándo no
- [ ] Detecto una violación de LSP y la corrijo
- [ ] Reescribo una jerarquía mala usando composición
- [ ] Ejercicios 1-5 resueltos

## 05 · Polimorfismo

- [ ] Distingo duck typing, `ABC` y `Protocol`
- [ ] Elijo entre `ABC` y `Protocol` con un criterio, no por gusto
- [ ] Inyecto dependencias por constructor y las sustituyo en un test
- [ ] Implemento Strategy sin `if/elif`
- [ ] Ejercicios 1-5 resueltos

## 06 · Avanzado

- [ ] Diseño una jerarquía de excepciones de dominio
- [ ] Uso `raise ... from e` y sé cuándo no capturar
- [ ] Implemento `__len__`, `__iter__` y `__contains__` coherentes
- [ ] Escribo un context manager con `__enter__`/`__exit__`
- [ ] Sé qué problema resuelve `__slots__`
- [ ] Ejercicios 1-5 resueltos

## 07 · Patrones y arquitectura

- [ ] Dibujo las cuatro capas y sé qué puede importar cada una
- [ ] Implemento un repositorio detrás de un `Protocol`
- [ ] Distingo servicio de aplicación vs lógica de dominio
- [ ] Aplico Strategy para descuentos sin tocar el servicio
- [ ] Identifico al menos 5 antipatrones en código ajeno
- [ ] Ejercicios 1-5 resueltos

## 08 · Testing

- [ ] Escribo tests con `parametrize` y nombres que describen el comportamiento
- [ ] Uso fixtures y `conftest.py`
- [ ] Prefiero un fake a un mock para repositorios
- [ ] Testeo dominio, servicio y endpoint en la capa correcta
- [ ] Ejercicios 1-5 resueltos

## 09 · Proyecto

- [ ] El dominio no importa FastAPI ni SQLAlchemy
- [ ] Los repositorios implementan los puertos y son intercambiables
- [ ] El servicio orquesta sin contener reglas de negocio
- [ ] Los errores de dominio se traducen a códigos HTTP en un solo lugar
- [ ] Los tests cubren dominio, servicio con fakes y API
- [ ] `uv run pytest`, `uv run ruff check .` y `uv run mypy` en verde
- [ ] Puedo explicar el flujo `POST /pedidos/{id}/confirmar` de punta a punta

## Repaso final

- [ ] Escribo de memoria la diferencia entre `ABC` y `Protocol`
- [ ] Justifico por qué `Dinero` es `frozen`
- [ ] Explico por qué el router no debe contener reglas de negocio
- [ ] Puedo refactorizar una clase Dios en 4 archivos sin ayuda
