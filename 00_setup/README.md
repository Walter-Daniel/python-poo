# 00 · Setup y herramientas

**Objetivo:** tener un entorno reproducible y las tres herramientas que convierten
"código que corre en mi máquina" en código mantenible: lint, tipos y tests.

## Por qué esto es parte de POO

Puedes escribir clases perfectas que nadie pueda usar si el proyecto no se instala, si
los imports no resuelven o si no hay forma de comprobar que un cambio no rompió nada.
Un backend se juzga por lo que pasa cuando lo toca otra persona.

## 1. uv en lugar de pip + venv manual

`uv` crea el entorno virtual, instala dependencias y ejecuta comandos. No hace falta
activar nada: `uv run` usa `.venv` automáticamente.

```powershell
uv sync                 # lee pyproject.toml y deja .venv al día
uv run python -V        # ejecuta dentro del entorno
uv add httpx            # añade una dependencia y actualiza el lock
uv add --dev pytest     # dependencia solo de desarrollo
```

**Por qué un lock (`uv.lock`):** fija las versiones exactas para que tu compañero de
equipo (o el profesor) instale lo mismo que tú.

## 2. Estructura del repositorio

```
pyproject.toml        # una sola fuente de verdad: deps, ruff, pytest, mypy
.python-version       # versión de Python esperada
uv.lock               # versiones exactas resueltas
00_setup/ ... 09_proyecto/
```

En el proyecto final usamos **layout `src/`**:

```
09_proyecto/
  src/tienda/         # el paquete importable
  tests/              # tests fuera del paquete
```

**Por qué `src/`:** evita que `import tienda` funcione por accidente porque estás
parado en la carpeta. Si el paquete no está instalado o configurado, el import falla
en vez de funcionar solo en tu máquina.

## 3. Las tres herramientas

| Herramienta | Pregunta que responde | Comando |
|---|---|---|
| `ruff` | ¿Hay errores de estilo, imports sin usar, código sospechoso? | `uv run ruff check .` |
| `ruff format` | ¿El formato es consistente sin discutir? | `uv run ruff format .` |
| `mypy` | ¿Los tipos que declaré se cumplen? | `uv run mypy` |
| `pytest` | ¿Sigue funcionando lo que funcionaba? | `uv run pytest` |

En el curso, `mypy` revisa solo `09_proyecto/src` (los ejemplos didácticos usan trucos
a propósito). `ruff` revisa todo.

## 4. Type hints: por qué desde el primer día

```python
def agregar_linea(self, producto: Producto, cantidad: int) -> None: ...
```

No cambian el runtime: son documentación que la máquina puede verificar. En un backend
son la diferencia entre descubrir un bug al escribir y descubrirlo en producción.
A partir del módulo 01 los ejemplos los incluyen.

## 5. `__init__.py` y paquetes

Un directorio con `__init__.py` es un paquete importable. Un directorio sin él también
puede serlo (namespace packages), pero en el curso lo usamos explícito para no depender
de magia.

```
tienda/
  __init__.py
  domain/
    __init__.py
    dinero.py
```

```python
from tienda.domain.dinero import Dinero
```

**Regla:** imports absolutos desde la raíz del paquete. Los relativos (`from .dinero
import Dinero`) son válidos, pero los absolutos se leen mejor cuando el proyecto crece.

## 6. Ejecutar el proyecto final

```powershell
uv run uvicorn tienda.api.main:app --reload --app-dir 09_proyecto/src
```

`--app-dir` añade `09_proyecto/src` al path, igual que hace pytest con `pythonpath` en
`pyproject.toml`. En un proyecto real el paquete estaría instalado con `uv sync` y no
haría falta.

## Ejemplo

```powershell
uv run python 00_setup/verificar_entorno.py
```

Debe imprimir tu versión de Python, la ruta del intérprete del `.venv` y las versiones
de las dependencias.

## Ejercicios

1. Ejecuta `verificar_entorno.py` y comprueba que el intérprete es el de `.venv`, no el
   de tu sistema.
2. Rompe algo a propósito: añade una línea con una variable sin usar en cualquier
   `ejemplo_*.py` y comprueba que `ruff check .` la detecta. Luego bórrala.
3. Ejecuta `uv run pytest` y explica qué tests corrieron (todavía no hay muchos).
4. Abre `pyproject.toml` y localiza: versión mínima de Python, reglas de ruff, `testpaths`
   y `files` de mypy.
5. Añade una dependencia de desarrollo con `uv add --dev` (por ejemplo `rich`) y luego
   elimínala con `uv remove --dev rich`. Observa qué cambia en `pyproject.toml` y
   `uv.lock`.

## Checklist

- [ ] `.venv` existe y `uv run python -V` muestra 3.12+
- [ ] `uv run pytest` termina sin errores de importación
- [ ] `uv run ruff check .` pasa
- [ ] Sé explicar qué aporta cada herramienta y por qué el lock es necesario
