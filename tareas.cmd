@echo off
rem Wrapper para ejecutar tareas.ps1 sin cambiar la politica de ejecucion.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tareas.ps1" %*
