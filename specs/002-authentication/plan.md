# Plan técnico SPEC-002 — Autenticación y perfil

**Estado:** ejecutado; los resultados están en [tasks.md](tasks.md).

## Dependencias
SPEC-001. Leer [spec.md](spec.md), [architecture.md](../../docs/architecture.md), [data-model.md](../../docs/data-model.md) y [permissions.md](../../docs/permissions.md).

## Implementación

1. En accounts usar LoginView/AuthenticationForm adaptados al backend case-insensitive y LogoutView POST; mantener CSRF y validar next. Reutilizar manager User; no implementar hashing propio.

2. Crear forms de perfil (first_name,last_name,email) y PasswordChangeForm; normalizar email, comprobar colisiones, preservar sesión propia vía update_session_auth_hash. Proteger perfil con login_required.

3. Rutas /login/, /logout/, /profile/, /profile/password/; template login de una columna móvil, campos accesibles, mostrar password con JS; profile y errores inline. Sidebar perfil y logout POST.

4. Probar sesiones de cuenta desactivada cambiando estado directamente en fixture; operación admin de desactivación en 003/005. Crear guard role_required reutilizable; sin login demo ni registro público.

## Límites e integración

Creación de usuarios y reset por admin se hacen en 003. No mostrar enlaces a recuperación pública.

## Estrategia de verificación

Escribir primero pruebas de reglas y seguridad, luego implementación y pruebas de integración. Usar fixtures aisladas, test client con CSRF donde aplique, revisar HTML y responsive; E2E solo según flujos asignados. Ejecutar los comandos de [testing-strategy.md](../../docs/testing-strategy.md) pertinentes; si hay bloqueo, anotarlo sin declarar éxito.

## Entregables

Código y migraciones de esta fase (a crear), tests asociados a IDs, actualización de trazabilidad y tasks.md; no cambiar reglas sin aprobación.
