# Tareas SPEC-011 — Validación final y entrega
Estado: todas completadas y verificadas, en orden y según [spec.md](spec.md) y [plan.md](plan.md). Los comandos y resultados reales están en la tabla de Evidencia.

- [x] **T-011-01** — Crear seed_demo y tests de integridad/idempotencia.
  - Requisitos: VAL-01.
  - Aceptación: 4 usuarios, 7 empresas, 16 clientes, 28 interacciones, 15 seguimientos coherentes; segunda ejecución sin duplicar.
- [x] **T-011-02** — Ejecutar pruebas completas, checks y migraciones desde cero.
  - Requisitos: VAL-02.
  - Aceptación: Requisitos máster y todos los IDs funcionales verificados; sin resultados inventados.
- [x] **T-011-03** — Ejecutar E2E-01..10 y revisión visual/teclado.
  - Requisitos: VAL-03.
  - Aceptación: Evidencia real por resolución; errores bloqueantes corregidos o tarea pendiente.
- [x] **T-011-04** — Verificar instalación limpia y actualizar README.
  - Requisitos: VAL-04.
  - Aceptación: Comandos ejecutables, credenciales demo locales documentadas sin secretos, instalación reproducible sin compilación frontend; CSS y recursos locales disponibles.
- [x] **T-011-05** — Revisar trazabilidad, diferidos, diff, alcance y entrega.
  - Requisitos: VAL-05.
  - Aceptación: Sin pendientes ocultos, producción declarada opcional/no validada.

## Evidencia de ejecución
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| T-011-01 | `apps/core/management/commands/seed_demo.py` + `apps/core/demo_data.py`; `SeedDemoTests` (7 tests) | OK. Correcciones del prototipo: cartera de David Roca (inactivo) pasa a Marta Sanz, sin owner de empresa, dominios `.example`, origen del seguimiento solo si existe la interacción que lo programó |
| T-011-02 | `manage.py test apps` → Ran 286 tests OK; `check` sin incidencias; `makemigrations --check --dry-run` → No changes detected; `migrate` desde BD vacía en clon limpio | OK |
| T-011-03 | `manage.py test tests.e2e --tag e2e` → Ran 21 tests OK (E2E-01..10); `ResponsiveTests` sin desbordamiento en 14 rutas a 1440/1280/768/390; `KeyboardTests` | OK. Corregido desbordamiento móvil del pipeline (`.kanban` como contenedor de etiquetas ocultas) |
| T-011-03 (zoom 200 %) | `Zoom200Tests` (viewport 720×450 con densidad 2, equivalente a 1440×900 al 200 %): 15 rutas de comercial y admin más login, sin scroll horizontal ni contenido recortado; menú lateral operable con teclado; revisión visual de capturas | OK. Corregido: columna de acciones fija a la derecha en tablas con scroll y columnas del pipeline de 240px en pantallas estrechas |
| T-011-04 | Clon limpio en directorio temporal: `python3 -m venv`, `pip install -r requirements.txt` y `-r requirements-dev.txt`, `.env` desde `.env.example`, `migrate`, `seed_demo` ×2 (segunda: 0 creados), `runserver`: login `CARLOS` → 302 a `/`, páginas 200, `/team/` 403 para comercial, estáticos 200; suites 286 + 21 OK en el clon | OK. README: sección «Instalación y ejecución» |
| T-011-05 | Revisión de `git log` (autoría única, sin atribuciones), ficheros ignorados no versionados, historial sin `SECRET_KEY`; trazabilidad sin pendientes salvo SEC-10 | OK. Producción no validada (SEC-10, PostgreSQL y concurrencia real fuera de alcance) |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
