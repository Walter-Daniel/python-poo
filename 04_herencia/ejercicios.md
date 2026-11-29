# Ejercicios · 04 Herencia y composición

En todos los ejercicios: usa `super().__init__()`, no repitas lógica de la base y
documenta en un comentario **por qué** elegiste herencia o composición.

---

## 1. Nómina con polimorfismo

```python
class Empleado:
    def __init__(self, nombre: str, salario_base: float) -> None: ...
    def calcular_pago(self) -> float: ...
```

| Clase | Constructor | `calcular_pago()` |
|---|---|---|
| `Empleado` | `(nombre, salario_base)` | `salario_base` |
| `EmpleadoFijo` | `(nombre, salario_mensual)` | `salario_mensual` |
| `EmpleadoPorHora` | `(nombre, tarifa_hora, horas)` | `tarifa_hora * horas` |
| `EmpleadoComision` | `(nombre, salario_base, ventas, porcentaje)` | `salario_base + ventas * porcentaje / 100` |

Además, `calcular_nomina(empleados: list[Empleado]) -> float` suma todos los pagos y
redondea a 2 decimales.

**Criterios:** `calcular_nomina` no usa `isinstance`; funciona con cualquier subclase
futura. `EmpleadoPorHora` guarda `tarifa_hora` y llama a `super().__init__(nombre,
tarifa_hora)`. `EmpleadoComision` hereda de `Empleado`.

---

## 2. Rectángulo y cuadrado sin violar LSP

```python
class Rectangulo:
    def __init__(self, base: float, altura: float) -> None: ...
```

| Elemento | Contrato |
|---|---|
| `base`, `altura` | properties de **solo lectura** |
| `area` | property |
| `perimetro` | property |
| `es_cuadrado` | property `bool` |
| `con_dimensiones(base, altura)` | devuelve un **nuevo** rectángulo |

```python
class Cuadrado(Rectangulo):
    def __init__(self, lado: float) -> None: ...
```

**Requisitos:**
- `Cuadrado` llama a `super().__init__(lado, lado)`.
- No existe ningún setter: nadie puede romper la relación base/altura después de crear.
- `con_dimensiones` en un cuadrado devuelve un `Rectangulo`, no un cuadrado inválido.

**Criterios:** `Rectangulo(4, 3).area == 12`; `Cuadrado(2).area == 4`;
`isinstance(Cuadrado(2), Rectangulo)` es `True`; `rect.con_dimensiones(5, 5)` no muta el
original; asignar `cuadrado.base = 10` lanza `AttributeError`.

> Explica en un comentario por qué el diseño clásico con setters viola LSP.

---

## 3. Mixins de timestamp y etiquetas

| Mixin | Aporta |
|---|---|
| `ConTimestamp` | `creado_en: datetime` en UTC al construir |
| `ConEtiquetas` | `_etiquetas`, property `etiquetas` (tupla), `agregar_etiqueta()` |

```python
class Producto(ConTimestamp, ConEtiquetas):
    def __init__(self, nombre: str) -> None: ...
```

**Reglas de `agregar_etiqueta`:**
- aplica `strip().lower()`
- vacía o solo espacios → `ValueError("La etiqueta no puede estar vacía")`
- `etiquetas` devuelve una tupla (no se puede mutar desde fuera)

**Criterios:** `Producto("Teclado")` tiene `creado_en` y `etiquetas == ()`;
`Producto.__mro__[:3] == (Producto, ConTimestamp, ConEtiquetas)`; ambos mixins usan
`super().__init__(**kwargs)`.

---

## 4. Notificaciones por composición

```python
class ServicioPedidos:
    def __init__(self, notificador: NotificadorConsola) -> None: ...
    def confirmar(self, pedido_id: int, destino: str) -> str: ...
    def cancelar(self, pedido_id: int, destino: str) -> str: ...
```

`NotificadorConsola` guarda lo enviado en `enviados: list[tuple[str, str]]` y devuelve
`f"CONSOLA -> {destino}: {mensaje}"`.

| Caso | Mensaje |
|---|---|
| confirmar | `f"Pedido {pedido_id} confirmado"` |
| cancelar | `f"Pedido {pedido_id} cancelado"` |

**Criterios:** el servicio **no** usa `isinstance` ni conoce canales concretos; se le
puede inyectar cualquier objeto con `enviar(destino, mensaje)`, incluido un fake de test
que no hereda de nada.

---

## 5. Refactoriza esta jerarquía que viola LSP

Código de partida (malo):

```python
class Ave:
    def volar(self) -> str:
        return "volando"


class Pinguino(Ave):
    def volar(self) -> str:
        raise NotImplementedError("Los pingüinos no vuelan")
```

Rediseña para que ningún objeto prometa algo que no puede cumplir. API objetivo:

```python
class Animal:
    def __init__(self, nombre: str) -> None: ...
    def sonido(self) -> str: ...
    def desplazarse(self) -> str: ...

class Perro(Animal):   # sonido "guau",  desplazarse "corre"
class Pajaro(Animal):  # sonido "pío",   desplazarse "vuela"
class Pez(Animal):     # sonido "blub",  desplazarse "nada"

def describir(animales: list[Animal]) -> list[str]:
    ...
```

`describir` devuelve `f"{nombre}: {sonido} y {desplazarse}"` por cada animal.

**Criterios:** no existe `volar()` en la base; `describir` no usa `isinstance`;
`Animal("Genérico")` responde con `"..."` y `"se mueve"` sin lanzar excepciones.

---

```powershell
uv run pytest 04_herencia
```
