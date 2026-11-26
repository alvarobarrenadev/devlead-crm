# Plan técnico SPEC-004 — Gestión de empresas

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-003. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Crear Company y migración, forms con http/https, URLs /companies/, /new/, /<pk>/, /edit/, /delete/ (rutas bajo companies); búsqueda nombre/sector y orden whitelist. Admin crea/edita/elimina; antes de Client no hay relaciones, dejar contadores a 0 y operaciones sales restringidas.

2. Preparar templates tabla/ficha/form/confirmación con diseño, sin owner; filtros y paginación 8, orden nombre asc. Ficha y listado se completan con anotaciones de Client y scope sales en 005.

3. Cuando 005 añade FK PROTECT, incorporar error protegido, counts, sumas, clientes y scopes. No fabricar relaciones ni datos. Actividad de empresa se añade con Interaction en 006.

## Límites e integración

COM-05/06/08 y parte de COM-07/09 dependen de Client; actividad de 006. No ampliar permisos temporales.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
