# Tareas SPEC-005 — Clientes, cartera y búsqueda
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-005-01** — Crear modelo, constraints, servicio estado y tests de transiciones/valores.
  - Requisitos: CLI-01, CLI-02, CLI-03, CLI-04, CLI-05, CLI-06, PIP-01, PIP-02, PIP-03, PIP-04, PIP-05, PIP-06.
  - Aceptación: Decimal, contacto obligatorio, estado/closed_at coherente y todos los cambios probados.
- [x] **T-005-02** — Implementar scope, autoasignación, reasignación y desactivación transaccional.
  - Requisitos: CLI-01, CLI-07, CLI-08, CLI-09, AUTH-12.
  - Aceptación: A/B/admin/inactivo; rechazo de owner manipulado y desactivación con cartera.
- [x] **T-005-03** — CRUD views/forms y confirmación.
  - Requisitos: CLI-10, CLI-11, CLI-12.
  - Aceptación: GET no muta, objeto ajeno 404, borrado preserva Company/User; cascadas se verifican al existir modelos.
- [x] **T-005-04** — Crear búsqueda/orden/filtros/paginación reutilizables.
  - Requisitos: CLI-13, CLI-14.
  - Aceptación: Búsqueda full name, 9 registros, query inválida segura; sort último contacto se conecta 006.
- [x] **T-005-05** — Cerrar integración empresas y equipo: scope, agregados, PROTECT, orden count, contadores.
  - Requisitos: COM-05, COM-06, COM-07, COM-08, COM-09.
  - Aceptación: Empresa compartida solo muestra datos autorizados; asignación y desactivación de 003 verificadas.
- [x] **T-005-06** — Diseñar ficha y lista según HTML; preparar integración historial.
  - Requisitos: CLI-08, CLI-09, CLI-12.
  - Aceptación: Vista autorizada y notas, Sin contactar; no estado demo.
- [x] **T-005-07** — Ejecutar tests, E2E-02/03/07/08 y revisar cierre.
  - Requisitos: CLI-01, CLI-07, COM-05, AUTH-12.
  - Aceptación: Registrar dependencias de cascada/historial y last_contact para 006/007.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-005-01 | `manage.py makemigrations clients` · `test_models` | `clients.0001_initial` con checks de estado, servicio, `closed_at`⇔estado, email-o-teléfono, valor ≥ 0 y nombres; índices previstos; PROTECT en responsable y empresa. Regla única `resolve_closed_at` + `apply_status` (PIP-02..06, CLI-06), con `timezone.now` parcheado. |
| T-005-02 | `test_views.ClientObjectPermissionTests`, `test_portfolio.ReassignmentTests`, `SalesDeactivationTests` | `visible_clients` central; sales autoasignado y `assigned_to` manipulado ignorado; admin solo puede elegir comerciales activos (inactivo/admin/ausente rechazados, revalidado en servicio dentro de la transacción); reasignación revoca acceso inmediato (A 404, B 200, CLI-08); AUTH-12 bloquea con cliente cerrado y permite tras reasignar. |
| T-005-03 | `ClientCreateTests`, `ClientEditDeleteTests` | GET no muta; objeto ajeno 404 en GET/POST; borrado con confirmación POST y CSRF; empresa y usuario se conservan. Cascadas de interacciones/seguimientos: se verifican en 006/007. |
| T-005-04 | `ClientListingTests` | Búsqueda por nombre, apellidos, nombre completo, email y empresa sin distinguir mayúsculas **ni tildes en mayúscula** (`CaseFold`, SQLite y PostgreSQL); filtros intersectados; filtro de comercial solo admin; 9 → 8 + 1; orden por defecto creación desc + PK; `sort` inválido → valor por defecto. Orden por último contacto: se conecta en 006. |
| T-005-05 | `test_portfolio.CompanyScopeTests` | COM-05 (empresa ajena 404), COM-06/08 (empresa compartida: A ve solo su contacto y su suma), COM-07 (PROTECT con mensaje y borrado tras desvincular), COM-09 (orden por número de clientes con desempate PK), COM-03. Equipo: contadores de cartera y asignación masiva. |
| T-005-06 | E2E + capturas 1440 | Lista, ficha (panel a ancho completo), formulario en paneles, ficha de empresa con KPIs y contactos autorizados. «Sin contactar» hasta 006; sin botones ni datos ficticios. |
| T-005-07 | `manage.py test apps` · E2E-02/03/07/08 · `ruff` · `check` · `makemigrations --check` | 173 tests OK · 12 E2E OK · sin errores · sin cambios. |

Diferidos registrados: cascada cliente→interacciones/seguimientos (006/007), historial visible para el nuevo responsable (CLI-09, 006), `last_contact` y su orden (006), E2E-07 completo con historial (007), métricas y CSV tras reasignación (010).

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
