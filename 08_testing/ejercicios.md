# Ejercicios · 08 Testing

El código a probar está en `codigo_a_testear.py`. **No lo modifiques.** Escribe tus tests
en archivos `test_mios.py` y ejecuta:

```powershell
uv run pytest 08_testing -v
```

Consulta `soluciones/test_sol_08.py` solo después de intentarlo. El objetivo no es que
coincida línea por línea, sino que cubra lo mismo.

---

## 1. `es_mayor_de_edad(edad)`

Escribe **un** test con `parametrize` que cubra:

- `0` → `False`
- `17` → `False`
- `18` → `True`
- `19` → `True`
- `65` → `True`
- `100` → `True`

**Criterio:** usa `ids` legibles. No escribas seis funciones casi iguales.

---

## 2. `dividir(a, b)`

| Caso | Resultado |
|---|---|
| `10 / 2` | `5.0` |
| `1 / 4` | `0.25` |
| `-9 / 3` | `-3.0` |
| `0 / 5` | `0.0` |
| `1 / 0` | `ZeroDivisionError("No se puede dividir por cero")` |

**Criterio:** floats con `pytest.approx`; el error se comprueba con `pytest.raises` y
`match`.

---

## 3. `Cuenta`

| Comportamiento | Resultado |
|---|---|
| `depositar(50)` desde 100 | saldo 150 |
| `retirar(40)` desde 100 | saldo 60 |
| `depositar(0)` y `depositar(-1)` | `ValueError("El monto debe ser mayor que cero")` |
| `retirar(0)` y `retirar(-1)` | el mismo `ValueError` |
| `retirar(101)` desde 100 | `ValueError("Saldo insuficiente")` y el saldo **no** cambia |

**Criterio:** usa una fixture `cuenta` para no repetir la construcción. El test del saldo
insuficiente debe comprobar el saldo después del error.

---

## 4. `ServicioProductos`

| Comportamiento | Resultado |
|---|---|
| `crear` dos productos | ids `1` y `2` |
| `listar` al inicio | `[]` |
| `obtener(9)` | `LookupError("Producto no encontrado: 9")` |
| `vender(1, 2)` con stock 5 | devuelve `3` |
| `vender` más que el stock | `ValueError("Stock insuficiente")` y stock intacto |
| `vender(1, 0)` | `ValueError("La cantidad debe ser mayor que cero")` |

**Criterio:** para "stock intacto" no basta con mirar el objeto en memoria: comprueba que
el repositorio **no** recibió un `guardar` después del fallo. Usa un fake que registre
llamadas (mira el ejemplo 02).

---

## 5. API con `TestClient`

| Caso | Esperado |
|---|---|
| `GET /productos` sin datos | `200` y `[]` |
| `POST /productos` válido | `201`, `id` 1, mismo JSON |
| `POST /productos` con `nombre=""` y `precio=-1` | `422` |
| `POST /productos/1/vender?cantidad=2` con stock 5 | `200`, `{"stock": 3}` |
| vender más que el stock | `400`, `detail == "Stock insuficiente"` |
| vender producto inexistente | `404` |
| dos apps distintas | no comparten estado |

**Criterio:** cada test crea su app con `crear_app()`. No uses una variable global de
`TestClient` compartida entre tests.

---

## Autoevaluación

- [ ] Ningún test depende del orden de ejecución
- [ ] Los nombres describen el comportamiento esperado
- [ ] Uso `parametrize` donde hay varios casos del mismo comportamiento
- [ ] Uso una fixture para el recurso común
- [ ] Los tests de error comprueban el estado **después** del error
- [ ] Para el servicio uso un fake que registra llamadas, no un mock de todo
- [ ] Los tests de API comprueban códigos y cuerpos relevantes
- [ ] `uv run pytest 08_testing` está en verde

```powershell
uv run pytest 08_testing -v
```
