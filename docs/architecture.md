# Arquitectura técnica

## Stack
Python 3.12+ compatible (verificado con 3.13.0); Django última estable (6.1.3 verificada el 26/11/2026: https://pypi.org/project/Django/ y https://www.djangoproject.com/weblog/2026/nov/03/security-releases/). Verificar https://www.djangoproject.com/download/ al inicializar, usar documentación de esa versión, fijar versión exacta y dependencias reproducibles. Si cambia compatibilidad de Python, informar y ajustar explícitamente. No versiones beta/RC. SQLite local, PostgreSQL opcional para producción. Django Auth, Forms, ORM, Templates; CSS nativo sin preprocesadores; Chart.js 4 o estable compatible, Lucide, Inter, JS vanilla; Ruff, Django TestCase, Playwright. Sin React, Astro, Vue, Svelte, Bootstrap, Tailwind, HTMX, DRF, Celery, Redis ni microservicios.

## Estructura prevista
```text
config/ (settings, urls, wsgi, asgi)
apps/core/ (layout, errores, utilidades)
apps/accounts/ (User, auth, equipo, perfil)
apps/companies/ (Company)
apps/clients/ (Client, scopes, pipeline, CSV)
apps/interactions/ (Interaction)
apps/followups/ (FollowUp)
apps/dashboard/ (consultas y métricas)
templates/ (base, components y carpetas por app)
static/css/
  main.css
  base/ (variables.css, reset.css, typography.css, global.css)
  layout/ (sidebar.css, header.css, main.css)
  components/ (buttons.css, forms.css, tables.css, badges.css, avatars.css, cards.css, modals.css, dropdowns.css, pagination.css, timeline.css, kanban.css, alerts.css)
  pages/ (login.css, dashboard.css, clients.css, companies.css, followups.css, analytics.css, etc. según necesidad)
static/js/ static/vendor/ static/fonts/ static/images/
tests/e2e/
design/ docs/ specs/
manage.py requirements.txt requirements-dev.txt pyproject.toml
.env.example .gitignore
```

## Patrones
URLs con namespace por app, nombres estables en inglés; views delgadas, ModelForms con campos explícitos, querysets autorizados reutilizables y servicios solo para mutaciones compartidas. Sin repositorios abstractos. `AUTH_USER_MODEL=accounts.User` antes de migrar. Todas las FKs a usuario con settings.AUTH_USER_MODEL. POST + CSRF + redirect en éxito; GET no muta. Formularios inválidos vuelven con mensajes y valores no sensibles. Validar parámetros de filtros con listas blancas; paginación estable con desempate por PK. Evitar N+1 con select_related/prefetch y anotaciones; agregados con Decimal, no float. No crear modelos de métricas.

## Dependencias y frontend
Manifiestos Python versionados con versiones exactas, `requirements-dev.txt` incluye runtime. Playwright Python con navegador instalado para E2E; documentar sus comandos. No se exige Node, gestor de paquetes JS, bundler, compilación ni watcher; no crear manifiestos de dependencias JS para este proyecto.

Los CSS son archivos fuente y se sirven directamente con Django staticfiles. Definir variables en `base/variables.css` con `:root` y `var()`, usar CSS Grid, Flexbox, selectores y media queries nativos. `main.css` centraliza los estilos comunes mediante `@import` CSS nativo al principio del archivo, con rutas relativas; cargar estilos exclusivos de página mediante un bloque de template si resulta necesario. Incluir `main.css` en `base.html` con `{% load static %}` y `<link rel="stylesheet" href="{% static 'css/main.css' %}">`. No generar copias compiladas ni duplicar estilos. Mantener módulos pequeños y crear únicamente los archivos necesarios. En desarrollo `runserver` sirve los recursos y basta recargar el navegador para ver cambios. En producción `collectstatic` recoge los archivos tal cual.

Incorporar distribuciones para navegador de Chart.js y Lucide desde sus releases oficiales, en `static/vendor/`, con versión exacta, procedencia y licencia registradas (p. ej. `static/vendor/README.md` y archivos LICENSE correspondientes). Versionar esos recursos locales; no depender de CDN ni ejecutar descargas durante el arranque. Inter se sirve localmente con licencia y fallback sans-serif. JS gestiona menús, modales, foco y gráficos; backend mantiene estado. `json_script` para datos Chart.js, no interpolar strings en JS. No secretos ni venv/db local en Git.

## Contrato de errores y transacciones
Anónimo -> login con next seguro; rol incorrecto -> 403; objeto fuera de scope/inexistente -> 404. POST inválido -> formulario con errores (200 o 400 según formulario, no redirect de éxito). Conflicto de integridad -> mensaje recuperable, sin cambios parciales. Mutaciones de cartera/seguimiento/estado/desactivación deben comprobar permisos y estado vigentes dentro de transacción; usar bloqueo de fila en PostgreSQL cuando proceda y restricciones DB como última defensa. SQLite no ofrece el mismo bloqueo; capturar errores de concurrencia, no afirmar equivalencia. Antes de publicar, probar concurrencia en PostgreSQL. No transacciones abiertas durante renderizado.
