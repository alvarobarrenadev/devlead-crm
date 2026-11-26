# SPEC-002 — Autenticación y perfil
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-001.
## Historia de usuario
Como usuario activo, quiero acceder y actualizar mis datos de forma segura; como usuario inactivo, no debo conservar acceso.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| AUTH-01 | No existe registro público. | GET/POST a ruta de registro no disponible; anónimo no crea usuarios. |
| AUTH-02 | Cuando un usuario proporciona username y contraseña válidos y está activo, iniciar sesión; comparar username sin distinguir mayúsculas. | Credenciales válidas (incluida variante de mayúsculas) autentican; inválidas no. |
| AUTH-04 | Username y email de cuenta son obligatorios y únicos sin distinguir mayúsculas; nombre y apellidos obligatorios. | Variantes de mayúsculas y campos vacíos son rechazados; constraint evita duplicados directos. |
| AUTH-05 | Usar hash y validadores de contraseña Django para alta, cambio y reset. | check_password funciona, BD no contiene texto plano; contraseña débil rechazada. |
| AUTH-06 | Usuario inactivo no puede iniciar sesión ni continuar una sesión existente. | Desactivar cuenta sin cartera; siguiente petición de sesión previa redirige a login. |
| AUTH-07 | Anónimo no accede a ninguna información comercial. | GET y POST protegidos redirigen a login sin filtrar datos. |
| AUTH-08 | Cada usuario edita nombre, apellidos, email y contraseña propios; username/rol no editables en perfil. | POST manipulado no modifica rol ni usuario ajeno; cambio válido mantiene sesión. |
| AUTH-09 | Logout solo mediante POST con CSRF. | GET no cierra sesión; POST válido la cierra; CSRF ausente devuelve 403. |

## Casos límite / límites de alcance
Creación de usuarios y reset por admin se hacen en 003. No mostrar enlaces a recuperación pública.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
