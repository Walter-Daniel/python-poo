# Ejercicios · 02 Encapsulamiento

Regla del módulo: **el objeto nunca debe poder quedar inválido**. Todos los atributos
con reglas van detrás de una `@property`; los métodos que mutan validan antes de tocar
el estado.

---

## 1. Producto con reglas

| Elemento | Contrato |
|---|---|
| `__init__(nombre, precio, stock=0)` | asigna a las properties, no a `_precio`/`_stock` |
| `precio` | property con setter: debe ser `> 0` |
| `stock` | property con setter: debe ser `>= 0` |
| `vender(cantidad) -> int` | descuenta y devuelve el stock nuevo |
| `reponer(cantidad) -> int` | suma y devuelve el stock nuevo |
| `valor_inventario` | property: `precio * stock` |
| `__repr__` | `Producto(nombre='Teclado', precio=10.0, stock=3)` |

**Errores exactos:**
- precio inválido → `ValueError("El precio debe ser mayor que cero")`
- stock negativo → `ValueError("El stock no puede ser negativo")`
- `vender` más que el stock → `ValueError("Stock insuficiente")`
- cantidad `<= 0` en `vender`/`reponer` → `ValueError("La cantidad debe ser mayor que cero")`

**Criterios:** si `vender` falla, el stock no cambia. `vender(0)` falla.

---

## 2. Rango

| Elemento | Contrato |
|---|---|
| `__init__(inicio, fin)` | `inicio <= fin` |
| `inicio`, `fin` | properties de **solo lectura** |
| `longitud` | property: `fin - inicio` |
| `contiene(valor) -> bool` | `inicio <= valor <= fin` |
| `__repr__` | `Rango(inicio=1, fin=5)` |

**Error:** `ValueError("El inicio no puede ser mayor que el fin")`.

**Criterios:** `Rango(1, 5).longitud == 4`; `contiene(1)` y `contiene(5)` son `True`;
asignar `rango.inicio = 0` lanza `AttributeError`.

---

## 3. Contraseña

| Elemento | Contrato |
|---|---|
| `__init__(valor)` | valida al asignar |
| `valor` | property **sin getter** (no se puede leer) con setter validador |
| `verificar(candidato) -> bool` | compara con la contraseña guardada |
| `__repr__` | `Password(********)` |

**Reglas, en este orden:**
1. menos de 8 caracteres → `ValueError("La contraseña debe tener al menos 8 caracteres")`
2. sin ningún dígito → `ValueError("La contraseña debe contener al menos un número")`
3. sin ninguna mayúscula → `ValueError("La contraseña debe contener al menos una mayúscula")`

**Criterios:** `Password("Abcdef12")` es válido. Leer `password.valor` lanza
`AttributeError`. El `repr` nunca revela la contraseña.

---

## 4. Carrito

| Elemento | Contrato |
|---|---|
| `__init__()` | carrito vacío |
| `agregar(nombre, precio) -> None` | precio `> 0` |
| `quitar(nombre) -> None` | elimina la primera coincidencia |
| `items` | property que devuelve una **tupla** de `(nombre, precio)` |
| `total` | property, suma redondeada a 2 decimales |
| `esta_vacio` | property |
| `cantidad_items` | property |

**Errores:**
- precio inválido → `ValueError("El precio debe ser mayor que cero")`
- nombre inexistente → `ValueError("'Monitor' no está en el carrito")`

**Criterios:** `carrito.items.append(...)` lanza `AttributeError`; `total` con teclado
49.9 y mouse 19.9 es `69.8`.

---

## 5. Cuenta con historial

| Elemento | Contrato |
|---|---|
| `__init__(titular, saldo=0.0)` | saldo inicial `>= 0` |
| `saldo` | property de solo lectura |
| `historial` | property que devuelve una tupla de `(tipo, monto)` |
| `depositar(monto) -> None` | registra `("deposito", monto)` |
| `retirar(monto) -> None` | registra `("retiro", monto)` |
| `transferir(destino, monto) -> None` | retira de esta cuenta y deposita en `destino` |
| `__repr__` | `Cuenta(titular='Ana', saldo=100.0)` |

**Errores:**
- saldo inicial negativo → `ValueError("El saldo inicial no puede ser negativo")`
- monto `<= 0` → `ValueError("El monto debe ser mayor que cero")`
- retiro mayor al saldo → `ValueError("Saldo insuficiente")`
- transferencia mayor al saldo → `ValueError("Saldo insuficiente")` y **ninguna** de las
  dos cuentas cambia.

**Criterios:** el `historial` inicial es `(("saldo_inicial", 100.0),)`. Tras depositar
50 y retirar 30, es `(("saldo_inicial", 100.0), ("deposito", 50.0), ("retiro", 30.0))`.

> Nota: en un backend real una transferencia necesitaría una transacción de base de
> datos. Aquí el orden `retirar` → `depositar` funciona porque `depositar` no puede
> fallar con un monto ya validado.

---

```powershell
uv run pytest 02_encapsulamiento
```
