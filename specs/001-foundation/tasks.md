# Tareas SPEC-001 — Fundamentos y layout
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [x] **T-001-01** — Verificar versión oficial e inicializar venv/manifiestos, instalar y fijar versiones Python.
  - Requisitos: FND-01.
  - Aceptación: Registro de versiones y resolución sin prereleases.
- [x] **T-001-02** — Crear settings, User y migraciones, entorno local/test y secretos.
  - Requisitos: FND-02, FND-05.
  - Aceptación: Pruebas de modelo base y migrate desde cero; check.
- [x] **T-001-03** — Crear layout, componentes y errores; copiar tokens de design/ sin copiar runtime.
  - Requisitos: FND-03.
  - Aceptación: Prueba de render/errores y revisión CSS a 390/1440.
- [x] **T-001-04** — Preparar staticfiles, distribuciones vendor locales versionadas, Ruff y runner E2E Python.
  - Requisitos: FND-04.
  - Aceptación: CSS y recursos locales disponibles sin compilación; lint y arranque runner; ninguna prueba funcional simulada.
- [x] **T-001-05** — Revisar diff, actualizar README preliminar y registrar resultados.
  - Requisitos: FND-01, FND-02, FND-03, FND-04, FND-05.
  - Aceptación: Check, migraciones, test y findstatic ejecutados; carga de estilos verificada en navegador.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-001-01 | `pip index versions Django` (26/11/2026) | Django 6.1.3 = última estable; Python 3.13.0 (venv). Fijados en `requirements.txt` (Django 6.1.3, asgiref 3.13.0, sqlparse 0.6.1, python-dotenv 1.2.4) y `requirements-dev.txt` (ruff 0.17.6, playwright 1.65.2, greenlet 3.5.6). Sin prereleases. |
| T-001-02 | `rm db.sqlite3` (vacía, autorizado) · `manage.py makemigrations accounts` · `manage.py migrate` | `accounts.0001_initial` aplicada antes que el resto sobre BD nueva; `AUTH_USER_MODEL=accounts.User`. |
| T-001-02 | `manage.py test apps.accounts` | 14 tests OK (constraints Lower username/email, email no vacío, rol válido, hash, superusuario→admin, `is_staff` no es admin). |
| T-001-02 | `SettingsTests` | `es-es`, `Europe/Madrid`, `USE_TZ`, CSRF/clickjacking activos, SECRET_KEY solo desde entorno (`ImproperlyConfigured` si falta), admin técnico no instalado. `.env` y `db.sqlite3` ignorados por Git. |
| T-001-03 | `ErrorPagesTests`, `LayoutTests` | 403/404/500 en español con `DEBUG=False`, sin traza ni detalle interno; shell, icono, avatar escapado y badge renderizan. |
| T-001-03 | E2E `ShellLayoutTests` + capturas 1440/390 | Header/breadcrumb/acciones, iconos del sprite local, menú móvil abre/cierra con Escape y devuelve el foco, sin overflow horizontal a 390. Revisión visual frente a `design/` correcta. |
| T-001-04 | `StaticFilesTests` · `manage.py findstatic css/main.css --verbosity 0` | CSS, JS, Chart.js 4.6.2, lucide-static 1.81.0 e Inter 4.1 localizables; todos los `@import` de `main.css` existen; `design/` y `docs/` no son estáticos. |
| T-001-04 | `manage.py test tests.e2e --tag e2e` | 4 tests OK. Navegador en hilo dedicado (sin `DJANGO_ALLOW_ASYNC_UNSAFE`); 0 respuestas estáticas ≥400 y 0 peticiones externas (sin CDN). |
| T-001-04 | `ruff check .` · `ruff format --check .` | Sin errores. |
| T-001-05 | `manage.py check` · `manage.py makemigrations --check --dry-run` · `manage.py test apps` | Sin incidencias · `No changes detected` · 30 tests OK. README informativo conservado; la sección de instalación verificada se añade en SPEC-011. |

### Comandos de la fase
- Pruebas unitarias/integración: `python manage.py test apps`
- Pruebas E2E (Playwright, BD de test aislada): `python manage.py test tests.e2e --tag e2e` (`E2E_HEADED=1` para ver el navegador)
- Calidad: `ruff check .` y `ruff format --check .`

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
