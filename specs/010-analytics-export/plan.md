# Plan técnico SPEC-010 — Estadísticas y exportación

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-009. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Crear /analytics/ con periodo month/quarter/year (default month, inválido fallback seguro). Calcular intervalos naturales Europe/Madrid [inicio, siguiente inicio); aware datetimes. Nuevos por created_at, cierres por closed_at y status actual, valor ganado Decimal. Activos/estado/servicios snapshot etiquetado; rendimiento por comercial actual solo admin. Gráfico mes por día y trimestre/año por mes, rellenar ceros.

2. Reutilizar consultas de 009 y scope; sin filtrar datos ajenos por URL ni devolver JSON global. Mostrar aclaración de datos actuales/no histórico y 0% sin cierres. Template analítica y controles de periodo reales.

3. En clients crear /clients/export/ GET sin mutación, reutilizar búsqueda/filtros/orden del listado antes de paginar. csv.writer con BOM y ;, nombre con fecha local, columnas exactas de CSV-02 y docs/ui-specification; sanitizar texto de usuario y quoting. No usar hojas de cálculo externas.

4. Pruebas de fronteras, timezone, reabrir/cambio won-lost, reasignación, orden y exportación >8 registros; E2E-09.

## Límites e integración

No histórico real de pipeline ni datos contables. CSV solo clientes; Excel nativo excluido.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
