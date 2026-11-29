# Ejercicios · 01 Fundamentos

Resuelve en un archivo propio (`mi_solucion.py`) y luego compara con `soluciones/`.
No mires la solución antes de que tus tests pasen o de haberte atascado de verdad.

En todos: type hints, `__repr__` y nada de `print` dentro de la clase.

---

## 1. Termómetro

Crea `Termometro` que guarde una temperatura en grados Celsius.

| Elemento | Contrato |
|---|---|
| `__init__(celsius: float)` | guarda `self.celsius` |
| `a_fahrenheit() -> float` | `c * 9/5 + 32` |
| `a_kelvin() -> float` | `c + 273.15` |
| `desde_fahrenheit(f) -> Termometro` | classmethod |
| `desde_kelvin(k) -> Termometro` | classmethod |
| `__repr__` | `Termometro(celsius=25.0)` |

**Criterios:** `Termometro(25).a_fahrenheit()` ≈ `77.0`; `Termometro.desde_fahrenheit(32).celsius` ≈ `0.0`.
Usa `pytest.approx` en los tests, no compares floats con `==`.

---

## 2. Producto

Crea `Producto` para la tienda.

| Elemento | Contrato |
|---|---|
| `__init__(nombre, precio, stock=0)` | atributos públicos |
| `valor_inventario() -> float` | `precio * stock` |
| `hay_stock(cantidad: int) -> bool` | `stock >= cantidad` |
| `desde_dict(datos) -> Producto` | classmethod; `stock` opcional (por defecto 0) |
| `__repr__` | `Producto(nombre='Teclado', precio=49.9, stock=3)` |

**Criterios:** `desde_dict({"nombre": "Mouse", "precio": 19.9})` deja `stock == 0`.
`hay_stock(0)` es `True`.

---

## 3. Contador de instancias

Crea `ContadorInstancias` que cuente cuántos objetos se han creado **de esa clase**.

| Elemento | Contrato |
|---|---|
| `_total` | atributo de **clase**, empieza en 0 |
| `__init__()` | incrementa el contador de la clase |
| `total_creados() -> int` | classmethod |
| `reiniciar() -> None` | classmethod, vuelve a 0 (útil en tests) |

**Criterios:** tras crear 3 objetos, `total_creados()` es 3.
**Trampa:** `self._total += 1` crea un atributo de instancia y no actualiza el de clase.
El test comprueba que `"_total" not in instancia.__dict__`.

---

## 4. Rectángulo

| Elemento | Contrato |
|---|---|
| `__init__(base, altura)` | |
| `area() -> float` | `base * altura` |
| `perimetro() -> float` | `2 * (base + altura)` |
| `es_cuadrado() -> bool` | `base == altura` |
| `cuadrado(lado) -> Rectangulo` | classmethod |
| `escalar(factor) -> Rectangulo` | devuelve un **nuevo** rectángulo, no muta |
| `__repr__` | `Rectangulo(base=4.0, altura=3.0)` |

**Criterios:** `Rectangulo(4, 3).area() == 12`; `escalar(2).area() == 48`; el original no cambia.

---

## 5. Cuenta bancaria

| Elemento | Contrato |
|---|---|
| `__init__(titular, saldo=0.0)` | |
| `depositar(monto) -> float` | suma y devuelve el saldo nuevo |
| `retirar(monto) -> float` | resta y devuelve el saldo nuevo |
| `es_monto_valido(monto) -> bool` | staticmethod: `monto > 0` |
| `__repr__` | `CuentaBancaria(titular='Ana', saldo=100.0)` |

**Reglas:**
- `depositar` con monto inválido lanza `ValueError("El monto debe ser mayor que cero")`.
- `retirar` con monto inválido lanza el mismo `ValueError`.
- `retirar` más que el saldo lanza `ValueError("Saldo insuficiente")` y **no** modifica el saldo.

**Criterios:** tras una excepción, `cuenta.saldo` conserva el valor anterior.

---

## Cómo comprobar tu solución

```powershell
uv run pytest 01_fundamentos
```

Los tests de `soluciones/` importan `sol_01`. Si quieres probar **tu** archivo, copia los
tests y cambia el import, o implementa las clases en `soluciones/sol_01.py`.
