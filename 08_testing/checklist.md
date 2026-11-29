# Checklist · 08 Testing

- [ ] Sé qué testear en cada capa (dominio, servicio, repositorio, API)
- [ ] Escribo nombres de test que describen comportamiento
- [ ] Uso `parametrize` para casos del mismo comportamiento
- [ ] Escribo y reutilizo fixtures; sé qué es `conftest.py`
- [ ] Distingo fake, stub y mock y elijo con criterio
- [ ] Prefiero un fake de repositorio antes que cinco mocks
- [ ] Testeo la API con `TestClient` y compruebo códigos y JSON
- [ ] Compruebo el estado después de un error, no solo la excepción
- [ ] Sé por qué 100 % de cobertura no significa buena suite
- [ ] Ejercicio 1 (parametrize) resuelto
- [ ] Ejercicio 2 (dividir) resuelto
- [ ] Ejercicio 3 (Cuenta) resuelto
- [ ] Ejercicio 4 (Servicio) resuelto
- [ ] Ejercicio 5 (API) resuelto
- [ ] `uv run pytest 08_testing` en verde
