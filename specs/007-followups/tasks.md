# Tareas SPEC-007 — Seguimientos
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-007-01** — Crear modelo/migración/constraints y tests DB.
  - Requisitos: FOL-01, FOL-02, FOL-13, FOL-14, INT-12, CLI-10.
  - Aceptación: Segundo pendiente bloqueado; cascada y SET_NULL verificados.
- [x] **T-007-02** — Implementar programación y reprogramación atómica con confirmación.
  - Requisitos: FOL-03, FOL-04, FOL-05, FOL-06, FOL-14.
  - Aceptación: Fecha pasada/obsoleta sin mutación, origen válido y sin duplicado.
- [x] **T-007-03** — Implementar completar/cancelar y reglas terminales.
  - Requisitos: FOL-07, FOL-08, FOL-09, FOL-11, FOL-12.
  - Aceptación: Timestamps, repetición idempotente, status comercial independiente.
- [x] **T-007-04** — Implementar scope, filtros, categorías, ficha y acciones.
  - Requisitos: FOL-10, FOL-15, CLI-08, CLI-09.
  - Aceptación: Límites hoy, acceso A/B tras reasignación y vistas sin registros ajenos.
- [x] **T-007-05** — Integrar alta interacción con seguimiento y confirmación.
  - Requisitos: FOL-03, FOL-05, FOL-14, INT-12.
  - Aceptación: Transacción fallida no crea interacción; edición no altera seguimiento.
- [x] **T-007-06** — Ejecutar E2E-04/05, regresiones y cerrar dependencias.
  - Requisitos: FOL-01, FOL-14, FOL-15.
  - Aceptación: Tests y registros reales; no afirmar concurrencia PostgreSQL si no probado.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-007-01 | `manage.py makemigrations followups` → `0001_initial` (UniqueConstraint parcial `followups_one_pending_per_client`, checks de estado y `completed_at`, índice `(status, due_date)`); `FollowUpModelTests` | OK; `makemigrations --check --dry-run` → No changes detected |
| T-007-02 | `FollowUpServiceTests` (`schedule`/`reschedule` con `select_for_update`, versión optimista y savepoint ante `IntegrityError`) | OK |
| T-007-03 | `test_fol_07_*`, `test_fol_08_*`, `test_fol_09_*`, `test_fol_11_*`, `test_fol_12_*` | OK |
| T-007-04 | `FollowUpViewTests`, `ClientDetailFollowUpTests` (categorías con fecha congelada 26/11/2026 Europe/Madrid, rango inclusivo, 404 ajeno, acceso tras reasignación) | OK |
| T-007-05 | `InteractionWithFollowUpViewTests` (alta con fecha, confirmación sin guardar, fecha inválida sin interacción, edición sin tocar seguimiento) | OK |
| T-007-06 | `manage.py test apps` → Ran 233 tests OK; `manage.py test tests.e2e --tag e2e` → Ran 15 tests OK (E2E-04, E2E-05, E2E-07 completo); `ruff check .` y `ruff format --check .` limpios; `manage.py check` sin incidencias | OK. Concurrencia real en PostgreSQL no probada (solo SQLite); la constraint parcial es la última defensa |
| Revisión visual | Capturas 1440 (ficha con seguimiento, listado, confirmación) y 390 (listado) | Corregido desbordamiento horizontal en móvil de todas las tablas (`.table-wrap` con `position: relative`) |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
