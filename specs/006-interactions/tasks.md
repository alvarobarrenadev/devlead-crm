# Tareas SPEC-006 — Interacciones e historial
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [ ] **T-006-01** — Crear modelo, form, validaciones y tests.
  - Requisitos: INT-01, INT-02, INT-03, INT-04.
  - Aceptación: Cliente válido, tipo/descripcion y fechas; autor/cliente inmutables.
- [ ] **T-006-02** — Implementar vistas scopeadas y permisos de autoría.
  - Requisitos: INT-06, INT-07, INT-08, CLI-08, CLI-09.
  - Aceptación: GET/POST ajeno 404, otro autor visible 403 escritura, reasignación preserva autor.
- [ ] **T-006-03** — Timeline, última interacción y actividad empresa.
  - Requisitos: INT-05, INT-09, INT-10, INT-11, INT-13, CLI-12.
  - Aceptación: Nota no cuenta, edit/delete recalculan, orden estable y status igual.
- [ ] **T-006-04** — Borrado con confirmación y prueba cascada cliente-interacción; dejar integración SET_NULL a 007.
  - Requisitos: CLI-10, CLI-11, INT-12.
  - Aceptación: No huérfano de Interaction; seguimiento no disponible todavía.
- [ ] **T-006-05** — Probar regresión, búsqueda/orden last_contact y revisar UI.
  - Requisitos: INT-01, INT-06, INT-10.
  - Aceptación: Pruebas A/B/admin y fechas, integración 005 cerrada.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| — | No ejecutado | Pendiente |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
