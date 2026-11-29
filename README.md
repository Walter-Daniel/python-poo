# POO en Python → backend

Curso práctico de Programación Orientada a Objetos en Python, orientado a construir
un backend real con FastAPI. Todo el material usa el mismo dominio: una **tienda de
pedidos** (productos, stock, carrito, pedidos, estados).

## Requisitos

- Python 3.12 o superior (probado con 3.13.14)
- [uv](https://docs.astral.sh/uv/) para gestionar el entorno
- Git (opcional pero recomendado)

## Puesta en marcha

```powershell
uv sync              # crea .venv e instala todo
uv run pytest        # ejecuta todos los tests del curso
uv run ruff check .  # lint
uv run ruff format . # formato
uv run mypy          # tipos (solo 09_proyecto/src)
```

Puedes ejecutar cualquier ejemplo:

```powershell
uv run python 01_fundamentos/ejemplo_01_clase_instancia.py
```

Para levantar la API del proyecto final:

```powershell
uv run python 09_proyecto/seed.py   # datos de ejemplo (opcional)
uv run uvicorn tienda.api.main:app --reload --app-dir 09_proyecto/src
```

Documentación interactiva en <http://127.0.0.1:8000/docs>.

## Chuleta: ejecutar

| Quiero... | Comando |
|---|---|
| Ejecutar un ejemplo | `uv run python 01_fundamentos/ejemplo_02_metodos.py` |
| Todos los tests | `uv run pytest` |
| Los tests de un módulo | `uv run pytest 02_encapsulamiento -v` |
| Un test concreto | `uv run pytest 02_encapsulamiento -k password -v` |
| Revisar estilo | `uv run ruff check .` |
| Formatear | `uv run ruff format .` |
| Revisar tipos | `uv run mypy` |
| Levantar la API | `uv run uvicorn tienda.api.main:app --reload --app-dir 09_proyecto/src` |
| Cargar datos de ejemplo | `uv run python 09_proyecto/seed.py` |

`uv run` no necesita que actives el entorno: usa el `.venv` del proyecto y las versiones
del `uv.lock`. Si prefieres escribir `python` a secas, activa el entorno con
`.\.venv\Scripts\Activate.ps1` y luego desactívalo con `deactivate`.

**Ojo:** `uv run python archivo.py` no añade `09_proyecto/src` al path. Los ejemplos no lo
necesitan; para un script propio que haga `from tienda...`:

```powershell
$env:PYTHONPATH = "09_proyecto/src"
uv run python mi_script.py
```

## Atajos con `tareas.ps1`

Si no quieres recordar rutas y argumentos:

```powershell
.\tareas.ps1 ayuda                  # lista todas las tareas
.\tareas.ps1 verificar              # pytest + ruff + mypy
.\tareas.ps1 test 01_fundamentos    # tests de un módulo
.\tareas.ps1 ejemplo 02             # primer ejemplo del módulo 02
.\tareas.ps1 ejemplo 04 2           # segundo ejemplo del módulo 04
.\tareas.ps1 lint
.\tareas.ps1 format
.\tareas.ps1 tipos
.\tareas.ps1 api                    # API en localhost:8000
.\tareas.ps1 api --port 8080        # otro puerto
.\tareas.ps1 seed
.\tareas.ps1 capas                  # demo 07 de arquitectura por capas
.\tareas.ps1 entorno
.\tareas.ps1 limpiar                # borra __pycache__ y caches
```

Si PowerShell bloquea la ejecución de scripts (es la política por defecto en Windows),
usa el wrapper, que no requiere cambiar nada:

```powershell
.\tareas.cmd ayuda
.\tareas.cmd test 01_fundamentos
.\tareas.cmd ejemplo 03 2
```

También puedes invocar el script con bypass explícito:

```powershell
powershell -ExecutionPolicy Bypass -File .\tareas.ps1 ayuda
```

O habilitar la política solo para tu usuario (una vez):

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Estructura

| Carpeta | Contenido | Tiempo sugerido |
|---|---|---|
| `00_setup/` | Entorno, herramientas, estructura de proyecto | 0,5 día |
| `01_fundamentos/` | Clase, instancia, atributos, métodos, `__repr__` | 1,5 días |
| `02_encapsulamiento/` | `_`/`__`, `@property`, invariantes | 1,5 días |
| `03_identidad_valor/` | `__eq__`/`__hash__`, dataclasses, `Enum`, inmutabilidad | 2 días |
| `04_herencia/` | `super()`, MRO, mixins, composición | 2 días |
| `05_polimorfismo/` | Duck typing, `ABC`, `Protocol`, inyección de dependencias | 2 días |
| `06_avanzado/` | Excepciones propias, dunders, context managers, `__slots__` | 2 días |
| `07_patrones/` | Repository, Service, Factory, Strategy, SOLID, capas | 3 días |
| `08_testing/` | pytest, fixtures, fakes, tests por capa | 2 días |
| `09_proyecto/` | API FastAPI completa por capas + tests | 5-7 días |

## Cómo estudiar cada módulo

1. Lee `README.md` del módulo. No lo memorices: busca *por qué*.
2. Ejecuta y modifica los `ejemplo_*.py`. Rompe cosas a propósito.
3. Resuelve `ejercicios.md` **sin mirar** `soluciones/`.
4. Ejecuta los tests de la solución. Si tu implementación pasa los mismos tests, vas bien.
5. Repasa `checklist.md`. Si no puedes explicar un punto en voz alta, vuelve al README.

## Documentos transversales

- [`GLOSARIO.md`](GLOSARIO.md) — definiciones acumulativas.
- [`ANTIPATRONES.md`](ANTIPATRONES.md) — error → por qué duele → cómo se arregla.
- [`PROGRESO.md`](PROGRESO.md) — checklist de avance.

## Convenciones del curso

- Código y nombres de dominio **en español** (`Producto`, `agregar_linea`), para que el
  proyecto se lea como el enunciado de la materia.
- Type hints en todo el proyecto final. En los ejemplos didácticos aparecen desde el
  módulo 01 para que se vuelvan naturales.
- Los ejemplos muestran a veces una versión **mal** y una **bien**. La mala existe para
  que reconozcas el olor, no para copiarla.
- `ruff` ignora `E501` (líneas largas) porque los comentarios didácticos lo necesitan.

## Regla de oro del curso

> Una clase no es un cajón de funciones. Es un objeto con estado válido, un contrato
> claro y una sola razón para cambiar.
