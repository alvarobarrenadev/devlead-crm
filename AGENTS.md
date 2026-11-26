# DevLead CRM — instrucciones para agentes

Estado: especificación v1.1 (CSS nativo) implementada por completo (SPEC-001 a SPEC-011), 26/11/2026. Este repositorio contiene la aplicación Django, su documentación y la evidencia de pruebas en `specs/*/tasks.md` y `docs/traceability.md`.

## Entrada y flujo obligatorio
1. Lee `docs/constitution.md`, `docs/product.md`, `docs/implementation-roadmap.md` y la especificación activa. Consulta los documentos globales enlazados por ella. Antes de tocar una interfaz, lee `docs/design-system.md` / `docs/ui-specification.md` y las plantillas y CSS ya implementados.
2. Comprueba dependencias y contradicciones. Si hay un conflicto material que no resuelven las reglas de precedencia, detén solo la tarea afectada, explica el conflicto y solicita decisión; no inventes un requisito. No bloquees tareas independientes.
3. Implementa en el orden de `docs/implementation-roadmap.md`, una tarea verificable cada vez. Aplica TDD a seguridad, restricciones y reglas de negocio. No crees capas ni dependencias sin necesidad.
4. Ejecuta las pruebas de la tarea y las de regresión pertinentes. Marca una casilla en `tasks.md` solo tras comprobarla; registra comandos, resultados y bloqueos reales. No declares tests ejecutados si no lo están. Ejecuta el cierre de fase antes de pasar a la siguiente.
5. No cambies alcance, stack o reglas sin autorización. Si un cambio es aprobado, modifica primero la fuente normativa, luego referencias, código y pruebas. No sobrescribas cambios del usuario; revisa el diff, no hagas push ni despliegues sin permiso.

## Precedencia y convenciones
- Constitución y alcance en `docs/product.md`; reglas funcionales en `docs/business-rules.md`; permisos en `docs/permissions.md`; esquema en `docs/data-model.md`; arquitectura y UI en sus documentos respectivos. Las specs concretan requisitos, planes y criterios sin sustituir esas fuentes. Si discrepan, prevalece la fuente normativa del dominio; seguridad más restrictiva hasta resolución explícita. Los HTML son referencia visual, no contrato funcional.
- Django última estable (6.1.3 verificada al preparar este paquete); confirmar y fijar versión exacta al inicializar, jamás pre-release. Python 3.12 si compatible. Django Templates, CSS nativo, JS vanilla, Chart.js y Lucide locales, SQLite; PostgreSQL solo si se despliega. No React ni API REST.
- Código, identificadores y URLs en inglés; interfaz, errores y documentación en español. `AUTH_USER_MODEL` personalizado antes de la primera migración. `USE_TZ=True`, `Europe/Madrid`, `es-es`, EUR con Decimal.
- El prototipo HTML original (`design/`) se retiró del repositorio tras la implementación; la referencia visual vigente es `docs/design-system.md` junto con las plantillas y el CSS de la aplicación.
- CSS directamente servido desde `static/css/`: variables CSS, Grid/Flexbox y media queries; sin preprocesadores, bundler ni proceso de compilación o watcher. No exigir Node ni gestor de paquetes JS. Usar distribuciones locales versionadas de Chart.js y Lucide, con sus licencias. Django y sus archivos estáticos son suficientes para ejecutar la aplicación.
- Autorización por objeto en servidor, CSRF, POST para mutaciones, formularios con campos explícitos, operaciones atómicas e integridad en BD. No secretos en Git ni datos reales en seed/tests. No ejecutar tests contra producción.
- Definition of Done: criterios y tests satisfechos, migraciones revisadas, lint y check correctos, UI accesible y responsive, diff revisado, trazabilidad actualizada; si falta algo, informar y dejar pendiente.
