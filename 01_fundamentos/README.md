# 01 · Fundamentos: clase, objeto, instancia

**Objetivo:** entender qué crea realmente `class`, qué guarda cada objeto y qué
diferencia hay entre un método de instancia, uno de clase y uno estático. Al terminar
debes poder escribir una clase pequeña sin mirar ejemplos.

---

## 1. Clase, objeto e instancia

- **Clase:** el molde. Define qué atributos y métodos tendrá un tipo de cosa.
- **Objeto:** una cosa concreta en memoria, con identidad, estado y comportamiento.
- **Instancia:** relación entre un objeto y su clase. `teclado` *es una instancia de*
  `Producto`.

```python
class Producto:
    def __init__(self, nombre: str, precio: float) -> None:
        self.nombre = nombre
        self.precio = precio


teclado = Producto("Teclado", 49.9)
mouse = Producto("Mouse", 19.9)
```

`Producto` es la clase. `teclado` y `mouse` son objetos (instancias). Tienen la misma
forma y estado distinto.

**Tres cosas que todo objeto tiene:**

| Concepto | Pregunta | Cómo se ve |
|---|---|---|
| Identidad | ¿Es el mismo objeto? | `teclado is mouse` → `False`; `id(teclado)` |
| Estado | ¿Qué guarda dentro? | `teclado.__dict__` → `{'nombre': ..., 'precio': ...}` |
| Comportamiento | ¿Qué sabe hacer? | `teclado.precio_con_iva()` |

> Una instancia no es una copia de la clase. La clase es el plano; la instancia es la
> casa, con sus muebles.

---

## 2. `__init__` no es el constructor

Lo que coloquialmente llamamos constructor son dos pasos:

1. `__new__` **crea** el objeto (reserva memoria, devuelve la instancia).
2. `__init__` **inicializa** esa instancia (asigna atributos). Debe devolver `None`.

```python
class Producto:
    def __new__(cls, *args, **kwargs):
        print("1. __new__ crea el objeto")
        return super().__new__(cls)

    def __init__(self, nombre: str) -> None:
        print("2. __init__ lo inicializa")
        self.nombre = nombre
```

**Consecuencia práctica:** si `__init__` lanza una excepción, el objeto ya se creó y se
descarta. Por eso `__init__` debe ser barato: asignar y validar, nada de red ni disco.

```python
# MAL: crear el objeto puede fallar por un motivo ajeno al objeto
class Producto:
    def __init__(self, id_: int) -> None:
        self.datos = pedir_a_la_api(id_)  # I/O escondido en el constructor


# BIEN: el constructor no hace trabajo externo
class Producto:
    def __init__(self, nombre: str, precio: float) -> None:
        self.nombre = nombre
        self.precio = precio

    @classmethod
    def desde_api(cls, id_: int) -> "Producto":
        datos = pedir_a_la_api(id_)
        return cls(datos["nombre"], datos["precio"])
```

---

## 3. `self` es solo el primer parámetro

No es palabra reservada. Python pasa la instancia como primer argumento cuando llamas
`objeto.metodo()`. Esto es equivalente:

```python
teclado.precio_con_iva()
Producto.precio_con_iva(teclado)  # explícito, casi nunca se escribe
```

Si te olvidas de `self`, el error es `TypeError: ... takes 0 positional arguments but 1
was given`. Ya sabes por qué.

---

## 4. Atributos de instancia vs de clase

- **Instancia:** `self.x = ...` dentro de un método. Cada objeto tiene el suyo.
- **Clase:** definido en el cuerpo de la clase. Hay **una sola copia** compartida.

```python
class Producto:
    iva = 0.21  # clase: compartido

    def __init__(self, precio: float) -> None:
        self.precio = precio  # instancia: propio
```

Leer `self.iva` busca primero en la instancia y, si no existe, en la clase. Asignar
`self.iva = 0.10` **crea** un atributo de instancia que sombrea al de clase. Asignar
`Producto.iva = 0.10` cambia el de todas las instancias que no lo sombreen.

### El bug clásico: mutable como atributo de clase

```python
class Carrito:
    items = []  # ¡una sola lista para todos los carritos!

    def agregar(self, item: str) -> None:
        self.items.append(item)


a, b = Carrito(), Carrito()
a.agregar("teclado")
print(b.items)  # ['teclado']  ← el carrito de otra persona
```

