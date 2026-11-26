# Tareas SPEC-004 — Gestión de empresas
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-004-01** — Crear modelo, migración y forms.
  - Requisitos: COM-01, COM-02, COM-03, COM-04.
  - Aceptación: Validación, empresa vacía, ausencia de owner.
- [x] **T-004-02** — Implementar CRUD admin y confirmación POST.
  - Requisitos: COM-01, COM-07.
  - Aceptación: Sales 403 en mutaciones, GET no elimina; política PROTECT se valida en 005.
- [x] **T-004-03** — Implementar búsqueda/filtro/orden nombre y paginación.
  - Requisitos: COM-09.
  - Aceptación: 8/pág, filtros persistentes; orden count completo en 005.
- [x] **T-004-04** — Preparar ficha/tabla y registrar integración 005/006.
  - Requisitos: COM-07, COM-08, COM-09.
  - Aceptación: Sin contar contactos inexistentes; sin acceso comercial a empresas no vinculadas.
- [x] **T-004-05** — Probar y registrar cierre parcial.
  - Requisitos: COM-01, COM-02, COM-04.
  - Aceptación: Tests Company, permisos y render; tareas dependientes pendientes.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-004-01 | `manage.py makemigrations companies` · `CompanyModelAndFormTests` | `companies.0001_initial`. Sin campo owner (COM-04); empresa vacía válida (COM-02); nombre obligatorio y recortado, no único; web solo http/https. |
| T-004-02 | `CompanyPermissionTests`, `CompanyCrudTests` | Comercial 403 en GET/POST de alta, edición y borrado (COM-01); GET de borrado no elimina, POST con CSRF sí; manejo amable de `ProtectedError` preparado (la relación PROTECT se valida en 005). XSS escapado. |
| T-004-03 | `CompanyListingTests` | 9 empresas → 8 + 1; orden por defecto nombre asc con desempate PK; `-name`; orden inválido (`__evil`, `password`…) → valor por defecto; búsqueda case-insensitive por nombre/sector; filtro de sector combinado; filtros conservados en la paginación (`{% querystring %}`). |
| T-004-04 | `test_com_05_sales_without_linked_clients_sees_no_company` | Comercial: listado vacío y ficha 404 hasta que 005 conecte clientes; no se muestran contadores de contactos inexistentes. |
| T-004-05 | `manage.py test apps` · E2E `CompanyAdminFlowTests` · `ruff` · `check` · `makemigrations --check` | 110 tests OK · 8 E2E OK · sin errores · sin cambios. Revisión visual 1440 (lista, ficha, formulario de ajustes a ancho completo). |

Integraciones diferidas a SPEC-005: COM-05/06 (scope por clientes), COM-07 (PROTECT con clientes), COM-08 (agregados autorizados) y COM-09 (orden por número de clientes). Actividad de empresa en SPEC-006.

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
