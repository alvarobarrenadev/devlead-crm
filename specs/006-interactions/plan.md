# Plan técnico SPEC-006 — Interacciones e historial

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-005. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Crear Interaction, migración, FK CASCADE/PROTECT, choices, index; ModelForm con tipo/fecha/descripción y cliente scopeado solo en alta. Form edición no acepta cliente ni autor; fecha/hora local convertida aware; evitar futuros.

2. Rutas /interactions/new/, /interactions/<pk>/edit/, /delete/; autor desde request.user. Scope por cliente, guard autor para mutar; admin cualquier autor. Preservar autor al reasignar. Redirigir a ficha con mensajes; dashboard quick action 009.

3. Timeline en ficha de cliente, actividad autorizada en empresa y anotación last_contact por Max filtrado excluyendo note. Integrar last_contact en listado, sort nulos al final, sin guardar duplicado. No cambiar status comercial automáticamente.

4. No activar fecha próxima hasta 007; el formulario solo guarda Interaction. En 007 se añade source_interaction SET_NULL y se verifica INT-12 (borrado preserva pendiente).

## Límites e integración

Creación atómica con seguimiento, edición sin efecto en seguimiento y SET_NULL se cierran en 007.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
