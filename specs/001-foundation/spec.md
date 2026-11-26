# SPEC-001 — Fundamentos y layout
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** Ninguna.
## Historia de usuario
Como desarrollador, quiero un proyecto reproducible y una base visual compartida para construir las funciones sin dependencias innecesarias.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| FND-01 | Inicializar entorno Python, confirmar última estable Django y fijar dependencias; no prereleases. | Instalación limpia reproducible; versión verificada y registrada. |
| FND-02 | Crear config, apps/core y accounts con User personalizado antes de migrar; SQLite local y settings de test aislados. | check correcto y migraciones iniciales desde BD vacía, AUTH_USER_MODEL correcto. |
| FND-03 | Preparar layout base, sidebar, header, tokens CSS nativos, componentes comunes y páginas 403/404/500 siguiendo design/. | Layout y estilos CSS servidos directamente sin compilación; navegación de prototipo solo enlaces a vistas realmente disponibles, sin datos simulados. |
| FND-04 | Configurar recursos estáticos locales versionados, Ruff y runner de Playwright Python; no requerir Node ni compilación frontend. | CSS y recursos vendor localizables mediante staticfiles y servidos sin 404; lint pasa y comando E2E documentado; sin CDN, compilación ni runtime excluido. |
| FND-05 | Configurar middleware, CSRF, i18n, timezone, settings y .gitignore. | es-es, Europe/Madrid, USE_TZ; secrets y bases locales no versionados; errores no sensibles. |

## Casos límite / límites de alcance
No crear dashboard falso ni CRUD provisional. El modelo User se crea aquí para evitar migraciones inconsistentes; autenticación real en 002.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
