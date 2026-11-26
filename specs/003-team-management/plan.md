# Plan técnico SPEC-003 — Gestión del equipo

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-002. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Crear guard admin, TeamListView y formularios explícitos de alta/edición/reset; usar set_password y password validators. Username editable solo admin, role solo alta; no is_staff/is_superuser desde formulario.

2. Crear /team/, /team/new/, /team/<pk>/edit/, /team/<pk>/reset-password/, /team/<pk>/activate/, /team/<pk>/deactivate/; mutaciones POST. Bloquear autodesactivación y último admin. Reset invalida sesiones de cuenta por cambio hash.

3. Posponer desactivación de sales, reasignación y contadores de cartera hasta 005: acción no disponible mientras no exista Client, sin query a modelo futuro. Reactivación y desactivación admin con guard funcionan ahora. Mostrar advertencia bloqueante cuando 005 conecte cartera.

4. Transacciones y orden de locks consistente para mutaciones User; validar unicidad DB y manejar conflicto. Añadir pruebas de rol y no promoción.

## Límites e integración

AUTH-12 y asignación de clientes se cierran en 005; SPEC-003 no debe declarar esas operaciones completadas.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
