# Tareas SPEC-006 — Interacciones e historial
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-006-01** — Crear modelo, form, validaciones y tests.
  - Requisitos: INT-01, INT-02, INT-03, INT-04.
  - Aceptación: Cliente válido, tipo/descripcion y fechas; autor/cliente inmutables.
- [x] **T-006-02** — Implementar vistas scopeadas y permisos de autoría.
  - Requisitos: INT-06, INT-07, INT-08, CLI-08, CLI-09.
  - Aceptación: GET/POST ajeno 404, otro autor visible 403 escritura, reasignación preserva autor.
- [x] **T-006-03** — Timeline, última interacción y actividad empresa.
  - Requisitos: INT-05, INT-09, INT-10, INT-11, INT-13, CLI-12.
  - Aceptación: Nota no cuenta, edit/delete recalculan, orden estable y status igual.
- [x] **T-006-04** — Borrado con confirmación y prueba cascada cliente-interacción; dejar integración SET_NULL a 007.
  - Requisitos: CLI-10, CLI-11, INT-12.
  - Aceptación: No huérfano de Interaction; seguimiento no disponible todavía.
- [x] **T-006-05** — Probar regresión, búsqueda/orden last_contact y revisar UI.
  - Requisitos: INT-01, INT-06, INT-10.
  - Aceptación: Pruebas A/B/admin y fechas, integración 005 cerrada.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-006-01 | `makemigrations interactions` · `InteractionModelTests`, `InteractionCreateTests` | `interactions.0001_initial` (CASCADE cliente, PROTECT autor, checks de tipo/descripción, índice cliente+fecha). Cliente ajeno/inexistente no crea (INT-01); autor = usuario autenticado y no manipulable (INT-02); descripción en blanco y tipo inválido rechazados (INT-03); futuro rechazado, presente/pasado aceptados e interpretados en Europe/Madrid (INT-04). |
| T-006-02 | `InteractionAuthorshipTests` | Autor edita la suya sin cambiar cliente/autor; tras A→B: A 404 en edición/borrado, B ve el historial de A (CLI-09) pero recibe 403 al modificarlo (INT-06); admin edita/elimina cualquiera conservando autor (INT-07, INT-08). |
| T-006-03 | `LastContactTests`, `CompanyActivityTests` | Timeline por `occurred_at` desc + PK (INT-05); notas no cuentan (INT-09); `Max` recalculado al editar/eliminar, sin `created_at` (INT-10); «Sin contactar» (INT-11, CLI-12); estado comercial intacto (INT-13); actividad de empresa solo autorizada (COM-06). |
| T-006-04 | `test_cli_10_*`, `test_cli_11_*` | Borrar cliente elimina sus interacciones y conserva usuarios; borrado de interacción solo por POST con CSRF. SET_NULL del origen de seguimiento: en 007. |
| T-006-05 | `manage.py test apps` · E2E `InteractionFlowTests` · `ruff` · `check` · `makemigrations --check` | 196 tests OK · 13 E2E OK · orden por último contacto con nulos al final en ambos sentidos (CLI-14) · sin errores. |

Diferido a SPEC-007: INT-12 (SET_NULL y edición sin efecto en seguimiento), alta atómica con seguimiento (FOL-03/14).

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
