# SPEC-007 — Seguimientos
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-006.
## Historia de usuario
Como comercial, quiero organizar mis próximos contactos sin duplicarlos, y conservar el historial al completar o cancelar.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| FOL-01 | Máximo un seguimiento pendiente por cliente. | Segundo pendiente viola constraint; petición duplicada sin confirmación no genera duplicado. |
| FOL-02 | Conservar cualquier número de completados/cancelados. | Crear pendiente tras cerrar anterior conserva histórico. |
| FOL-03 | Programar al registrar interacción o independientemente desde ficha/seguimientos. | Alta con/sin origen funciona; origen del mismo cliente únicamente. |
| FOL-04 | Fecha nueva o reprogramada no anterior a hoy local. | Ayer rechaza; hoy acepta; datos históricos vencen por paso del tiempo. |
| FOL-05 | Si existe pendiente, pedir confirmación explícita antes de reprogramar; comprobar ID y versión/fecha vigente. | Sin confirmar no muta ni crea interacción parcial; confirmación obsoleta se rechaza. |
| FOL-06 | Reprogramar actualiza pendiente sin duplicarlo; nueva interacción confirmada sustituye origen; reprogramación directa conserva origen. | Mismo PK y fecha nueva, origen coherente. |
| FOL-07 | Completar pendiente registra completed_at. | POST válido cambia status y timestamp; repetición no cambia timestamp. |
| FOL-08 | Cancelar pendiente conserva registro y requiere confirmación. | Estado cancelled, completed_at nulo y registro histórico accesible. |
| FOL-09 | Completados/cancelados no se reprograman ni reabren. | POST directo no cambia estado ni fecha final. |
| FOL-10 | Responsable deriva del cliente actual. | Tras reasignación solo B accede; no campo owner duplicado. |
| FOL-11 | Completar no crea automáticamente interacción. | Número de interacciones permanece igual. |
| FOL-12 | Cambios comerciales no cancelan seguimientos automáticamente. | Pasar a won/lost conserva pendiente. |
| FOL-13 | Eliminar cliente elimina seguimientos. | Cascada sin huérfanos. |
| FOL-14 | Crear interacción con seguimiento es atómico; conflictos se comunican y no guardan parcialmente. | Fecha inválida o conflicto deja ambos modelos sin cambios. |
| FOL-15 | Categorías: pendiente y fecha < hoy vencido, = hoy para hoy, > hoy próximo; completados y cancelados por estado. | Fecha local congelada prueba límites; cancelado solo filtro/historial; orden pendientes fecha asc/PK. |
| INT-12 | Eliminar interacción conserva seguimiento y desvincula origen; editar no cambia seguimiento implícitamente. | SET_NULL preserva fecha/estado; editar descripción no reprograma. |
| CLI-08 | Reasignación revoca acceso anterior de inmediato a cliente, interacciones, seguimientos y exportación. | Tras A -> B, A recibe 404, desaparece de listas y métricas. |
| CLI-09 | Nuevo responsable puede leer historial completo sin alterar autores. | B ve interacciones de A pero no puede editarlas/eliminarlas. |
| CLI-10 | Eliminar cliente autorizado elimina interacciones y seguimientos por cascada. | No quedan huérfanos; empresa y usuarios se conservan. |

## Casos límite / límites de alcance
Un solo pendiente por cliente. No cron, Celery, email ni scheduler.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
