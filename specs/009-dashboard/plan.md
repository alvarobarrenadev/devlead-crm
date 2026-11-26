# Plan técnico SPEC-009 — Dashboard

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-007, SPEC-008. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Crear dashboard queries/helpers scopeados y /; cinco KPIs, activos y ganadas actuales, tasa, Decimal. Agregar por estado y captación últimos seis meses naturales con ceros. No lógica frontend de métricas.

2. Actividad reciente max 5 orden occurred_at desc; seguimientos pendientes max 5 por categoría, orden fecha, enlaces a filtros. Todos desde querysets autorizados. Quick actions cliente/interacción con acceso y selector válido.

3. Template con layout del HTML, Chart.js local mediante json_script, tabla/resumen accesible; estados sin datos, labels de estimación, enlaces y responsive.

4. Probar fixture de 16 clientes, 2 won/2 lost, 12 active, scope por rol, fechas y ceros; reutilizar helpers en 010.

## Límites e integración

Dashboard sin filtro periodo: snapshot actual y captación seis meses. Analítica con periodos en 010.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