`self.items` no existe en la instancia, así que Python encuentra la lista de la clase y
la **muta**. Todos los carritos comparten esa lista. La solución es crear el estado en
`__init__`:

```python
class Carrito:
    def __init__(self) -> None:
        self.items: list[str] = []
```

**Regla:** los atributos de clase solo para constantes inmutables. Todo estado mutable
se crea en `__init__`.

---

## 5. Métodos de instancia, de clase y estáticos

### Instancia: `self`

Trabajan con el estado del objeto. El 90 % de tus métodos.

### `@classmethod`: `cls` — constructores alternativos

Reciben la clase, no la instancia. Se usan cuando el objeto se puede crear de varias
formas y quieres que la creación tenga nombre.

```python
class Producto:
    def __init__(self, nombre: str, precio: float) -> None:
        self.nombre = nombre
        self.precio = precio

    @classmethod
    def desde_dict(cls, datos: dict[str, object]) -> "Producto":
        return cls(nombre=str(datos["nombre"]), precio=float(datos["precio"]))  # type: ignore[arg-type]

    @classmethod
    def desde_csv(cls, linea: str) -> "Producto":
        nombre, precio = linea.split(";")
        return cls(nombre, float(precio))
```

También sirven para polimorfismo de creación: si `cls` es una subclase, `cls(...)`
devuelve una instancia de la subclase.

### `@staticmethod`: sin `self` ni `cls`

Son funciones que viven en el namespace de la clase. Solo tienen sentido si están
conceptualmente atadas al tipo:

```python
class Producto:
    @staticmethod
    def es_precio_valido(precio: float) -> bool:
        return precio > 0
```

Si no usa `self` ni `cls` **y** no está atada al tipo, es una función de módulo
disfrazada. En Python no hay necesidad de meterla en una clase.

**Regla práctica:** método de instancia por defecto; `classmethod` para crear; `staticmethod`
casi nunca (prefiere función libre).

---

## 6. `__repr__` y `__str__`

| Método | Para quién | Objetivo | Ejemplo |
|---|---|---|---|
| `__str__` | usuario final | legible | `Teclado (49.90 €)` |
| `__repr__` | quien depura | inequívoco, idealmente reconstruible | `Producto(nombre='Teclado', precio=49.9)` |

Si solo defines `__repr__`, Python lo usa también en `str()`. Al revés no: sin
`__repr__`, una lista de productos se imprime como `[<Producto object at 0x...>]`, que
no dice nada.

**Buena práctica:** define siempre `__repr__`. Define `__str__` solo si hay una
representación de negocio distinta.

---

## 7. Buenas prácticas del módulo

1. **Una clase, una responsabilidad.** Si el nombre necesita "y" (`ProductoYStock`),
   son dos.
2. **`__init__` barato:** asignar y validar. Sin I/O, sin prints, sin lógica de negocio
   compleja.
3. **Estado mutable siempre en `__init__`.**
4. **Nombres en singular y del dominio:** `Producto`, no `ProductosManager`.
5. **Métodos que dicen qué hacen:** `precio_con_iva()`, no `calcular()`.
6. **`__repr__` siempre.**
7. **No crees getters/setters triviales.** En Python el atributo es público hasta que
   haya una regla que proteger (módulo 02).

## Errores típicos

- Lista o dict como atributo de clase (bug de estado compartido).
- `__init__` que consulta una API o abre un archivo.
- Usar `@staticmethod` para agrupar funciones sin relación con el tipo.
- Imprimir dentro de la clase en vez de devolver un valor.
- `__str__` que devuelve algo ambiguo (`<Producto>`) y `__repr__` inexistente.

---

## Archivos del módulo

| Archivo | Qué muestra |
|---|---|
| `ejemplo_01_clase_instancia.py` | identidad, estado, atributos de clase vs instancia |
| `ejemplo_02_metodos.py` | instancia, `classmethod` como factory, `staticmethod` |
| `ejemplo_03_repr_str.py` | `__repr__` vs `__str__` en prints, listas y f-strings |
| `ejemplo_04_bug_atributo_clase.py` | el bug de la lista compartida y su arreglo |
| `ejercicios.md` | 5 ejercicios con criterios de aceptación |
| `soluciones/` | implementación de referencia + tests |

```powershell
uv run python 01_fundamentos/ejemplo_01_clase_instancia.py
uv run pytest 01_fundamentos
```
