# SPEC-004 — Gestión de empresas
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-003.
## Historia de usuario
Como administrador, quiero mantener empresas; como comercial, quiero consultar únicamente las que agrupan mis contactos.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| COM-01 | Solo admin crea, edita o elimina empresas. | Comercial 403 en acciones de gestión. |
| COM-02 | Una empresa puede tener cero o más clientes. | Empresa vacía válida y visible a admin. |
| COM-03 | Cliente tiene máximo una empresa. | Cambiar asociación no cambia otros clientes. |
| COM-04 | Empresa no tiene responsable comercial propio. | No campo owner en modelo/formulario/listado. |
| COM-07 | No eliminar empresa con clientes asociados. | PROTECT y error amable; eliminar después de desvincular permitido. |
| COM-08 | Agregados y número de clientes de empresa se calculan sobre clientes autorizados. | Empresa compartida: total de A excluye valor de B. |
| COM-09 | Buscar nombre/sector, filtrar sector y ordenar nombre o número de clientes, paginar 8. | Orden y recuentos respetan scope, filtros y desempate PK. |

## Casos límite / límites de alcance
COM-05/06/08 y parte de COM-07/09 dependen de Client; actividad de 006. No ampliar permisos temporales.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
