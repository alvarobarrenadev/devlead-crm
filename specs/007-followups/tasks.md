# Tareas SPEC-007 — Seguimientos
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [ ] **T-007-01** — Crear modelo/migración/constraints y tests DB.
  - Requisitos: FOL-01, FOL-02, FOL-13, FOL-14, INT-12, CLI-10.
  - Aceptación: Segundo pendiente bloqueado; cascada y SET_NULL verificados.
- [ ] **T-007-02** — Implementar programación y reprogramación atómica con confirmación.
  - Requisitos: FOL-03, FOL-04, FOL-05, FOL-06, FOL-14.
  - Aceptación: Fecha pasada/obsoleta sin mutación, origen válido y sin duplicado.
- [ ] **T-007-03** — Implementar completar/cancelar y reglas terminales.
  - Requisitos: FOL-07, FOL-08, FOL-09, FOL-11, FOL-12.
  - Aceptación: Timestamps, repetición idempotente, status comercial independiente.
- [ ] **T-007-04** — Implementar scope, filtros, categorías, ficha y acciones.
  - Requisitos: FOL-10, FOL-15, CLI-08, CLI-09.
  - Aceptación: Límites hoy, acceso A/B tras reasignación y vistas sin registros ajenos.
- [ ] **T-007-05** — Integrar alta interacción con seguimiento y confirmación.
  - Requisitos: FOL-03, FOL-05, FOL-14, INT-12.
  - Aceptación: Transacción fallida no crea interacción; edición no altera seguimiento.
- [ ] **T-007-06** — Ejecutar E2E-04/05, regresiones y cerrar dependencias.
  - Requisitos: FOL-01, FOL-14, FOL-15.
  - Aceptación: Tests y registros reales; no afirmar concurrencia PostgreSQL si no probado.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| — | No ejecutado | Pendiente |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
