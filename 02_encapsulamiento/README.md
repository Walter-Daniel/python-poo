# 02 · Encapsulamiento e invariantes

**Objetivo:** que un objeto nunca pueda quedar en un estado inválido. Aprenderás a
proteger el estado con `@property` y a distinguir encapsulamiento real de la imitación
de Java en Python.

---

## 1. En Python no hay `private`

| Forma | Qué hace | ¿Protege? |
|---|---|---|
| `nombre` | atributo público | no |
| `_nombre` | convención: "no lo toques desde fuera" | no, es un acuerdo |
| `__nombre` | *name mangling*: se renombra a `_Clase__nombre` | no, solo dificulta |

```python
class Cuenta:
    def __init__(self) -> None:
        self._saldo = 0
        self.__pin = "1234"


cuenta = Cuenta()
print(cuenta._saldo)  # 0  (funciona; es un acuerdo, no una barrera)
print(cuenta._Cuenta__pin)  # 1234 (el "privado" está a la vista)
```

**Por qué existe `__`:** evitar colisiones accidentales en jerarquías de herencia. No es
seguridad, no es encapsulamiento y no debes usarlo para esconder secretos.

**Entonces, ¿qué es encapsular en Python?** No es esconder atributos: es **garantizar
que el estado siempre sea válido**, sin importar cómo se use el objeto. Para eso sirven
`@property`, métodos que mutan con reglas y no exponer estructuras mutables.

---

## 2. `@property`

### Getter: atributo calculado o de solo lectura

```python
class Circulo:
    def __init__(self, radio: float) -> None:
        self.radio = radio

    @property
    def area(self) -> float:
        return 3.1416 * self.radio**2
```

```python
c = Circulo(2)
print(c.area)  # se usa como atributo, sin paréntesis
c.area = 10  # AttributeError: no hay setter (solo lectura)
```

**Ventaja:** si mañana `area` deja de ser una fórmula y pasa a ser un valor guardado,
el código cliente no cambia. Es una decisión de diseño reversible.

### Setter: validar en el único punto de entrada

```python
class Circulo:
    def __init__(self, radio: float) -> None:
        self.radio = radio  # pasa por el setter

    @property
    def radio(self) -> float:
        return self._radio

    @radio.setter
    def radio(self, valor: float) -> None:
        if valor <= 0:
            raise ValueError("El radio debe ser mayor que cero")
        self._radio = valor
```

Claves:
- El atributo real es `_radio`; el público es la property.
- `__init__` asigna a `self.radio` para **no duplicar la validación**.
- El setter es el único camino de escritura: no hay forma de saltárselo.

### Cuándo NO usar property

```python
# Ruido sin valor: esto es un atributo con pasos extra
class Producto:
    def __init__(self, precio: float) -> None:
        self._precio = precio

    def get_precio(self) -> float:
        return self._precio

    def set_precio(self, v: float) -> None:
        self._precio = v
```

En Python se usa `producto.precio` y punto. La property aparece **solo** cuando hay una
regla: validar, calcular, registrar, convertir o proteger.

---

## 3. Invariantes

Un **invariante** es una condición que se cumple en todo momento para un objeto válido.

| Clase | Invariante |
|---|---|
| `Producto` | `precio > 0`, `stock >= 0` |
| `Cuenta` | `saldo >= 0` |
| `Rango` | `inicio <= fin` |
| `Pedido` confirmado | no se puede modificar |
| `Dinero` | siempre tiene moneda válida y dos decimales |

**Cómo se mantiene un invariante:**

1. Se valida en `__init__`.
2. Se valida en **todos** los métodos que mutan.
3. No se expone ninguna vía alternativa para mutar (atributos públicos, listas internas).

```python
class Cuenta:
    def __init__(self, saldo: float = 0) -> None:
        if saldo < 0:
            raise ValueError("El saldo inicial no puede ser negativo")
        self._saldo = saldo

    @property
    def saldo(self) -> float:
        return self._saldo

    def retirar(self, monto: float) -> None:
        if monto <= 0:
            raise ValueError("El monto debe ser mayor que cero")
        if monto > self._saldo:
            raise ValueError("Saldo insuficiente")
        self._saldo -= monto  # la única escritura pasa por aquí
```

Si `saldo` tuviera setter público, cualquiera podría hacer `cuenta.saldo = -100` y el
invariante se rompe. Por eso aquí es **solo lectura**.

### Fail fast

Valida al entrar, no al salir. Un objeto inválido debe fallar en el momento en que se
intenta crear o mutar, con un mensaje que diga qué regla se rompió. Un `ValueError`
temprano es infinitamente más barato que un cálculo mal hecho tres capas después.

---

## 4. No filtres tu estado interno

```python
class Carrito:
    def __init__(self) -> None:
        self._items: list[str] = []

    @property
    def items(self) -> list[str]:
        return self._items  # MAL: el cliente puede mutar la lista
```

```python
carrito.items.append("gratis")  # se saltó todas las reglas
```

**Arreglo:** devolver una copia inmutable y ofrecer métodos para mutar.

```python
@property
def items(self) -> tuple[str, ...]:
    return tuple(self._items)


def agregar(self, item: str) -> None:
    self._items.append(item)
```

`tuple` no se puede modificar, así que el cliente puede leer pero no romper el invariante.
Si necesitas devolver una lista, devuelve `list(self._items)` (una copia).

---

## 5. Errores típicos

- Getter y setter triviales para todo (Java en Python).
- Setter que asigna sin validar: da la ilusión de encapsulamiento.
- Property de solo lectura para el saldo pero atributo público `_saldo` que igual se puede
  tocar: en Python no hay barrera, pero la convención y la revisión de código importan.
- Devolver la lista interna y quedarse tranquilo.
- Validar en el setter pero no en `__init__` (o al revés).
- Lanzar `Exception` genérica en vez de `ValueError`.
- Poner lógica de negocio pesada en el setter (consultar la base, mandar emails).

---

## Archivos del módulo

| Archivo | Qué muestra |
|---|---|
| `ejemplo_01_property.py` | property calculada, setter validador, solo lectura |
| `ejemplo_02_invariantes.py` | cuenta con saldo protegido y carrito sin fugas |
| `ejercicios.md` | 5 ejercicios con reglas explícitas |
| `soluciones/` | referencia + tests |

```powershell
uv run python 02_encapsulamiento/ejemplo_01_property.py
uv run pytest 02_encapsulamiento
```
