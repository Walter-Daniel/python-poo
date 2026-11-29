# Antipatrones

Cada entrada: **qué se ve** → **por qué duele** → **cómo se arregla**.

## 1. Clase Dios (God Object)

Una clase `GestorPedidos` con 900 líneas que valida, calcula precios, habla con la base
de datos, manda emails y arma la respuesta HTTP.
**Duele:** todo cambio toca el mismo archivo, no se puede testear sin base de datos y
cualquier bug puede romper cinco funcionalidades.
**Arreglo:** separar por capas y responsabilidades (módulo 07). Dominio puro, repositorio
para persistencia, servicio para orquestar, router para HTTP.

## 2. Servicio anémico / dominio anémico

Clases que solo tienen atributos y getters/setters; toda la lógica vive en funciones
sueltas que manipulan esos atributos desde fuera.
**Duele:** los invariantes no se pueden garantizar; cualquier código puede dejar un
`Pedido` en estado inválido.
**Arreglo:** poner la lógica donde vive el dato (métodos del dominio) y dejar al servicio
solo la orquestación.

## 3. Getters y setters triviales

```python
def get_precio(self):
    return self._precio


def set_precio(self, valor):
    self._precio = valor
```

**Duele:** en Python no aportan nada: es el atributo con pasos extra. Peor: crean la
falsa sensación de que hay encapsulamiento.
**Arreglo:** atributo público si no hay regla; `@property` solo si hay validación,
cálculo o efecto.

## 4. Atributo de clase mutable

```python
class Carrito:
    items = []  # compartido por TODAS las instancias
```

**Duele:** un carrito ve los productos de otro. Bug intermitente y difícil de encontrar.
**Arreglo:** inicializar en `__init__` (`self.items = []`) o `field(default_factory=list)`.

## 5. `__init__` que hace trabajo pesado

Conectar a la base, leer archivos, llamar una API o imprimir dentro del constructor.
**Duele:** crear un objeto puede fallar por motivos externos; los tests necesitan red.
**Arreglo:** `__init__` solo asigna y valida. Lo externo se inyecta o se hace en un
método explícito (`cargar()`, `desde_api()`).

## 6. Exponer la lista interna

```python
@property
def lineas(self):
    return self._lineas
```

**Duele:** quien recibe la lista puede hacer `append` y saltarse todas las validaciones.
**Arreglo:** devolver `tuple(self._lineas)` o una copia, y ofrecer métodos para mutar.

## 7. Herencia para reutilizar código

`class Pedido(GestorDeArchivos)` solo porque necesitabas `guardar_json()`.
**Duele:** el pedido *es un* gestor de archivos, lo cual es falso; arrastra métodos y
estado que no corresponden.
**Arreglo:** composición: `Pedido` tiene un `exportador` o recibe la dependencia.

## 8. Jerarquía profunda

`Base → Entidad → EntidadAuditable → EntidadAuditableConSoftDelete → Pedido`.
**Duele:** para entender `Pedido` hay que leer cinco archivos; un cambio en la base
afecta a todo.
**Arreglo:** máximo dos niveles; usa mixins para comportamiento transversal y composición
para el resto.

## 9. `isinstance` en cascada

```python
if isinstance(pago, Tarjeta):
    ...
elif isinstance(pago, Efectivo):
    ...
elif isinstance(pago, Transferencia):
    ...
```

**Duele:** cada tipo nuevo obliga a editar todos los `if` del sistema.
**Arreglo:** polimorfismo: cada pago implementa `procesar()`; el código cliente solo llama.

## 10. Subclase que rompe el contrato (viola LSP)

`Pinguino(Ave)` que implementa `volar()` lanzando `NotImplementedError`.
**Duele:** quien usa `Ave` espera poder volar; el programa falla en tiempo de ejecución.
**Arreglo:** rediseñar la jerarquía (`Ave` no promete volar) o usar capacidades/composición.

## 11. Números y strings para todo

Pasar `precio: float`, `moneda: str`, `email: str` por todas las capas.
**Duele:** nada impide sumar euros con dólares ni guardar un email inválido.
**Arreglo:** value objects (`Dinero`, `Email`) que validan al construirse.

## 12. Objeto mutable como clave de diccionario

```python
cache[producto] = stock  # producto cambia de precio después
```

**Duele:** al cambiar el hash, la clave desaparece del diccionario.
**Arreglo:** claves inmutables (`frozen=True`) o usar el `id` como clave.

## 13. Capturar todo

```python
try:
    ...
except Exception:
    pass
```

**Duele:** esconde bugs, incluidos los `KeyboardInterrupt` y errores de programación.
**Arreglo:** capturar la excepción concreta y hacer algo útil; si no puedes, deja subir.

## 14. Lógica de negocio en el router

Validar stock, calcular descuentos y cambiar estados dentro del endpoint.
**Duele:** no se puede reutilizar desde un CLI o un job; los tests necesitan HTTP.
**Arreglo:** router fino → servicio → dominio. El router solo traduce HTTP.

## 15. Modelo ORM como DTO de la API

Devolver directamente la entidad de SQLAlchemy, con `session`, `metadata` y relaciones
perezosas.
**Duele:** acopla la API al esquema, filtra datos internos y provoca errores de sesión
cerrada al serializar.
**Arreglo:** mapear a schemas de Pydantic; el ORM no sale de infraestructura.

## 16. `import` circular

`servicio.py` importa `repos.py` y `repos.py` importa `servicio.py`.
**Duele:** `ImportError` o comportamiento dependiente del orden de importación.
**Arreglo:** depender de abstracciones (puertos) y de tipos, no de implementaciones.

## 17. Test que mockea todo

Cinco mocks para probar un método de tres líneas.
**Duele:** el test verifica la implementación, no el comportamiento; se rompe con cada
refactor.
**Arreglo:** fakes para dependencias (repos en memoria) y tests de comportamiento.

## 18. `__del__` para liberar recursos

Confiar en el recolector para cerrar archivos o transacciones.
**Duele:** no se ejecuta cuándo esperas, y menos con ciclos o intérpretes cerrándose.
**Arreglo:** context managers (`with`) o `try/finally`.

## 19. `@staticmethod` para todo

Clases que son solo nombres de funciones agrupadas.
**Duele:** parece POO pero no hay estado ni contrato; el `self` nunca se usa.
**Arreglo:** si no hay estado, usa funciones de módulo. Si hay estado, usa métodos reales.

## 20. Nombres genéricos

`Manager`, `Helper`, `Util`, `Data`, `Processor`, `handle()`.
**Duele:** no comunican responsabilidad; el módulo se vuelve un cajón.
**Arreglo:** nombrar por lo que hace en el dominio: `ServicioPedidos`, `CalculadoraDescuento`,
`aplicar_descuento_por_volumen()`.
