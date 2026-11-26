# Plan técnico SPEC-001 — Fundamentos y layout

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
Ninguna. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Crear config/settings.py, urls.py y apps/core, apps/accounts; model User y manager en accounts; migración 0001 antes de cualquier otra. No crear modelos comerciales todavía.

2. Preparar requirements.txt / requirements-dev.txt / pyproject.toml, `.env.example` y `.gitignore`. Instalar solo dependencias previstas. Incorporar releases oficiales de Chart.js y Lucide para navegador en static/vendor, con versión, origen y licencias; Inter local con licencia. Documentar E2E (Playwright Python con Django LiveServer o equivalente aislado). No generar manifiestos JS ni configurar compilación.

3. Crear templates/base.html, components/sidebar.html, header.html, messages.html y errors; static/css con módulos nativos y main.css como entrada; variables CSS en base/variables.css. Configurar staticfiles y cargar estilos con el tag static de Django. static/js para UI básica y recursos locales. Registrar handler403/404/500 y no exponer trazas con DEBUG=False.

4. Dejar links futuros fuera o deshabilitados sin fake CRUD; añadirlos en sus fases. Validar configuración con BD vacía y que staticfiles localice/entregue CSS y recursos locales; comprobar carga en navegador sin servidor frontend adicional.

## Límites e integración

No crear dashboard falso ni CRUD provisional. El modelo User se crea aquí para evitar migraciones inconsistentes; autenticación real en 002.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
