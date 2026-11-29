# Glosario

Definiciones cortas, en orden alfabético. Cada término indica el módulo donde se trabaja.

| Término | Definición | Módulo |
|---|---|---|
| **ABC** | Clase base abstracta (`abc.ABC`). Define un contrato que las subclases deben cumplir; no se puede instanciar si tiene métodos abstractos. | 05 |
| **Abstracción** | Quedarse con lo relevante de un concepto y esconder el detalle. En POO: exponer un método claro y ocultar cómo lo hace. | 01 |
| **Agregado** | Grupo de entidades que se modifican juntas y tienen una raíz (ej. `Pedido` y sus `LineaPedido`). | 07 |
| **Atributo de clase** | Valor definido en la clase y compartido por todas las instancias. Peligroso si es mutable. | 01 |
| **Atributo de instancia** | Estado propio de cada objeto, normalmente asignado en `__init__`. | 01 |
| **Clase** | Molde que define estado (atributos) y comportamiento (métodos) de un tipo de objeto. | 01 |
| **`classmethod`** | Método que recibe la clase (`cls`) en vez de la instancia. Se usa para constructores alternativos. | 01 |
| **Composición** | Un objeto *tiene* otro y delega en él. Alternativa preferida a la herencia para reutilizar comportamiento. | 04 |
| **Constructor** | En Python, `__new__` crea el objeto y `__init__` lo inicializa. Coloquialmente se llama constructor a `__init__`. | 01 |
| **Context manager** | Objeto con `__enter__`/`__exit__` que garantiza limpieza (archivos, transacciones, locks). | 06 |
| **Contrato** | Conjunto de métodos que un objeto se compromete a ofrecer. Se expresa con documentación, `ABC` o `Protocol`. | 05 |
| **DTO** | *Data Transfer Object*: objeto sin lógica que transporta datos entre capas (en FastAPI, los schemas de Pydantic). | 07 |
| **Duck typing** | "Si camina como pato y grazna como pato, es un pato": importa el comportamiento, no el tipo. | 05 |
| **Dunder** | Método especial con doble guion bajo (`__len__`, `__iter__`, `__add__`) que Python invoca desde sintaxis. | 06 |
| **Encapsulamiento** | Proteger el estado interno detrás de una interfaz que mantiene los invariantes. | 02 |
| **Entidad** | Objeto con identidad propia que persiste en el tiempo (`Producto` con `id`). Dos entidades con los mismos datos pero distinto `id` son distintas. | 03 |
| **`Enum`** | Tipo con un conjunto cerrado de valores con nombre (`EstadoPedido.CONFIRMADO`). | 03 |
| **Excepción de dominio** | Excepción propia que expresa una regla de negocio violada (`StockInsuficiente`). | 06 |
| **Factory** | Función o clase que encapsula la creación de objetos complejos. | 07 |
| **Herencia** | Una clase *es un* caso particular de otra y hereda su interfaz y comportamiento. | 04 |
| **Inmutabilidad** | Un objeto no cambia después de crearse. Facilita razonar, compartir y usar como clave de diccionario. | 03 |
| **Inyección de dependencias** | Recibir las dependencias por constructor en vez de crearlas dentro. Hace el código testeable. | 05 |
| **Invariante** | Condición que siempre debe cumplirse en un objeto válido (`stock >= 0`, `precio > 0`). | 02 |
| **`isinstance`** | Comprueba el tipo de un objeto. Abusar de él suele indicar que falta polimorfismo. | 04 |
| **LSP** | *Liskov Substitution Principle*: una subclase debe poder sustituir a su base sin romper el programa. | 04 |
| **Metaclase** | Clase cuyas instancias son clases. Se usa en frameworks; casi nunca la necesitas. | — |
| **Mixin** | Clase pequeña sin estado propio que aporta un comportamiento concreto y se combina por herencia múltiple. | 04 |
| **MRO** | *Method Resolution Order*: orden en que Python busca un método en una jerarquía (algoritmo C3). | 04 |
| **Objeto** | Instancia concreta de una clase, con identidad, estado y comportamiento. | 01 |
| **Patrón de diseño** | Solución reutilizable a un problema recurrente de diseño. | 07 |
| **Polimorfismo** | Distintos tipos responden al mismo mensaje de forma distinta. | 05 |
| **`Protocol`** | Contrato estructural de `typing`: cualquier clase que tenga los métodos sirve, sin heredar. | 05 |
| **`@property`** | Convierte un método en atributo de solo lectura, o en par getter/setter con validación. | 02 |
| **Puerto** | Interfaz que define lo que la aplicación necesita del exterior (ej. `ProductoRepositorio`). | 07 |
| **`repr`** | Representación inequívoca para depurar (`Producto(id=1, ...)`). | 01 |
| **Repository** | Objeto que encapsula el acceso a datos y se comporta como una colección de entidades. | 07 |
| **Servicio de aplicación** | Orquesta un caso de uso: coordina dominio y repositorios, sin lógica de negocio propia. | 07 |
| **`self`** | Referencia a la instancia actual. Es solo el primer parámetro de un método, no una palabra reservada. | 01 |
| **`__slots__`** | Declara atributos fijos en una clase, ahorra memoria y bloquea atributos nuevos. | 06 |
| **SOLID** | Cinco principios de diseño: responsabilidad única, abierto/cerrado, LSP, segregación de interfaces, inversión de dependencias. | 07 |
| **`staticmethod`** | Método sin acceso a instancia ni clase. Si no usa ninguno, normalmente es mejor una función libre. | 01 |
| **Strategy** | Patrón que encapsula algoritmos intercambiables detrás de una misma interfaz. | 07 |
| **Test fake** | Implementación simple y real de una dependencia para tests (ej. repositorio en memoria). | 08 |
| **Test mock** | Objeto que registra llamadas y devuelve valores programados. Útil para verificar interacciones. | 08 |
| **Value Object** | Objeto definido por su valor, inmutable y sin identidad propia (`Dinero`, `Email`). | 03 |
| **`__eq__` / `__hash__`** | Definen igualdad y hash. Si defines `__eq__`, Python anula `__hash__` salvo que lo redefinas. | 03 |
| **`__str__`** | Representación legible para el usuario final. | 01 |
