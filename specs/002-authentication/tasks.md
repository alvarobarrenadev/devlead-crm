# Tareas SPEC-002 — Autenticación y perfil
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [ ] **T-002-01** — Escribir tests de autenticación, usuario inactivo y sesión previa; implementar backend y vistas.
  - Requisitos: AUTH-01, AUTH-02, AUTH-05, AUTH-06, AUTH-07.
  - Aceptación: Credenciales válidas e inválidas, variantes username, sesión inactiva y next externo.
- [ ] **T-002-02** — Implementar formulario perfil y unicidad normalizada.
  - Requisitos: AUTH-04, AUTH-08.
  - Aceptación: Duplicado case-insensitive y POST rol/usuario ajeno rechazados; datos persistentes.
- [ ] **T-002-03** — Implementar cambio password y logout POST/CSRF.
  - Requisitos: AUTH-05, AUTH-08, AUTH-09.
  - Aceptación: Hash válido, sesión conservada tras cambio, GET logout sin efecto, CSRF inválido 403.
- [ ] **T-002-04** — Construir templates y navegación de sesión.
  - Requisitos: AUTH-01, AUTH-02, AUTH-07.
  - Aceptación: Login error genérico y responsive; sin registro público.
- [ ] **T-002-05** — Ejecutar regresión y E2E-01.
  - Requisitos: AUTH-02, AUTH-08, AUTH-09.
  - Aceptación: Comandos documentados y pruebas reales.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| — | No ejecutado | Pendiente |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
