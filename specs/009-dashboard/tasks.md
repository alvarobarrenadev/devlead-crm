# Tareas SPEC-009 — Dashboard
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-009-01** — Implementar consultas/KPI y gráficos, tests de fórmula y fechas.
  - Requisitos: MET-01, MET-02, MET-05, MET-06, MET-08.
  - Aceptación: 16/12/2/50% en fixture, Decimal y denominador cero, meses vacíos.
- [x] **T-009-02** — Consultas actividad/pendientes y enlaces por categoría.
  - Requisitos: MET-06, MET-07.
  - Aceptación: Hoy visible, 5 máximo cada, usuario A no ve B.
- [x] **T-009-03** — Construir dashboard, charts locales y acciones rápidas.
  - Requisitos: MET-01, MET-05, MET-07, MET-08.
  - Aceptación: Datos reales del contexto, alternativa textual, sin hardcodes.
- [x] **T-009-04** — Ejecutar pruebas y verificar layout.
  - Requisitos: MET-01, MET-02, MET-06.
  - Aceptación: Tests métricas y seguridad pasan, revisión responsive.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-009-01 | `apps/dashboard/metrics.py`; `MetricFormulaTests`, `MonthlyAcquisitionTests` (fixture 16/12/2/50 %, `Decimal` con céntimos, denominador cero, seis meses naturales con ceros, cambio de año y límites de mes en Europe/Madrid) | OK |
| T-009-02 | `DashboardViewTests` (scope A/B, admin global, reabrir quita el cierre, actividad máx. 5, pendientes máx. 5 por categoría con recuento y enlaces `?category=`) | OK |
| T-009-03 | `templates/dashboard/index.html` en `/` (sustituye la redirección temporal `core:home`); Chart.js local con `json_script` y tabla alternativa visible sin JS; acciones rápidas cliente/interacción | OK; `test_chart_data_is_json_script_and_escaped` |
| T-009-04 | `manage.py test apps` → Ran 262 tests OK; `manage.py test tests.e2e --tag e2e` → Ran 17 tests OK (incluye `test_dashboard_renders_scoped_metrics_chart_and_followups` con capturas 1440/390 y sin scroll lateral); `ruff`, `check`, `makemigrations --check` limpios | OK |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
