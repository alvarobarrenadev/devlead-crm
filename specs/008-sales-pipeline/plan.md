# Plan técnico SPEC-008 — Pipeline comercial

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-005, SPEC-007. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. En clients crear view pipeline /clients/pipeline/ y POST /clients/<pk>/status/; reutilizar servicio status 005, scope y filters de clientes. No Opportunity ni nueva migración salvo corrección aprobada.

2. Agrupar seis estados en orden fijo, contar y sumar Decimal por queryset filtrado (incluye columnas vacías). Filtros búsqueda y comercial admin; no filtro que oculte columnas estructurales. Prefetch pendiente único; render fecha y categoría.

3. Template Kanban con cards y selector POST; conservar filtros en redirect mediante allowlist/local next seguro. JS opcional submit select, fallback botón. Mostrar error no destructivo. Scroll interno responsive.

4. Probar transiciones (incluidas closed_at desde formulario y pipeline), autorización, filtros y sumas, fecha seguimiento y E2E-06.

## Límites e integración

No historial de transiciones, drag and drop ni estados configurables.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
