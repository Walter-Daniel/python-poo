<#
.SYNOPSIS
    Atajos para el curso de POO en Python.

.DESCRIPTION
    Ejecuta las tareas habituales del repositorio usando uv, sin activar el venv.

.EXAMPLE
    .\tareas.ps1 verificar

.EXAMPLE
    .\tareas.ps1 test 03_identidad_valor

.EXAMPLE
    .\tareas.ps1 ejemplo 04 2
#>
param(
    [Parameter(Position = 0)]
    [string]$Tarea = "ayuda",

    [Parameter(Position = 1, ValueFromRemainingArguments = $true)]
    [string[]]$Resto = @()
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

function Invoke-Uv {
    param([string[]]$Argumentos)
    & uv @Argumentos
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}

function Show-Ayuda {
    Write-Host ""
    Write-Host "Curso POO en Python - tareas disponibles" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  .\tareas.ps1 verificar             pytest + ruff + mypy"
    Write-Host "  .\tareas.ps1 test [ruta]           tests (todos o de un modulo)"
    Write-Host "  .\tareas.ps1 ejemplo <modulo> [n]  ejecuta un ejemplo del modulo"
    Write-Host "  .\tareas.ps1 capas                 demo de arquitectura por capas (07)"
    Write-Host "  .\tareas.ps1 lint                  ruff check"
    Write-Host "  .\tareas.ps1 format                ruff format"
    Write-Host "  .\tareas.ps1 tipos                 mypy"
    Write-Host "  .\tareas.ps1 api [args uvicorn]    levanta la API del proyecto"
    Write-Host "  .\tareas.ps1 seed                  carga datos de ejemplo"
    Write-Host "  .\tareas.ps1 entorno               verifica el entorno"
    Write-Host "  .\tareas.ps1 limpiar               borra caches de Python"
    Write-Host ""
    Write-Host "Ejemplos:"
    Write-Host "  .\tareas.ps1 test 03_identidad_valor"
    Write-Host "  .\tareas.ps1 ejemplo 04 2"
    Write-Host "  .\tareas.ps1 api --port 8080"
    Write-Host ""
}

switch ($Tarea.ToLowerInvariant()) {
    "ayuda" {
        Show-Ayuda
    }

    "verificar" {
        Invoke-Uv @("run", "pytest")
        Invoke-Uv @("run", "ruff", "check", ".")
        Invoke-Uv @("run", "mypy")
        Write-Host "[OK] tests, lint y tipos en verde" -ForegroundColor Green
    }

    "test" {
        Invoke-Uv (@("run", "pytest") + $Resto)
    }

    "lint" {
        Invoke-Uv @("run", "ruff", "check", ".")
    }

    "format" {
        Invoke-Uv @("run", "ruff", "format", ".")
    }

    "tipos" {
        Invoke-Uv @("run", "mypy")
    }

    "entorno" {
        Invoke-Uv @("run", "python", "00_setup/verificar_entorno.py")
    }

    "seed" {
        Invoke-Uv @("run", "python", "09_proyecto/seed.py")
    }

    "capas" {
        Invoke-Uv @("run", "python", "07_patrones/ejemplo_02_capas/main.py")
    }

    "api" {
        $base = @(
            "run", "uvicorn", "tienda.api.main:app",
            "--reload", "--app-dir", "09_proyecto/src"
        )
        Invoke-Uv ($base + $Resto)
    }

    "ejemplo" {
        if ($Resto.Count -lt 1) {
            Write-Host "Uso: .\tareas.ps1 ejemplo <modulo> [n]" -ForegroundColor Yellow
            exit 1
        }

        $modulo = $Resto[0]
        $numero = $modulo.PadLeft(2, "0")
        $carpeta = Get-ChildItem -Directory | Where-Object {
            $_.Name -like "$numero*" -or $_.Name -like "$modulo*"
        } | Select-Object -First 1

        if ($null -eq $carpeta) {
            Write-Host "No existe el modulo '$modulo'" -ForegroundColor Red
            exit 1
        }

        $archivos = @(
            Get-ChildItem -Path $carpeta.FullName -Filter "ejemplo_*.py" |
                Sort-Object Name
        )

        if ($archivos.Count -eq 0) {
            Write-Host "El modulo $($carpeta.Name) no tiene ejemplos" -ForegroundColor Red
            exit 1
        }

        $indice = 0
        if ($Resto.Count -ge 2) {
            $indice = [int]$Resto[1] - 1
        }

        if ($indice -lt 0 -or $indice -ge $archivos.Count) {
            Write-Host "Indice fuera de rango: hay $($archivos.Count) ejemplos (1..$($archivos.Count))" -ForegroundColor Red
            exit 1
        }

        $archivo = $archivos[$indice]
        Write-Host ">> $($archivo.Name)" -ForegroundColor Cyan
        Invoke-Uv @("run", "python", $archivo.FullName)
    }

    "limpiar" {
        Get-ChildItem -Path . -Recurse -Directory -Filter "__pycache__" |
            Remove-Item -Recurse -Force

        foreach ($cache in @(".pytest_cache", ".mypy_cache", ".ruff_cache")) {
            if (Test-Path -LiteralPath $cache) {
                Remove-Item -LiteralPath $cache -Recurse -Force
            }
        }

        Write-Host "[OK] caches eliminadas" -ForegroundColor Green
    }

    default {
        Write-Host "Tarea desconocida: $Tarea" -ForegroundColor Red
        Show-Ayuda
        exit 1
    }
}
