# Tareas SPEC-002 — Autenticación y perfil
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-002-01** — Escribir tests de autenticación, usuario inactivo y sesión previa; implementar backend y vistas.
  - Requisitos: AUTH-01, AUTH-02, AUTH-05, AUTH-06, AUTH-07.
  - Aceptación: Credenciales válidas e inválidas, variantes username, sesión inactiva y next externo.
- [x] **T-002-02** — Implementar formulario perfil y unicidad normalizada.
  - Requisitos: AUTH-04, AUTH-08.
  - Aceptación: Duplicado case-insensitive y POST rol/usuario ajeno rechazados; datos persistentes.
- [x] **T-002-03** — Implementar cambio password y logout POST/CSRF.
  - Requisitos: AUTH-05, AUTH-08, AUTH-09.
  - Aceptación: Hash válido, sesión conservada tras cambio, GET logout sin efecto, CSRF inválido 403.
- [x] **T-002-04** — Construir templates y navegación de sesión.
  - Requisitos: AUTH-01, AUTH-02, AUTH-07.
  - Aceptación: Login error genérico y responsive; sin registro público.
- [x] **T-002-05** — Ejecutar regresión y E2E-01.
  - Requisitos: AUTH-02, AUTH-08, AUTH-09.
  - Aceptación: Comandos documentados y pruebas reales.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-002-01 | `manage.py test apps.accounts.tests.test_auth` | Login válido y con variante de mayúsculas/espacios; inválido e inactivo con error genérico «Usuario o contraseña incorrectos.»; sesión previa de cuenta desactivada redirige a login; `next` local respetado y externo ignorado; sin rutas de registro (AUTH-01); anónimo GET/POST → login con `next` (AUTH-07, con `LoginRequiredMiddleware`, denegación por defecto). |
| T-002-02 | `test_profile.ProfileTests` | Perfil precargado, rol/usuario solo lectura; email normalizado; duplicado case-insensitive rechazado; POST manipulado (role, username, pk ajeno) sin efecto; campos obligatorios con `aria-invalid`. |
| T-002-03 | `test_profile.PasswordChangeTests`, `LogoutTests` | Hash válido y sesión conservada (`update_session_auth_hash`); contraseña débil rechazada; GET logout → 405 sin cerrar sesión; POST sin CSRF → 403; POST válido cierra sesión. |
| T-002-04 | E2E `test_e2e_01_login_and_logout`, `test_e2e_10_login_is_single_column_on_mobile` + capturas 1440/390 | Login de dos columnas fiel al diseño; una columna a 390 sin overflow; sin enlaces de registro/recuperación/demo; mostrar/ocultar contraseña accesible. |
| T-002-05 | `manage.py test apps` · `manage.py test tests.e2e --tag e2e` · `ruff check .` · `ruff format --check .` · `check` · `makemigrations --check --dry-run` | 59 tests OK · 6 E2E OK · sin errores · sin cambios de migración. |

Nota de integración: `core:home` (`/`) redirige al perfil hasta que exista una pantalla posterior real; el dashboard lo sustituye en SPEC-009.

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
