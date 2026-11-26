# Tareas SPEC-010 — Estadísticas y exportación
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [ ] **T-010-01** — Implementar periodos y agregaciones con tests de límites y scope.
  - Requisitos: MET-02, MET-03, MET-04, MET-05, MET-06, MET-08.
  - Aceptación: Mes/trimestre/año cambian datos correctos; actuales independientes; 0% y Decimal.
- [ ] **T-010-02** — Crear vista y gráficos de analítica con labels y filtro.
  - Requisitos: MET-03, MET-04, MET-05, MET-06, MET-08.
  - Aceptación: Periodos reales, rendimiento admin únicamente, alternativas accesibles.
- [ ] **T-010-03** — Implementar exportación y pruebas parser/seguridad.
  - Requisitos: CSV-01, CSV-02, CSV-03.
  - Aceptación: Todos los resultados autorizados ordenados, BOM/; y fórmula neutralizada.
- [ ] **T-010-04** — Verificar reasignación y ausencia de fugas en todas métricas/CSV.
  - Requisitos: MET-06, CSV-01.
  - Aceptación: Antiguo responsable pierde acceso, nuevo lo obtiene; filtros manipulados no exponen datos.
- [ ] **T-010-05** — Ejecutar E2E-09 y regresión.
  - Requisitos: MET-03, CSV-01, CSV-03.
  - Aceptación: Tests y revisión de accesibilidad documentados.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| — | No ejecutado | Pendiente |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
