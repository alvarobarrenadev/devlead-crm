# Plan técnico SPEC-005 — Clientes, cartera y búsqueda

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-002, SPEC-003, SPEC-004. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Crear Client con FK PROTECT, constraints, migración y TextChoices; implementar servicio de creación/edición/cambio estado con closed_at, y reasignación admin. Validar sales activo en todos los paths, bloquear desactivación con cualquier cliente. No crear Interaction aún; último contacto siempre Sin contactar hasta 006.

2. Centralizar visible_clients y visible_companies. Formularios admin/sales con fields explícitos; sales autoasigna; empresa selector ID/nombre. Scope get_object_or_404 en detail/edit/delete. POST delete confirmada, captura ProtectedError Company. FKs de cascada a futuros modelos se prueban en 006/007.

3. Crear /clients/, /clients/new/, /clients/<pk>/, /edit/, /delete/, /assign/; forms de reasignación desde equipo. Search nombre, apellido, concat nombre completo, email, company__name, filtro estado/owner, sort allowlist, paginate 8. Último contacto sort real se conecta en 006; mientras usar nulos.

4. Cerrar integraciones 003/004: equipo contadores y desactivación, empresas scope, count/sum, clientes asociados, ordenar count. Usar anotaciones filtered sin duplicar filas. Preparar queryset compartido para CSV 010.

5. Template ficha con datos, notas, Sin contactar, acciones reales; sección timeline/seguimientos vacía hasta 006/007; no botones muertos. Revisar permisos y E2E-02/03/07/08.

## Límites e integración

No implementar pipeline visual todavía. Todas las mutaciones de estado pasan por servicio de esta fase. Las pruebas completas de reasignación se amplían en 007 y 010.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
