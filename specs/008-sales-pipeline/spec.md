# SPEC-008 — Pipeline comercial
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-005, SPEC-007.
## Historia de usuario
Como comercial, quiero ver el avance de oportunidades y cambiar su estado desde un tablero sin arrastrar tarjetas.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| PIP-01 | Todo cliente tiene un estado válido. | Choice inválido rechazado en formulario y DB. |
| PIP-02 | Transiciones libres entre seis estados; ganadas/perdidas alternativos. | Saltar, retroceder y reabrir permitidos con autorización. |
| PIP-03 | Pasar de activo a cerrado o crear cerrado registra closed_at actual. | new -> won fija timestamp. |
| PIP-04 | Reabrir a activo limpia closed_at. | won -> negotiation deja nulo. |
| PIP-05 | Cambiar won <-> lost actualiza closed_at. | Cambio de resultado fija nuevo timestamp. |
| PIP-06 | Guardar sin cambiar estado conserva closed_at. | Editar notas de won no altera cierre; POST repetido conserva fecha. |
| PIP-07 | Cada columna suma valor Decimal y cuenta clientes autorizados filtrados. | Totales no incluyen otros responsables ni filas fuera de filtros. |
| PIP-08 | Cambio por selector mediante POST CSRF, lógica compartida con Client. | No drag and drop; POST de cliente ajeno 404. |
| PIP-09 | Tarjeta muestra próximo pendiente y etiqueta de fecha si existe. | Pendiente hoy visible; completado no se muestra. |

## Casos límite / límites de alcance
No historial de transiciones, drag and drop ni estados configurables.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
