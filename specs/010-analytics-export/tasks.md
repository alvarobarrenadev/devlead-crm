# Tareas SPEC-010 — Estadísticas y exportación
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-010-01** — Implementar periodos y agregaciones con tests de límites y scope.
  - Requisitos: MET-02, MET-03, MET-04, MET-05, MET-06, MET-08.
  - Aceptación: Mes/trimestre/año cambian datos correctos; actuales independientes; 0% y Decimal.
- [x] **T-010-02** — Crear vista y gráficos de analítica con labels y filtro.
  - Requisitos: MET-03, MET-04, MET-05, MET-06, MET-08.
  - Aceptación: Periodos reales, rendimiento admin únicamente, alternativas accesibles.
- [x] **T-010-03** — Implementar exportación y pruebas parser/seguridad.
  - Requisitos: CSV-01, CSV-02, CSV-03.
  - Aceptación: Todos los resultados autorizados ordenados, BOM/; y fórmula neutralizada.
- [x] **T-010-04** — Verificar reasignación y ausencia de fugas en todas métricas/CSV.
  - Requisitos: MET-06, CSV-01.
  - Aceptación: Antiguo responsable pierde acceso, nuevo lo obtiene; filtros manipulados no exponen datos.
- [x] **T-010-05** — Ejecutar E2E-09 y regresión.
  - Requisitos: MET-03, CSV-01, CSV-03.
  - Aceptación: Tests y revisión de accesibilidad documentados.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-010-01 | `apps/dashboard/periods.py` (mes/trimestre/año naturales en Europe/Madrid, `[inicio, siguiente inicio)`) y `metrics.period_metrics`/`acquisition_in_period`/`performance_by_sales`; `PeriodTests`, `PeriodMetricTests` | OK |
| T-010-02 | `/analytics/` con `?period=` (inválido → mes), KPIs del periodo, gráfico por día o mes con tabla alternativa, servicios y estados etiquetados como actuales, rendimiento por comercial solo admin; `AnalyticsViewTests` | OK |
| T-010-03 | `apps/clients/export.py` + GET `/clients/export/` reutilizando `filter_clients` sin paginar; BOM, `;`, cabeceras exactas, `dd/mm/aaaa`, `12500,50`, `neutralize_formula`; `ExportTests` (parseo con `csv.reader`) | OK |
| T-010-04 | `test_csv_01_manipulated_owner_filter_and_reassignment`, `test_met_06_admin_performance_follows_current_assignment`, `test_met_06_sales_scope_and_no_performance_table` | OK; filtros manipulados no exponen datos ajenos |
| T-010-05 | `manage.py test apps` → Ran 279 tests OK; `manage.py test tests.e2e --tag e2e` → Ran 18 tests OK (E2E-09: cambio de periodo, descarga filtrada, fórmula neutralizada, capturas 1440/390 sin scroll lateral); `ruff`, `check`, `makemigrations --check` limpios | OK |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
