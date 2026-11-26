# Plan técnico SPEC-007 — Seguimientos

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-006. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Crear FollowUp con FK a Client CASCADE e Interaction SET_NULL, índice status/due_date, constraint pendiente único y consistencia completed_at. No owner ni next_date duplicado. Migración y tests de constraints.

2. Crear servicios atómicos schedule/reschedule/complete/cancel y create_interaction_with_followup. Validar scope, estado, fecha >= timezone.localdate, origen mismo cliente, versión vigente (updated_at o equivalente) en confirmación. Bloquear Client en PostgreSQL, manejar IntegrityError fuera de savepoint; mensaje recuperable si conflicto. Repetición complete no cambia timestamp; no reabrir final.

3. Agregar fecha opcional a alta Interaction; si pendiente existente, render confirmación sin guardar, repetir datos no sensibles con CSRF y revalidar al confirmar; rechazo de confirmación obsoleta. Edición Interaction sin campo de seguimiento. Alta directa desde ficha/seguimientos.

4. Rutas /followups/, /new/, /<pk>/reschedule/, /complete/, /cancel/. Scope desde Client, categorías dinámicas, filtros estado/fecha desde-hasta inclusivos (validar rango), pendientes asc/PK, completados por completed_at desc. Cancelados accesibles por filtro. Ficha acciones y timeline origen; no siguiente fecha ficticia.

5. Cerrar cascadas y reasignación de 005/006; no cancelar al cambiar estado. E2E-04/05, pruebas integridad/CSRF/autoría.

## Límites e integración

Un solo pendiente por cliente. No cron, Celery, email ni scheduler.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
