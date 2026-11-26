# Seguridad y privacidad

| ID | Requisito verificable |
|---|---|
| SEC-01 | Autorización centralizada y por objeto según permissions.md; denegar por defecto, filtrar selectores/estadísticas/CSV. |
| SEC-02 | Todas mutaciones POST y CSRF; GET no cambia registros ni sesión. Mantener middleware y csrf_token. |
| SEC-03 | Autoescape templates; nunca mark_safe con datos usuario ni innerHTML no confiable. Gráficos json_script; enlaces web solo http/https. |
| SEC-04 | ORM parametrizado, sin SQL concatenado; filtros/orden por allowlist; ModelForms explícitos; no confiar en IDs ocultos. |
| SEC-05 | Hash/validadores Django, mensajes login genéricos, sesiones inactivas rechazadas, cambio/reset seguro; no log de contraseñas. |
| SEC-06 | next/return URL local segura mediante url_has_allowed_host_and_scheme o ruta fija; no open redirects. |
| SEC-07 | CSV injection neutralizada (ver CSV-03), quoting estándar; ninguna información no autorizada en descarga. |
| SEC-08 | Secrets via entorno, .env ignorado, claves no versionadas, datos demo ficticios, errores sin PII/secrets. |
| SEC-09 | Integridad y concurrencia: constraints y transacciones; gestionar conflictos, no permitir duplicados pendientes ni inactivos asignados. |
| SEC-10 | Producción opcional: DEBUG=False, ALLOWED_HOSTS explícito, HTTPS, cookies Secure, HSTS tras verificar HTTPS, CSRF_TRUSTED_ORIGINS solo necesarios, clickjacking middleware, rate limiting de login, check --deploy, PostgreSQL y backups. Implementación para Render en [deployment.md](deployment.md). |
| SEC-11 | No servir design/ ni docs/ como archivos estáticos públicos; no dependencia runtime remota no fijada; actualizar parches antes de publicar. |

## Amenazas y validación
Probar CSRF con Client(enforce_csrf_checks=True), XSS en nombres/notas y JSON, manipulación de autor/owner/rol, acceso a IDs ajenos, filtro malicioso, exportación de fórmulas, reset y sesión inactiva. Usar mensajes seguros; loguear eventos operativos sin contenido comercial ni contraseñas. Si se habilita Django Admin técnico, solo superusuarios operativos, no usarlo como flujo comercial; impedir escrituras que eludan invariantes (solo lectura para modelos comerciales o servicios equivalentes). Antes de desplegar, revisar dependencias, rate limit y settings; ningún requisito de producción se declara validado en entrega local.
