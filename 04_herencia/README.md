# 04 · Herencia, MRO y composición

**Objetivo:** usar la herencia cuando de verdad representa un "es un" y aprender a
reemplazarla por composición cuando solo la usabas para no repetir código. Al final del
módulo deberías desconfiar de toda jerarquía de más de dos niveles.

---

## 1. Qué significa heredar

```python
class Empleado:
    def __init__(self, nombre: str, salario_base: float) -> None:
        self.nombre = nombre
        self.salario_base = salario_base

    def calcular_pago(self) -> float:
        return self.salario_base


class EmpleadoPorHora(Empleado):
    def __init__(self, nombre: str, tarifa: float, horas: float) -> None:
        super().__init__(nombre, tarifa)
        self.horas = horas

    def calcular_pago(self) -> float:
        return self.tarifa_hora * self.horas
```

`EmpleadoPorHora` **es un** `Empleado`: puede usarse en cualquier lugar donde se espere
un `Empleado`. Hereda la interfaz (`calcular_pago`), no solo el código.

**Heredar implica un contrato:** todo lo que promete la base lo debe cumplir la subclase.
Si no, no es herencia: es reutilización disfrazada.

---

## 2. `super()` y el MRO

`super()` no significa "mi padre". Significa **"el siguiente en el MRO de esta instancia"**.
El MRO (*Method Resolution Order*) es el orden en que Python busca métodos, calculado con
el algoritmo C3.

```python
class A:
    def saludar(self) -> str:
        return "A"


class B(A):
    def saludar(self) -> str:
        return "B -> " + super().saludar()


class C(A):
    def saludar(self) -> str:
        return "C -> " + super().saludar()


class D(B, C):
    pass


print(D().saludar())  # B -> C -> A
print(D.__mro__)  # D, B, C, A, object
```

Fíjate: `super()` dentro de `B` llama a `C`, no a `A`. Por eso `super()` es cooperativo:
cada clase añade su parte y delega en la siguiente.

**Regla:** si una clase va a combinarse por herencia múltiple, todos sus métodos
`__init__` deben aceptar `**kwargs` y llamar a `super().__init__(**kwargs)`. Eso se llama
**herencia cooperativa**. Si una clase no coopera, la cadena se rompe.

```python
class Base:
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)


class ConNombre(Base):
    def __init__(self, nombre: str, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.nombre = nombre


class ConEdad(Base):
    def __init__(self, edad: int, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.edad = edad


class Persona(ConNombre, ConEdad):
    pass


Persona(nombre="Ana", edad=30)  # ambos mixins se inicializan
```

---

## 3. Mixins

Un **mixin** es una clase pequeña, sin estado propio conflictivo, que aporta una
capacidad transversal: timestamps, auditoría, serialización, logging.

```python
class ConTimestamp:
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.creado_en = datetime.now(timezone.utc)


class Pedido(ConTimestamp):
    def __init__(self, cliente: str) -> None:
        super().__init__()
        self.cliente = cliente
```

**Buen mixin:**
- Una sola capacidad y un nombre que la describa (`ConTimestamp`, `Serializable`).
- No asume nada de la clase que lo usa.
- No define `__init__` con argumentos propios obligatorios (o los pasa por `**kwargs`).
- Se puede quitar sin romper la clase.

**Mal mixin:** tiene estado de negocio, depende de métodos que quizá no existan, o
sobrescribe `__init__` sin cooperar.

---

## 4. Liskov (LSP)

> Si `S` es subtipo de `T`, un objeto de tipo `S` debe poder sustituir a uno de tipo `T`
> sin romper el programa.

El ejemplo clásico:

```python
class Rectangulo:
    def __init__(self) -> None:
        self.base = 2
        self.altura = 3

    def area(self) -> int:
        return self.base * self.altura


class Cuadrado(Rectangulo):
    def __init__(self) -> None:
        super().__init__()
        self.base = self.altura = 2
```

Si alguien hace `rect.base = 5` esperando un rectángulo, un `Cuadrado` deja de ser un
cuadrado. La subclase **no puede** cumplir el contrato. La herencia está mal planteada.

**Señales de violación:**
- La subclase lanza `NotImplementedError` en un método heredado.
- La subclase ignora un parámetro que la base usa.
- La subclase necesita comprobar el tipo para funcionar.
- El código cliente hace `if isinstance(x, SubclaseEspecial)`.

---

## 5. Composición sobre herencia

| | Herencia | Composición |
|---|---|---|
| Relación | **es un** | **tiene un** |
| Acoplamiento | alto (hereda todo) | bajo (solo la interfaz usada) |
| Cambiar en runtime | no | sí (inyectas otra implementación) |
| Test | necesitas la jerarquía | inyectas un fake |
| Jerarquía profunda | explosión de clases | plana |

El caso típico: notificaciones.

```python
# MAL: cada canal nuevo es una clase nueva y el servicio hace isinstance
class ServicioPedidos:
    def confirmar(self, pedido, notificador):
        if isinstance(notificador, NotificadorEmail):
            ...
        elif isinstance(notificador, NotificadorSMS):
            ...
```

```python
# BIEN: el servicio solo conoce el contrato
class ServicioPedidos:
    def __init__(self, notificador) -> None:
        self._notificador = notificador

    def confirmar(self, pedido, destino: str) -> None:
        self._notificador.enviar(destino, f"Pedido {pedido} confirmado")
```

Añadir WhatsApp es una clase nueva; `ServicioPedidos` no se toca. En el módulo 05 verás
cómo declarar ese contrato con `Protocol`.

---

## 6. Cuándo la herencia sí es la respuesta

- **Jerarquía real y estable** con sustituibilidad: `EmpleadoFijo` / `EmpleadoPorHora`.
- **Excepciones:** `class StockInsuficiente(ErrorDeDominio)`.
- **Mixins** para capacidades ortogonales (timestamp, auditoría).
- **Template method:** la base fija el algoritmo y las subclases implementan pasos.
- **Integración con frameworks** que esperan subclases (`Exception`, `Enum`, vistas de
  Django, etc.).

## Errores típicos

- Heredar solo para reutilizar dos métodos.
- Jerarquías de 4-5 niveles.
- `super().__init__()` olvidado o llamado con argumentos incorrectos.
- Sobrescribir un método cambiando su contrato (LSP).
- `isinstance` en cascada en el código cliente.
- Mixins con estado y `__init__` no cooperativo.
- Confundir "tiene un" con "es un" (`Pedido(GestorDeArchivos)`).

---

## Archivos del módulo

| Archivo | Qué muestra |
|---|---|
| `ejemplo_01_super_mro.py` | diamante, MRO real y `super()` cooperativo |
| `ejemplo_02_mixins.py` | timestamp + etiquetas combinados sin romperse |
| `ejemplo_03_composicion.py` | jerarquía de notificadores vs composición |
| `ejercicios.md` | 5 ejercicios |
| `soluciones/` | referencia + tests |

```powershell
uv run python 04_herencia/ejemplo_01_super_mro.py
uv run pytest 04_herencia
```
