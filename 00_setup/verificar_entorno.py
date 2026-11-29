"""Verifica que el entorno del curso está listo.

Uso:
    uv run python 00_setup/verificar_entorno.py
"""

from __future__ import annotations

import sys
from importlib.metadata import PackageNotFoundError, version

DEPENDENCIAS = ("fastapi", "pydantic", "sqlalchemy", "pytest", "ruff", "mypy")


def main() -> int:
    print("=" * 60)
    print("  Verificación del entorno · Curso POO en Python")
    print("=" * 60)
    print(f"Python      : {sys.version.split()[0]}")
    print(f"Ejecutable  : {sys.executable}")

    # La comprobación es didáctica: el alumno puede ejecutar el script con otra
    # versión de Python fuera de uv.
    if sys.version_info < (3, 12):  # noqa: UP036
        print("\n[ERROR] Necesitas Python 3.12 o superior.")
        return 1

    print("\nDependencias:")
    faltantes: list[str] = []
    for paquete in DEPENDENCIAS:
        try:
            print(f"  - {paquete:<12} {version(paquete)}")
        except PackageNotFoundError:
            print(f"  - {paquete:<12} NO INSTALADO")
            faltantes.append(paquete)

    if faltantes:
        print(f"\n[ERROR] Falta instalar: {', '.join(faltantes)}")
        print("Ejecuta: uv sync")
        return 1

    if ".venv" not in sys.executable:
        print("\n[AVISO] No estás usando el intérprete de .venv.")
        print("Ejecuta el script con: uv run python 00_setup/verificar_entorno.py")

    print("\n[OK] Entorno listo. Puedes empezar con 01_fundamentos/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
