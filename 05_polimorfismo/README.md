# 05 · Polimorfismo, contratos e inyección de dependencias

**Objetivo:** que tu código dependa de **contratos** y no de clases concretas. Es el paso
que convierte "clases sueltas" en una arquitectura testeable, y el que hace posible el
proyecto final.

---

## 1. Polimorfismo: el mismo mensaje, distintas respuestas

```python
def enviar_aviso(notificador, destino: str, mensaje: str) -> str:
    return notificador.enviar(destino, mensaje)
```

Esta función no sabe (ni le importa) si `notificador` es email, SMS, consola o un fake de
test. Solo necesita que tenga `enviar(destino, mensaje)`. Eso es polimorfismo.

En Python el mecanismo base es el **duck typing**:

> Si tiene los métodos que necesito, sirve.

El problema: el duck typing no se documenta ni lo verifica nadie hasta que falla en
runtime. Para eso existen `ABC` y `Protocol`.

---

## 2. `ABC`: contrato explícito y código compartido

```python
from abc import ABC, abstractmethod


class Notificador(ABC):
    @abstractmethod
    def enviar(self, destino: str, mensaje: str) -> str:
        """Envía el mensaje y devuelve un recibo."""

    def enviar_a_varios(self, destinos: list[str], mensaje: str) -> list[str]:
        # Código compartido: las subclases solo implementan enviar().
        return [self.enviar(destino, mensaje) for destino in destinos]
```

- No se puede instanciar `Notificador` directamente.
- Una subclase que no implemente `enviar` tampoco se puede instanciar.
- `isinstance(obj, Notificador)` funciona.
- Puede tener métodos concretos y estado → sirve para **template method**.

```python
class NotificadorEmail(Notificador):
    def enviar(self, destino: str, mensaje: str) -> str:
        return f"EMAIL {destino}: {mensaje}"
```

**Cuándo:** quieres una jerarquía controlada, compartir implementación o que el contrato
sea parte del dominio.

---

## 3. `Protocol`: contrato estructural, sin heredar

```python
from typing import Protocol, runtime_checkable


@runtime_checkable
class NotificadorProto(Protocol):
    def enviar(self, destino: str, mensaje: str) -> str: ...
```

Cualquier clase con ese método cumple el protocolo, **sin heredar de nada**:

```python
class NotificadorArchivo:
    def enviar(self, destino: str, mensaje: str) -> str:
        return f"ARCHIVO {destino}: {mensaje}"


notificador: NotificadorProto = NotificadorArchivo()  # mypy lo acepta
isinstance(NotificadorArchivo(), NotificadorProto)  # True (runtime_checkable)
```

**Cuándo:** describes **dependencias** (repositorios, clientes HTTP, notificadores),
trabajas con clases de terceros que no puedes modificar, o quieres que un fake de test
cumpla el contrato sin arrastrar una jerarquía.

**Limitación:** `runtime_checkable` solo comprueba que existan los métodos, no sus firmas.
La verificación real la hace `mypy` en tiempo de análisis.

### ABC vs Protocol

| Pregunta | `ABC` | `Protocol` |
|---|---|---|
| ¿Hay herencia explícita? | sí | no |
| ¿Comparte código? | sí | no (solo firma) |
| ¿Se puede instanciar? | no | no |
| ¿Sirve para tipos de terceros? | no | sí |
| ¿Verifica mypy? | sí | sí |
| Uso típico | jerarquía de dominio, template method | puertos, dependencias inyectadas |

**Regla del curso:** `Protocol` para lo que **inyectas** (repositorios, servicios
externos); `ABC` cuando quieres una jerarquía con implementación compartida.

---

## 4. Inyección de dependencias por constructor

**MAL:** la clase crea sus dependencias.

```python
class ServicioPedidos:
    def __init__(self) -> None:
        self._repo = RepositorioPedidosSQL()  # acoplado a la base
        self._notificador = NotificadorEmail()  # acoplado al canal
```

**BIEN:** las recibe.

```python
class ServicioPedidos:
    def __init__(self, repo: RepositorioPedidos, notificador: Notificador) -> None:
        self._repo = repo
        self._notificador = notificador
```

Ganancias:
1. **Test:** inyectas un repositorio en memoria, sin base de datos ni red.
2. **Flexibilidad:** cambias SQL por memoria (o por otra base) sin tocar el servicio.
3. **Explícito:** el constructor documenta de qué depende la clase.
4. **Sin magia:** no hace falta un contenedor de DI para empezar.

FastAPI tiene `Depends`, que es exactamente esto a nivel de endpoint:

```python
def get_servicio() -> ServicioPedidos:
    return ServicioPedidos(RepoSQL(), NotificadorEmail())


@app.post("/pedidos")
def crear(servicio: Annotated[ServicioPedidos, Depends(get_servicio)]): ...
```

**Anti-patrón:** inyectar el contenedor o el módulo entero
(`def __init__(self, container)`) y sacar dependencias dentro. Vuelve a acoplar y oculta
lo que la clase necesita.

---

## 5. Strategy: polimorfismo para variar un algoritmo

```python
class Descuento(Protocol):
    def aplicar(self, total: float) -> float: ...


class SinDescuento:
    def aplicar(self, total: float) -> float:
        return total


class DescuentoPorcentaje:
    def __init__(self, porcentaje: float) -> None:
        self.porcentaje = porcentaje

    def aplicar(self, total: float) -> float:
        return round(total * (1 - self.porcentaje / 100), 2)


def total_final(total: float, descuento: Descuento) -> float:
    return descuento.aplicar(total)
```

Añadir "2x1" o "envío gratis" es una clase nueva. `total_final` no cambia y tampoco el
servicio que la usa. Esto reemplaza cadenas de `if tipo == "..."`.

---

## 6. Errores típicos

- `ABC` sin métodos abstractos (entonces no es un contrato, es una clase normal).
- Usar `isinstance` con `Protocol` como validación de tipos en producción (solo mira
  nombres de métodos).
- Inyectar la dependencia pero instanciarla igual dentro "por si acaso".
- Interfaz con 12 métodos que nadie implementa completos (rompe ISP).
- Un `Protocol` que describe la implementación en vez del comportamiento
  (`ejecutar_sql`, `get_session`) en lugar de `guardar`, `obtener`, `listar`.
- Servicio que recibe `**kwargs` y saca lo que necesita: DI encubierta.

---

## Archivos del módulo

| Archivo | Qué muestra |
|---|---|
| `ejemplo_01_contratos.py` | `ABC` con template method, `Protocol` estructural |
| `ejemplo_02_di.py` | servicio con repositorio inyectado y fake de test |
| `ejercicios.md` | 5 ejercicios |
| `soluciones/` | referencia + tests |

```powershell
uv run python 05_polimorfismo/ejemplo_01_contratos.py
uv run pytest 05_polimorfismo
```
