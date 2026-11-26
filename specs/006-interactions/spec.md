# SPEC-006 — Interacciones e historial
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-005.
## Historia de usuario
Como comercial, quiero registrar y consultar interacciones con mi cliente, sin editar las de otros autores.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| INT-01 | Toda interacción pertenece a cliente existente y autorizado. | POST con cliente ajeno o inexistente no crea registro. |
| INT-02 | Autor es usuario autenticado e inmutable; cliente inmutable al editar. | Manipular autor/cliente no altera relaciones. |
| INT-03 | Descripción no vacía y tipo válido obligatorios. | Whitespace y tipo inválido rechazados. |
| INT-04 | Fecha y hora de interacción no pueden ser futuras. | Futuro rechazado; pasado y presente aceptados con zona correcta. |
| INT-05 | Historial ordenado por fecha de interacción desc y PK desc. | Registro retroactivo aparece en posición cronológica. |
| INT-06 | Comercial edita/elimina solo sus interacciones de clientes actualmente asignados. | Interacción de otro autor visible pero escritura 403; cliente ajeno 404. |
| INT-07 | Admin edita/elimina cualquier interacción autorizada. | Admin modifica interacción de otro autor sin cambiar autor. |
| INT-08 | Reasignación no modifica autoría histórica. | A sigue figurando como autor tras A -> B. |
| INT-09 | Notas internas no cuentan como contacto realizado. | Solo nota no modifica último contacto. |
| INT-10 | Último contacto es Max(occurred_at) de llamada, correo, reunión o videollamada. | Editar/eliminar última interacción recalcula y no usa created_at. |
| INT-11 | Sin interacción de contacto mostrar Sin contactar. | Cliente sin contacto o solo notas muestra etiqueta. |
| INT-12 | Eliminar interacción conserva seguimiento y desvincula origen; editar no cambia seguimiento implícitamente. | SET_NULL preserva fecha/estado; editar descripción no reprograma. |
| INT-13 | Registrar interacción no cambia estado comercial automáticamente. | Registrar llamada deja status anterior. |
| CLI-08 | Reasignación revoca acceso anterior de inmediato a cliente, interacciones, seguimientos y exportación. | Tras A -> B, A recibe 404, desaparece de listas y métricas. |
| CLI-09 | Nuevo responsable puede leer historial completo sin alterar autores. | B ve interacciones de A pero no puede editarlas/eliminarlas. |
| CLI-10 | Eliminar cliente autorizado elimina interacciones y seguimientos por cascada. | No quedan huérfanos; empresa y usuarios se conservan. |
| CLI-11 | Eliminar exige confirmación explícita mediante POST protegido. | GET no borra; POST autorizado y confirmado borra. |
| CLI-12 | Crear cliente no registra contacto; last_contact deriva de INT-09 a INT-11. | Cliente nuevo muestra Sin contactar. |

## Casos límite / límites de alcance
Creación atómica con seguimiento, edición sin efecto en seguimiento y SET_NULL se cierran en 007.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
