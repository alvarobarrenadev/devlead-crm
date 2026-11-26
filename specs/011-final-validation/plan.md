# Plan técnico SPEC-011 — Validación final y entrega

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-010. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. Implementar management command seed_demo según deployment.md, con guard local, datos relativos a 25/11/2026, reasignaciones válidas y origen/autor FK. Idempotencia sin borrar datos ajenos. Pruebas de segunda ejecución y colisiones.

2. Ejecutar migraciones en BD nueva y checks; probar seguridad de matriz completa y casos de regresión. Revisar transacciones, validación, CSV, XSS, CSRF y ausencia de datos demo hardcodeados.

3. Completar todos los E2E en entorno aislado, capturas si fallo, revisar UI contra HTML fuente (no ejecutable) y breakpoints. Corregir defectos dentro de alcance, no añadir features.

4. Actualizar README y traceability con nombres de tests y resultados reales; revisar git diff, versiones Python y recursos vendor, .gitignore, secrets y limitaciones. Verificar que una instalación limpia funciona con runserver sin Node ni compilación frontend. No desplegar. Si usuario autoriza publicación futura, validar SEC-10 y PostgreSQL por separado.

## Límites e integración

No despliegue ni infraestructura en esta fase. Los requisitos de producción quedan como checklist condicionado.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
