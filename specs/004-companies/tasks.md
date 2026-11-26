# Tareas SPEC-004 — Gestión de empresas
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [ ] **T-004-01** — Crear modelo, migración y forms.
  - Requisitos: COM-01, COM-02, COM-03, COM-04.
  - Aceptación: Validación, empresa vacía, ausencia de owner.
- [ ] **T-004-02** — Implementar CRUD admin y confirmación POST.
  - Requisitos: COM-01, COM-07.
  - Aceptación: Sales 403 en mutaciones, GET no elimina; política PROTECT se valida en 005.
- [ ] **T-004-03** — Implementar búsqueda/filtro/orden nombre y paginación.
  - Requisitos: COM-09.
  - Aceptación: 8/pág, filtros persistentes; orden count completo en 005.
- [ ] **T-004-04** — Preparar ficha/tabla y registrar integración 005/006.
  - Requisitos: COM-07, COM-08, COM-09.
  - Aceptación: Sin contar contactos inexistentes; sin acceso comercial a empresas no vinculadas.
- [ ] **T-004-05** — Probar y registrar cierre parcial.
  - Requisitos: COM-01, COM-02, COM-04.
  - Aceptación: Tests Company, permisos y render; tareas dependientes pendientes.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| — | No ejecutado | Pendiente |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
