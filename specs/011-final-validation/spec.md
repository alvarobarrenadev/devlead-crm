# SPEC-011 — Validación final y entrega
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-010.
## Historia de usuario
Como evaluador del máster, quiero instalar y probar una aplicación completa, coherente con los requisitos y sin dependencias externas obligatorias.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| VAL-01 | Crear seed_demo local idempotente y coherente con datos del diseño. | Dos ejecuciones no duplican, fechas relativas válidas y sin clientes asignados a inactivos. |
| VAL-02 | Verificar todos los requisitos académicos y funcionales, integridad, seguridad y migraciones. | Todos los criterios documentados y tests reales aprobados, sin huérfanos ni fugas. |
| VAL-03 | Revisar UI en 1440/1280/768/390, teclado y errores; ejecutar E2E-01 a E2E-10. | Sin overflow global ni errores críticos; resultados y bloqueos reales registrados. |
| VAL-04 | Actualizar README con instalación comprobada y estado de entrega local. | Clon limpio/instalación reproducible, comandos reales, no secretos; CSS y recursos locales cargan sin compilación; no promesa de despliegue. |
| VAL-05 | Cerrar trazabilidad, scope y diff, sin tareas pendientes no declaradas. | Cada requisito enlazado a test/evidencia, excepciones explícitas y no marcar sin verificar. |

## Casos límite / límites de alcance
No despliegue ni infraestructura en esta fase. Los requisitos de producción quedan como checklist condicionado.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
