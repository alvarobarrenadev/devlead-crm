# Tareas SPEC-005 — Clientes, cartera y búsqueda
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [ ] **T-005-01** — Crear modelo, constraints, servicio estado y tests de transiciones/valores.
  - Requisitos: CLI-01, CLI-02, CLI-03, CLI-04, CLI-05, CLI-06, PIP-01, PIP-02, PIP-03, PIP-04, PIP-05, PIP-06.
  - Aceptación: Decimal, contacto obligatorio, estado/closed_at coherente y todos los cambios probados.
- [ ] **T-005-02** — Implementar scope, autoasignación, reasignación y desactivación transaccional.
  - Requisitos: CLI-01, CLI-07, CLI-08, CLI-09, AUTH-12.
  - Aceptación: A/B/admin/inactivo; rechazo de owner manipulado y desactivación con cartera.
- [ ] **T-005-03** — CRUD views/forms y confirmación.
  - Requisitos: CLI-10, CLI-11, CLI-12.
  - Aceptación: GET no muta, objeto ajeno 404, borrado preserva Company/User; cascadas se verifican al existir modelos.
- [ ] **T-005-04** — Crear búsqueda/orden/filtros/paginación reutilizables.
  - Requisitos: CLI-13, CLI-14.
  - Aceptación: Búsqueda full name, 9 registros, query inválida segura; sort último contacto se conecta 006.
- [ ] **T-005-05** — Cerrar integración empresas y equipo: scope, agregados, PROTECT, orden count, contadores.
  - Requisitos: COM-05, COM-06, COM-07, COM-08, COM-09.
  - Aceptación: Empresa compartida solo muestra datos autorizados; asignación y desactivación de 003 verificadas.
- [ ] **T-005-06** — Diseñar ficha y lista según HTML; preparar integración historial.
  - Requisitos: CLI-08, CLI-09, CLI-12.
  - Aceptación: Vista autorizada y notas, Sin contactar; no estado demo.
- [ ] **T-005-07** — Ejecutar tests, E2E-02/03/07/08 y revisar cierre.
  - Requisitos: CLI-01, CLI-07, COM-05, AUTH-12.
  - Aceptación: Registrar dependencias de cascada/historial y last_contact para 006/007.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| — | No ejecutado | Pendiente |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
