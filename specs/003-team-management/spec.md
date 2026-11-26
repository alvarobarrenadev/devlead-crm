# SPEC-003 — Gestión del equipo
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-002.
## Historia de usuario
Como administrador, quiero crear y gestionar cuentas sin perder autoría ni dejar clientes sin responsable.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| AUTH-03 | Solo un administrador activo crea cuentas y asigna su rol inicial. | Comercial recibe 403 en GET y POST; admin crea cuenta con rol válido. |
| AUTH-04 | Username y email de cuenta son obligatorios y únicos sin distinguir mayúsculas; nombre y apellidos obligatorios. | Variantes de mayúsculas y campos vacíos son rechazados; constraint evita duplicados directos. |
| AUTH-05 | Usar hash y validadores de contraseña Django para alta, cambio y reset. | check_password funciona, BD no contiene texto plano; contraseña débil rechazada. |
| AUTH-10 | Un administrador no puede desactivarse a sí mismo. | POST de auto-desactivación rechazado. |
| AUTH-11 | No se puede desactivar al último administrador activo. | Operación rechazada; permanece al menos uno. |
| AUTH-12 | No se puede desactivar un comercial con clientes asignados, incluidos cerrados. | Con cualquier cliente se rechaza; tras reasignar todos se permite. |
| AUTH-13 | Usuarios no se eliminan físicamente ni cambian rol desde interfaz. Admin puede editar datos, resetear contraseña y reactivar. | No ruta de borrado/rol; reset invalida sesiones previas de la cuenta y autoría se conserva. |

## Casos límite / límites de alcance
AUTH-12 y asignación de clientes se cierran en 005; SPEC-003 no debe declarar esas operaciones completadas.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
