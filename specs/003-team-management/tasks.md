# Tareas SPEC-003 — Gestión del equipo
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [ ] **T-003-01** — Crear alta/edición/reset de cuentas y forms; proteger todas vistas.
  - Requisitos: AUTH-03, AUTH-04, AUTH-05.
  - Aceptación: Admin permitido, sales 403, hash y validators, duplicados rechazados.
- [ ] **T-003-02** — Implementar activación, desactivación admin y prohibición de cambio de rol/borrado.
  - Requisitos: AUTH-10, AUTH-11, AUTH-13.
  - Aceptación: Auto/último admin bloqueados, rol manipulado no cambia, reset invalida sesiones.
- [ ] **T-003-03** — Definir integración diferida en 005; bloquear desactivación sales hasta implementar comprobación de cartera.
  - Requisitos: AUTH-12.
  - Aceptación: No acción insegura; requisito AUTH-12 no se marca completo en 003.
- [ ] **T-003-04** — Construir tabla y formularios, con contraseña inicial y controles de estado.
  - Requisitos: AUTH-03, AUTH-13.
  - Aceptación: UI role guard y error no expone password.
- [ ] **T-003-05** — Probar regresión y registrar cierre parcial con dependencia 005.
  - Requisitos: AUTH-03, AUTH-10, AUTH-11.
  - Aceptación: Tests equipo pasan; diferidos identificados.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| — | No ejecutado | Pendiente |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
