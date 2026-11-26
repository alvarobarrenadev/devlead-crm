# Tareas SPEC-003 — Gestión del equipo
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-003-01** — Crear alta/edición/reset de cuentas y forms; proteger todas vistas.
  - Requisitos: AUTH-03, AUTH-04, AUTH-05.
  - Aceptación: Admin permitido, sales 403, hash y validators, duplicados rechazados.
- [x] **T-003-02** — Implementar activación, desactivación admin y prohibición de cambio de rol/borrado.
  - Requisitos: AUTH-10, AUTH-11, AUTH-13.
  - Aceptación: Auto/último admin bloqueados, rol manipulado no cambia, reset invalida sesiones.
- [x] **T-003-03** — Definir integración diferida en 005; bloquear desactivación sales hasta implementar comprobación de cartera.
  - Requisitos: AUTH-12.
  - Aceptación: No acción insegura; requisito AUTH-12 no se marca completo en 003.
- [x] **T-003-04** — Construir tabla y formularios, con contraseña inicial y controles de estado.
  - Requisitos: AUTH-03, AUTH-13.
  - Aceptación: UI role guard y error no expone password.
- [x] **T-003-05** — Probar regresión y registrar cierre parcial con dependencia 005.
  - Requisitos: AUTH-03, AUTH-10, AUTH-11.
  - Aceptación: Tests equipo pasan; diferidos identificados.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-003-01 | `test_team.TeamAccessTests`, `TeamCreateTests`, `TeamEditTests`, `TeamResetPasswordTests` | Comercial y `is_staff`/`is_superuser` sin rol admin → 403 en GET y POST de las 6 rutas; anónimo → login. Alta con rol válido, email normalizado, hash y validadores; duplicados case-insensitive de usuario/email rechazados; contraseña no se devuelve en la respuesta. |
| T-003-02 | `TeamActivationTests` | Auto-desactivación rechazada (AUTH-10); último admin activo protegido en servicio transaccional con bloqueo de filas en orden consistente (AUTH-11); reactivación; GET no muta; CSRF exigido; reset invalida sesiones previas de la cuenta (AUTH-13); sin rutas de borrado ni cambio de rol. |
| T-003-03 | `test_auth_12_sales_deactivation_blocked_until_portfolio_check_exists` | Desactivar comerciales queda **bloqueado** con mensaje explícito hasta SPEC-005. AUTH-12 **no** se marca como completo aquí. |
| T-003-04 | E2E `TeamManagementFlowTests` + capturas | Tabla y formularios fieles al diseño; diálogo nativo de confirmación (Escape, foco) con página de confirmación como fallback sin JS. |
| T-003-05 | `manage.py test apps` · `manage.py test tests.e2e --tag e2e` · `ruff` · `check` · `makemigrations --check` | 88 tests OK · 7 E2E OK · sin errores · sin cambios de migración. |

Integraciones diferidas a SPEC-005: AUTH-12 (desactivar comercial sin cartera), columnas de cartera (clientes, activas, ganadas) y asignación de clientes desde el equipo.

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
