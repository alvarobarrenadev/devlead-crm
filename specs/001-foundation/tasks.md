# Tareas SPEC-001 — Fundamentos y layout
Estado inicial: todas pendientes. Ejecutar en orden, leer [spec.md](spec.md) y [plan.md](plan.md). Las tareas dependen de la anterior salvo que se indique. Registrar comandos/resultados reales en Evidencia.

- [ ] **T-001-01** — Verificar versión oficial e inicializar venv/manifiestos, instalar y fijar versiones Python.
  - Requisitos: FND-01.
  - Aceptación: Registro de versiones y resolución sin prereleases.
- [ ] **T-001-02** — Crear settings, User y migraciones, entorno local/test y secretos.
  - Requisitos: FND-02, FND-05.
  - Aceptación: Pruebas de modelo base y migrate desde cero; check.
- [ ] **T-001-03** — Crear layout, componentes y errores; copiar tokens de design/ sin copiar runtime.
  - Requisitos: FND-03.
  - Aceptación: Prueba de render/errores y revisión CSS a 390/1440.
- [ ] **T-001-04** — Preparar staticfiles, distribuciones vendor locales versionadas, Ruff y runner E2E Python.
  - Requisitos: FND-04.
  - Aceptación: CSS y recursos locales disponibles sin compilación; lint y arranque runner; ninguna prueba funcional simulada.
- [ ] **T-001-05** — Revisar diff, actualizar README preliminar y registrar resultados.
  - Requisitos: FND-01, FND-02, FND-03, FND-04, FND-05.
  - Aceptación: Check, migraciones, test y findstatic ejecutados; carga de estilos verificada en navegador.

## Evidencia de ejecución (rellenar durante implementación)
| Tarea | Comando/prueba | Resultado / bloqueo |
|---|---|---|
| — | No ejecutado | Pendiente |

## Gate
No marcar una tarea si no se ha comprobado. Registrar las integraciones diferidas en el roadmap; las pruebas completas de esos requisitos deben cerrarse en su fase propietaria.
