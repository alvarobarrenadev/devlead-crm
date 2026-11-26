# Tareas SPEC-008 — Pipeline comercial
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-008-01** — Implementar endpoint status con servicio 005 y pruebas.
  - Requisitos: PIP-01, PIP-02, PIP-03, PIP-04, PIP-05, PIP-06, PIP-08.
  - Aceptación: Estado inválido/ajeno no cambia, timestamp coherente, repetición sin cambiar fecha.
- [x] **T-008-02** — Query agrupada, filtros, Decimal y seguimiento pendiente.
  - Requisitos: PIP-07, PIP-09.
  - Aceptación: Seis columnas, sumas de resultados scopeados y fecha correcta.
- [x] **T-008-03** — Construir tablero y selectores accesibles.
  - Requisitos: PIP-07, PIP-08, PIP-09.
  - Aceptación: Cambio con y sin JS, scroll interno, filtros preservados.
- [x] **T-008-04** — Ejecutar E2E-06 y regresión.
  - Requisitos: PIP-08, PIP-09.
  - Aceptación: Pruebas de transiciones y scope pasan.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-008-01 | `StatusEndpointTests` (POST `/clients/<pk>/status/` → `apply_status`; inválido, ajeno 404, GET 405, CSRF 403, `next` local, repetición conserva `closed_at`) | OK |
| T-008-02 | `PipelineBoardTests` (seis columnas siempre, conteo y suma `Decimal` sobre `filter_clients(allow_status=False)`, filtro de comercial solo admin, `Prefetch` del pendiente) | OK |
| T-008-03 | `templates/clients/pipeline.html`, `static/css/pages/pipeline.css`; selector con autoenvío (`filters.js`) y botón «Cambiar» como alternativa sin JS; capturas 1440 y 390 | OK; seis columnas visibles a 1440, scroll interno en móvil |
| T-008-04 | `manage.py test apps` → Ran 247 tests OK; `manage.py test tests.e2e --tag e2e` → Ran 16 tests OK (E2E-06); `ruff check .`, `ruff format --check .`, `check`, `makemigrations --check --dry-run` limpios | OK |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
