# Matriz de trazabilidad
Estado inicial: criterios previstos, ninguna prueba ejecutada. Cada fila enlaza las tareas que citan directamente el requisito. Durante desarrollo añadir nombres reales de tests/resultados; no inventar cobertura.
## Requisitos del máster (PDF, página 7)
| ID académico | Requisito | Trazabilidad |
|---|---|---|
| MASTER-01 | CRUD de clientes | SPEC-005, CLI-01..12 |
| MASTER-02 | CRUD de interacciones | SPEC-006, INT-01..13 |
| MASTER-03 | Relación comerciales/clientes | SPEC-003/005/007, CLI-01/07/08/09, AUTH-12 |
| MASTER-04 | Buscador nombre/email/empresa | SPEC-005, CLI-13/14 |
| MASTER-05 | Extra estadísticas | SPEC-009/010, MET-01..08 |
| MASTER-06 | Extra Excel o CSV (CSV elegido) | SPEC-010, CSV-01..03 |

## Requisitos funcionales y técnicos
| ID | Tareas previstas | Criterio verificable | Estado |
|---|---|---|---|
| AUTH-01 | [T-002-01](../specs/002-authentication/tasks.md), [T-002-04](../specs/002-authentication/tasks.md) | GET/POST a ruta de registro no disponible; anónimo no crea usuarios. | Hecho — `RegistrationTests` |
| AUTH-02 | [T-002-01](../specs/002-authentication/tasks.md), [T-002-04](../specs/002-authentication/tasks.md), [T-002-05](../specs/002-authentication/tasks.md) | Credenciales válidas (incluida variante de mayúsculas) autentican; inválidas no. | Hecho — `LoginTests`, E2E-01 |
| AUTH-03 | [T-003-01](../specs/003-team-management/tasks.md), [T-003-04](../specs/003-team-management/tasks.md), [T-003-05](../specs/003-team-management/tasks.md) | Comercial recibe 403 en GET y POST; admin crea cuenta con rol válido. | Hecho — `TeamAccessTests`, `TeamCreateTests`, E2E team |
| AUTH-04 | [T-002-02](../specs/002-authentication/tasks.md), [T-003-01](../specs/003-team-management/tasks.md) | Variantes de mayúsculas y campos vacíos son rechazados; constraint evita duplicados directos. | Hecho — `test_models`, `ProfileTests`, `TeamCreateTests`, `TeamEditTests` |
| AUTH-05 | [T-002-01](../specs/002-authentication/tasks.md), [T-002-03](../specs/002-authentication/tasks.md), [T-003-01](../specs/003-team-management/tasks.md) | check_password funciona, BD no contiene texto plano; contraseña débil rechazada. | Hecho — `PasswordChangeTests`, `TeamCreateTests`, `TeamResetPasswordTests` |
| AUTH-06 | [T-002-01](../specs/002-authentication/tasks.md) | Desactivar cuenta sin cartera; siguiente petición de sesión previa redirige a login. | Hecho — `test_auth_06_*` |
| AUTH-07 | [T-002-01](../specs/002-authentication/tasks.md), [T-002-04](../specs/002-authentication/tasks.md) | GET y POST protegidos redirigen a login sin filtrar datos. | Hecho — `AnonymousAccessTests` |
| AUTH-08 | [T-002-02](../specs/002-authentication/tasks.md), [T-002-03](../specs/002-authentication/tasks.md), [T-002-05](../specs/002-authentication/tasks.md) | POST manipulado no modifica rol ni usuario ajeno; cambio válido mantiene sesión. | Hecho — `ProfileTests`, `PasswordChangeTests` |
| AUTH-09 | [T-002-03](../specs/002-authentication/tasks.md), [T-002-05](../specs/002-authentication/tasks.md) | GET no cierra sesión; POST válido la cierra; CSRF ausente devuelve 403. | Hecho — `LogoutTests`, E2E-01 |
| AUTH-10 | [T-003-02](../specs/003-team-management/tasks.md), [T-003-05](../specs/003-team-management/tasks.md) | POST de auto-desactivación rechazado. | Hecho — `test_auth_10_*` |
| AUTH-11 | [T-003-02](../specs/003-team-management/tasks.md), [T-003-05](../specs/003-team-management/tasks.md) | Operación rechazada; permanece al menos uno. | Hecho — `test_auth_11_*` (servicio) |
| AUTH-12 | [T-003-03](../specs/003-team-management/tasks.md), [T-005-02](../specs/005-clients/tasks.md), [T-005-07](../specs/005-clients/tasks.md) | Con cualquier cliente se rechaza; tras reasignar todos se permite. | Hecho — `test_auth_12_*` (servicio y vista) |
| AUTH-13 | [T-003-02](../specs/003-team-management/tasks.md), [T-003-04](../specs/003-team-management/tasks.md) | No ruta de borrado/rol; reset invalida sesiones previas de la cuenta y autoría se conserva. | Hecho — `TeamEditTests`, `TeamResetPasswordTests`, `test_auth_13_*` |
| CLI-01 | [T-005-01](../specs/005-clients/tasks.md), [T-005-02](../specs/005-clients/tasks.md), [T-005-07](../specs/005-clients/tasks.md) | Admin elige comercial activo; manipular assigned_to como sales no cambia propietario; inactivo/admin rechazado. | Hecho — `ClientCreateTests`, `ReassignmentTests`, E2E-02 |
| CLI-02 | [T-005-01](../specs/005-clients/tasks.md) | Alta sin empresa y alta con empresa existente funcionan; ID inexistente rechazado. | Hecho — `test_cli_02_*` |
| CLI-03 | [T-005-01](../specs/005-clients/tasks.md) | 0 y 12,34 válidos; negativo, exceso de precisión o rango rechazados. | Hecho — `test_cli_03_decimal_values` |
| CLI-04 | [T-005-01](../specs/005-clients/tasks.md) | Ambos medios vacíos o email inválido rechazan; solo teléfono válido acepta. | Hecho — `test_cli_04_contact_rules`, constraint |
| CLI-05 | [T-005-01](../specs/005-clients/tasks.md) | Dos clientes distintos pueden compartir email. | Hecho — `test_cli_05_*` |
| CLI-06 | [T-005-01](../specs/005-clients/tasks.md) | Alta por defecto new sin closed_at; alta won con closed_at. | Hecho — `test_cli_06_*` |
| CLI-07 | [T-005-02](../specs/005-clients/tasks.md), [T-005-07](../specs/005-clients/tasks.md) | Comercial no puede reasignar mediante formulario o POST directo. | Hecho — `test_cli_07_*`, E2E-07 |
| CLI-08 | [T-005-02](../specs/005-clients/tasks.md), [T-005-06](../specs/005-clients/tasks.md), [T-006-02](../specs/006-interactions/tasks.md), [T-007-04](../specs/007-followups/tasks.md) | Tras A -> B, A recibe 404, desaparece de listas y métricas. | Hecho — cliente/listas, interacciones, seguimientos (`test_cli_08_*`, `test_cli_08_fol_10_*`, E2E-07), métricas (`test_met_06_admin_performance_follows_current_assignment`) y CSV (`test_csv_01_manipulated_owner_filter_and_reassignment`) |
| CLI-09 | [T-005-02](../specs/005-clients/tasks.md), [T-005-06](../specs/005-clients/tasks.md), [T-006-02](../specs/006-interactions/tasks.md), [T-007-04](../specs/007-followups/tasks.md) | B ve interacciones de A pero no puede editarlas/eliminarlas. | Hecho — `test_cli_08_cli_09_int_06_int_08_*`, E2E interacciones |
| CLI-10 | [T-005-03](../specs/005-clients/tasks.md), [T-006-04](../specs/006-interactions/tasks.md), [T-007-01](../specs/007-followups/tasks.md) | No quedan huérfanos; empresa y usuarios se conservan. | Hecho — `test_cli_10_*` (interacciones), `test_fol_13_cli_10_client_delete_cascades` |
| CLI-11 | [T-005-03](../specs/005-clients/tasks.md), [T-006-04](../specs/006-interactions/tasks.md) | GET no borra; POST autorizado y confirmado borra. | Hecho — `test_cli_11_*` |
| CLI-12 | [T-005-03](../specs/005-clients/tasks.md), [T-005-06](../specs/005-clients/tasks.md), [T-006-03](../specs/006-interactions/tasks.md) | Cliente nuevo muestra Sin contactar. | Hecho — `test_cli_12_*`, `test_int_11_*` |
| CLI-13 | [T-005-04](../specs/005-clients/tasks.md) | Búsqueda parcial y nombre completo coinciden solo dentro de scope; combinaciones se intersectan. | Hecho — `test_cli_13_*`, E2E-03 |
| CLI-14 | [T-005-04](../specs/005-clients/tasks.md) | 9 registros muestran 8+1; filtros persisten y orden estable; query inválida usa default seguro. | Hecho — `ClientListingTests`, `test_cli_14_sort_by_last_contact_*` |
| COM-01 | [T-004-01](../specs/004-companies/tasks.md), [T-004-02](../specs/004-companies/tasks.md), [T-004-05](../specs/004-companies/tasks.md) | Comercial 403 en acciones de gestión. | Hecho — `test_com_01_*`, `CompanyCrudTests` |
| COM-02 | [T-004-01](../specs/004-companies/tasks.md), [T-004-05](../specs/004-companies/tasks.md) | Empresa vacía válida y visible a admin. | Hecho — `test_com_02_*` |
| COM-03 | [T-004-01](../specs/004-companies/tasks.md) | Cambiar asociación no cambia otros clientes. | Hecho — `test_com_03_*` |
| COM-04 | [T-004-01](../specs/004-companies/tasks.md), [T-004-05](../specs/004-companies/tasks.md) | No campo owner en modelo/formulario/listado. | Hecho — `test_com_04_*` |
| COM-05 | [T-005-05](../specs/005-clients/tasks.md), [T-005-07](../specs/005-clients/tasks.md) | Empresa ajena da 404; selector mínimo de CLI-02 es excepción explícita. | Hecho — `test_com_05_*`, E2E-08 |
| COM-06 | [T-005-05](../specs/005-clients/tasks.md) | A ve su contacto, no contacto ni actividad de B. | Hecho — `test_com_06_*` (contactos y actividad) |
| COM-07 | [T-004-02](../specs/004-companies/tasks.md), [T-004-04](../specs/004-companies/tasks.md), [T-005-05](../specs/005-clients/tasks.md) | PROTECT y error amable; eliminar después de desvincular permitido. | Hecho — `test_com_07_*` |
| COM-08 | [T-004-04](../specs/004-companies/tasks.md), [T-005-05](../specs/005-clients/tasks.md) | Empresa compartida: total de A excluye valor de B. | Hecho — `test_com_06_and_com_08_*` |
| COM-09 | [T-004-03](../specs/004-companies/tasks.md), [T-004-04](../specs/004-companies/tasks.md), [T-005-05](../specs/005-clients/tasks.md) | Orden y recuentos respetan scope, filtros y desempate PK. | Hecho — `CompanyListingTests`, `test_com_09_*` |
| INT-01 | [T-006-01](../specs/006-interactions/tasks.md), [T-006-05](../specs/006-interactions/tasks.md) | POST con cliente ajeno o inexistente no crea registro. | Hecho — `test_int_01_*` |
| INT-02 | [T-006-01](../specs/006-interactions/tasks.md) | Manipular autor/cliente no altera relaciones. | Hecho — `test_int_02_*`, `test_int_06_author_*` |
| INT-03 | [T-006-01](../specs/006-interactions/tasks.md) | Whitespace y tipo inválido rechazados. | Hecho — `test_int_03_*` |
| INT-04 | [T-006-01](../specs/006-interactions/tasks.md) | Futuro rechazado; pasado y presente aceptados con zona correcta. | Hecho — `test_int_04_*` |
| INT-05 | [T-006-03](../specs/006-interactions/tasks.md) | Registro retroactivo aparece en posición cronológica. | Hecho — `test_int_05_*` |
| INT-06 | [T-006-02](../specs/006-interactions/tasks.md), [T-006-05](../specs/006-interactions/tasks.md) | Interacción de otro autor visible pero escritura 403; cliente ajeno 404. | Hecho — `test_cli_08_cli_09_int_06_int_08_*` |
| INT-07 | [T-006-02](../specs/006-interactions/tasks.md) | Admin modifica interacción de otro autor sin cambiar autor. | Hecho — `test_int_07_*` |
| INT-08 | [T-006-02](../specs/006-interactions/tasks.md) | A sigue figurando como autor tras A -> B. | Hecho — `test_cli_08_cli_09_int_06_int_08_*` |
| INT-09 | [T-006-03](../specs/006-interactions/tasks.md) | Solo nota no modifica último contacto. | Hecho — `test_int_09_*` |
| INT-10 | [T-006-03](../specs/006-interactions/tasks.md), [T-006-05](../specs/006-interactions/tasks.md) | Editar/eliminar última interacción recalcula y no usa created_at. | Hecho — `test_int_09_int_10_*`, `test_int_10_*` |
| INT-11 | [T-006-03](../specs/006-interactions/tasks.md) | Cliente sin contacto o solo notas muestra etiqueta. | Hecho — `test_int_11_*` |
| INT-12 | [T-006-04](../specs/006-interactions/tasks.md), [T-007-01](../specs/007-followups/tasks.md), [T-007-05](../specs/007-followups/tasks.md) | SET_NULL preserva fecha/estado; editar descripción no reprograma. | Hecho — `test_int_12_deleting_source_interaction_keeps_followup`, `test_int_12_editing_interaction_does_not_touch_followup` |
| INT-13 | [T-006-03](../specs/006-interactions/tasks.md) | Registrar llamada deja status anterior. | Hecho — `test_int_13_*` |
| FOL-01 | [T-007-01](../specs/007-followups/tasks.md), [T-007-06](../specs/007-followups/tasks.md) | Segundo pendiente viola constraint; petición duplicada sin confirmación no genera duplicado. | Hecho — `test_fol_01_second_pending_violates_constraint`, `test_fol_01_schedule_when_pending_exists_raises_conflict_without_duplicate` (SQLite; concurrencia PostgreSQL no probada) |
| FOL-02 | [T-007-01](../specs/007-followups/tasks.md) | Crear pendiente tras cerrar anterior conserva histórico. | Hecho — `test_fol_02_closed_followups_accumulate` |
| FOL-03 | [T-007-02](../specs/007-followups/tasks.md), [T-007-05](../specs/007-followups/tasks.md) | Alta con/sin origen funciona; origen del mismo cliente únicamente. | Hecho — `test_fol_03_*` (servicio, vista directa, alta con interacción), E2E-04 |
| FOL-04 | [T-007-02](../specs/007-followups/tasks.md) | Ayer rechaza; hoy acepta; datos históricos vencen por paso del tiempo. | Hecho — `test_fol_04_yesterday_rejected_today_accepted`, `test_reschedule_view_rejects_past_date_and_stale_version` |
| FOL-05 | [T-007-02](../specs/007-followups/tasks.md), [T-007-05](../specs/007-followups/tasks.md) | Sin confirmar no muta ni crea interacción parcial; confirmación obsoleta se rechaza. | Hecho — `test_fol_05_*` (sin confirmar, obsoleta, vista directa y con interacción), E2E-04 |
| FOL-06 | [T-007-02](../specs/007-followups/tasks.md) | Mismo PK y fecha nueva, origen coherente. | Hecho — `test_fol_05_fol_06_reschedule_keeps_pk_and_source_*`, `test_fol_06_confirmed_new_interaction_replaces_source_on_same_pending` |
| FOL-07 | [T-007-03](../specs/007-followups/tasks.md) | POST válido cambia status y timestamp; repetición no cambia timestamp. | Hecho — `test_fol_07_complete_sets_timestamp_and_repeat_is_idempotent`, `test_complete_requires_post_and_csrf`, E2E-05 |
| FOL-08 | [T-007-03](../specs/007-followups/tasks.md) | Estado cancelled, completed_at nulo y registro histórico accesible. | Hecho — `test_fol_08_cancel_keeps_record_without_completed_at`, `test_fol_08_cancel_get_asks_confirmation_post_cancels` |
| FOL-09 | [T-007-03](../specs/007-followups/tasks.md) | POST directo no cambia estado ni fecha final. | Hecho — `test_fol_09_final_followups_cannot_be_reopened_or_rescheduled` |
| FOL-10 | [T-007-04](../specs/007-followups/tasks.md) | Tras reasignación solo B accede; no campo owner duplicado. | Hecho — `test_fol_10_foreign_followup_is_404_on_every_action`, `test_cli_08_fol_10_access_follows_current_owner`, E2E-07 |
| FOL-11 | [T-007-03](../specs/007-followups/tasks.md) | Número de interacciones permanece igual. | Hecho — `test_fol_11_completing_does_not_create_interaction` |
| FOL-12 | [T-007-03](../specs/007-followups/tasks.md) | Pasar a won/lost conserva pendiente. | Hecho — `test_fol_12_status_change_does_not_cancel_followup` |
| FOL-13 | [T-007-01](../specs/007-followups/tasks.md) | Cascada sin huérfanos. | Hecho — `test_fol_13_cli_10_client_delete_cascades` |
| FOL-14 | [T-007-01](../specs/007-followups/tasks.md), [T-007-02](../specs/007-followups/tasks.md), [T-007-05](../specs/007-followups/tasks.md), [T-007-06](../specs/007-followups/tasks.md) | Fecha inválida o conflicto deja ambos modelos sin cambios. | Hecho — `test_fol_14_interaction_with_followup_is_atomic`, `test_fol_14_invalid_followup_date_saves_nothing`, `test_fol_05_stale_confirmation_rolls_back_interaction` |
| FOL-15 | [T-007-04](../specs/007-followups/tasks.md), [T-007-06](../specs/007-followups/tasks.md) | Fecha local congelada prueba límites; cancelado solo filtro/historial; orden pendientes fecha asc/PK. | Hecho — `test_fol_15_categories_with_local_date`, `test_fol_15_list_categories_order_and_cancelled_only_by_filter`, `test_fol_15_date_range_filter_is_inclusive_and_validated`, E2E-05 |
| PIP-01 | [T-005-01](../specs/005-clients/tasks.md), [T-008-01](../specs/008-sales-pipeline/tasks.md) | Choice inválido rechazado en formulario y DB. | Hecho — formulario y BD (`test_pip_01_*` 005), selector (`test_pip_01_invalid_status_is_rejected_without_change`) |
| PIP-02 | [T-005-01](../specs/005-clients/tasks.md), [T-008-01](../specs/008-sales-pipeline/tasks.md) | Saltar, retroceder y reabrir permitidos con autorización. | Hecho — servicio (`test_pip_02_*` 005), pipeline (`test_pip_02_pip_04_reopen_clears_closed_at_and_any_jump_is_allowed`) |
| PIP-03 | [T-005-01](../specs/005-clients/tasks.md), [T-008-01](../specs/008-sales-pipeline/tasks.md) | new -> won fija timestamp. | Hecho — servicio/formulario (005), pipeline (`test_pip_03_active_to_won_sets_closed_at`), E2E-06 |
| PIP-04 | [T-005-01](../specs/005-clients/tasks.md), [T-008-01](../specs/008-sales-pipeline/tasks.md) | won -> negotiation deja nulo. | Hecho — servicio/formulario (005), pipeline (`test_pip_02_pip_04_*`) |
| PIP-05 | [T-005-01](../specs/005-clients/tasks.md), [T-008-01](../specs/008-sales-pipeline/tasks.md) | Cambio de resultado fija nuevo timestamp. | Hecho — servicio (005), pipeline (`test_pip_05_won_to_lost_updates_closed_at`) |
| PIP-06 | [T-005-01](../specs/005-clients/tasks.md), [T-008-01](../specs/008-sales-pipeline/tasks.md) | Editar notas de won no altera cierre; POST repetido conserva fecha. | Hecho — formulario (`test_pip_06_editing_notes_keeps_closed_at`), pipeline (`test_pip_06_repeated_post_keeps_closed_at`) |
| PIP-07 | [T-008-02](../specs/008-sales-pipeline/tasks.md), [T-008-03](../specs/008-sales-pipeline/tasks.md) | Totales no incluyen otros responsables ni filas fuera de filtros. | Hecho — `test_pip_07_six_columns_always_with_scoped_counts_and_decimal_sums`, `test_pip_07_filters_apply_to_cards_and_totals`, `test_pip_07_sales_cannot_use_owner_filter` |
| PIP-08 | [T-008-01](../specs/008-sales-pipeline/tasks.md), [T-008-03](../specs/008-sales-pipeline/tasks.md), [T-008-04](../specs/008-sales-pipeline/tasks.md) | No drag and drop; POST de cliente ajeno 404. | Hecho — `test_pip_08_foreign_client_is_404_and_unchanged`, `test_pip_08_get_not_allowed_and_csrf_required`, `test_redirect_keeps_safe_next_and_ignores_external`, E2E-06 |
| PIP-09 | [T-008-02](../specs/008-sales-pipeline/tasks.md), [T-008-03](../specs/008-sales-pipeline/tasks.md), [T-008-04](../specs/008-sales-pipeline/tasks.md) | Pendiente hoy visible; completado no se muestra. | Hecho — `test_pip_09_card_shows_pending_followup_only`, E2E-06 |
| MET-01 | [T-009-01](../specs/009-dashboard/tasks.md), [T-009-03](../specs/009-dashboard/tasks.md), [T-009-04](../specs/009-dashboard/tasks.md) | Fixture con 2 ganados, 2 perdidos, 12 activos produce 16 total, 12 activos, 2 ganados, 50%. | Hecho — `test_met_01_met_02_reference_fixture_16_12_2_50`, E2E dashboard |
| MET-02 | [T-009-01](../specs/009-dashboard/tasks.md), [T-009-04](../specs/009-dashboard/tasks.md), [T-010-01](../specs/010-analytics-export/tasks.md) | 2/4=50%, cero denominador no falla; activos excluidos. | Hecho — dashboard (`test_met_01_met_02_*`, `test_met_02_*`) y periodo (`test_met_02_met_08_labels_and_invalid_period`) |
| MET-03 | [T-010-01](../specs/010-analytics-export/tasks.md), [T-010-02](../specs/010-analytics-export/tasks.md), [T-010-05](../specs/010-analytics-export/tasks.md) | Límites inicio inclusivo, siguiente inicio exclusivo; cambiar periodo cambia resultados. | Hecho — `test_met_03_natural_periods_and_fallback`, `test_met_03_boundaries_start_inclusive_next_start_exclusive`, `test_met_03_changing_period_changes_results`, E2E-09 |
| MET-04 | [T-010-01](../specs/010-analytics-export/tasks.md), [T-010-02](../specs/010-analytics-export/tasks.md) | Cambiar periodo no altera snapshot; no inferir historial. | Hecho — `test_met_04_snapshot_independent_of_period` |
| MET-05 | [T-009-01](../specs/009-dashboard/tasks.md), [T-009-03](../specs/009-dashboard/tasks.md), [T-010-01](../specs/010-analytics-export/tasks.md), [T-010-02](../specs/010-analytics-export/tasks.md) | Sin registros muestra ceros; cambio año y trimestre correcto. | Hecho — dashboard seis meses (`test_met_05_*` 009), analítica por día/mes (`test_met_05_buckets_*`, `test_met_05_daily_acquisition_with_zeros`) |
| MET-06 | [T-009-01](../specs/009-dashboard/tasks.md), [T-009-02](../specs/009-dashboard/tasks.md), [T-009-04](../specs/009-dashboard/tasks.md), [T-010-01](../specs/010-analytics-export/tasks.md), [T-010-02](../specs/010-analytics-export/tasks.md), [T-010-04](../specs/010-analytics-export/tasks.md) | A no ve filas de B ni métricas globales; reabrir elimina cierre de conteo. | Hecho — dashboard (`test_met_06_*` 009), analítica (`test_met_06_reopen_and_won_lost_switch_follow_current_status`, `test_met_06_sales_scope_and_no_performance_table`, `test_met_06_admin_performance_follows_current_assignment`), E2E-09 |
| MET-07 | [T-009-02](../specs/009-dashboard/tasks.md), [T-009-03](../specs/009-dashboard/tasks.md) | Incluye hoy, vencidos, próximos; enlace abre categoría correcta. | Hecho — `test_met_07_activity_max_five_newest_first`, `test_met_07_five_per_category_with_counts_and_links`, E2E dashboard |
| MET-08 | [T-009-01](../specs/009-dashboard/tasks.md), [T-009-03](../specs/009-dashboard/tasks.md), [T-010-01](../specs/010-analytics-export/tasks.md), [T-010-02](../specs/010-analytics-export/tasks.md) | Etiqueta/aclaración visible; Decimal y céntimos preservados. | Hecho — dashboard (`test_met_08_*`), analítica (`test_met_02_met_08_*`, `won_value` Decimal en `test_met_03_boundaries_*`) |
| CSV-01 | [T-010-03](../specs/010-analytics-export/tasks.md), [T-010-04](../specs/010-analytics-export/tasks.md), [T-010-05](../specs/010-analytics-export/tasks.md) | 9 resultados paginados exportan 9; comercial excluye ajenos. | Hecho — `test_csv_01_exports_every_filtered_row_not_just_a_page`, `test_csv_01_reuses_list_filters_and_order`, `test_csv_01_manipulated_owner_filter_and_reassignment`, E2E-09 |
| CSV-02 | [T-010-03](../specs/010-analytics-export/tasks.md) | Parseo verifica columnas, acentos, comillas, saltos, nombre y BOM. | Hecho — `test_csv_02_format_name_bom_columns_accents_quotes_newlines`, `test_csv_02_optional_fields_and_missing_last_contact_are_empty`, E2E-09 |
| CSV-03 | [T-010-03](../specs/010-analytics-export/tasks.md), [T-010-05](../specs/010-analytics-export/tasks.md) | Valores que empiezan con =,+,-,@, tab, CR/LF o espacios seguidos de fórmula no ejecutan fórmula; texto legítimo se conserva. | Hecho — `test_csv_03_formulas_neutralized_and_legit_text_kept`, E2E-09 (`=Pablo` → `'=Pablo`) |
| FND-01 | [T-001-01](../specs/001-foundation/tasks.md), [T-001-05](../specs/001-foundation/tasks.md) | Instalación limpia reproducible; versión verificada y registrada. | Hecho — versiones fijadas (ver tasks 001) |
| FND-02 | [T-001-02](../specs/001-foundation/tasks.md), [T-001-05](../specs/001-foundation/tasks.md) | check correcto y migraciones iniciales desde BD vacía, AUTH_USER_MODEL correcto. | Hecho — `apps.accounts.tests.test_models`, `SettingsTests` |
| FND-03 | [T-001-03](../specs/001-foundation/tasks.md), [T-001-05](../specs/001-foundation/tasks.md) | Layout y estilos CSS servidos directamente sin compilación; navegación de prototipo solo enlaces a vistas realmente disponibles, sin datos simulados. | Hecho — `ErrorPagesTests`, `LayoutTests`, E2E `ShellLayoutTests` |
| FND-04 | [T-001-04](../specs/001-foundation/tasks.md), [T-001-05](../specs/001-foundation/tasks.md) | CSS y recursos vendor localizables mediante staticfiles y servidos sin 404; lint pasa y comando E2E documentado; sin CDN, compilación ni runtime excluido. | Hecho — `StaticFilesTests`, E2E `FoundationSmokeTests`, ruff |
| FND-05 | [T-001-02](../specs/001-foundation/tasks.md), [T-001-05](../specs/001-foundation/tasks.md) | es-es, Europe/Madrid, USE_TZ; secrets y bases locales no versionados; errores no sensibles. | Hecho — `SettingsTests`, `.gitignore` |
| VAL-01 | [T-011-01](../specs/011-final-validation/tasks.md) | Dos ejecuciones no duplican, fechas relativas válidas y sin clientes asignados a inactivos. | Pendiente |
| VAL-02 | [T-011-02](../specs/011-final-validation/tasks.md) | Todos los criterios documentados y tests reales aprobados, sin huérfanos ni fugas. | Pendiente |
| VAL-03 | [T-011-03](../specs/011-final-validation/tasks.md) | Sin overflow global ni errores críticos; resultados y bloqueos reales registrados. | Pendiente |
| VAL-04 | [T-011-04](../specs/011-final-validation/tasks.md) | Clon limpio/instalación reproducible, comandos reales, no secretos; CSS y recursos locales cargan sin compilación; no promesa de despliegue. | Pendiente |
| VAL-05 | [T-011-05](../specs/011-final-validation/tasks.md) | Cada requisito enlazado a test/evidencia, excepciones explícitas y no marcar sin verificar. | Pendiente |

## Seguridad transversal
| ID | Prueba prevista | Fases |
|---|---|---|
| SEC-01 | IDOR GET/POST, selectores, scope métricas y CSV | 005–010, 011 |
| SEC-02 | CSRF real y ausencia de GET mutador | 002–008, 011 |
| SEC-03 | Datos XSS escapados y JSON seguro | 004–010, 011 |
| SEC-04 | Campos y sort manipulados, ORM | 003–010, 011 |
| SEC-05 | Hash, reset, sesiones inactivas | 002/003/005, 011 |
| SEC-06 | next y redirect externo rechazados | 002/008, 011 |
| SEC-07 | CSV injection y scope | 010/011 |
| SEC-08 | Secretos y datos demo | 001/011 |
| SEC-09 | Constraints y transacciones | 005–007, 011 |
| SEC-10 | Hardening y PostgreSQL | Solo si se autoriza despliegue; pendiente condicionado |
| SEC-11 | Recursos públicos y dependencias | 001/011 |

E2E-01..10 se detallan en [testing-strategy.md](testing-strategy.md), con cierre global en SPEC-011.
