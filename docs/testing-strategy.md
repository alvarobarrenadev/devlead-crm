# Estrategia de pruebas

## Enfoque
Django TestCase para modelos/servicios/vistas, TransactionTestCase para integridad/concurrencia cuando corresponda, Playwright para diez flujos de navegador. TDD primero en permisos, constraints, cierres y seguimiento. No fijar número de tests ni cobertura artificial. Nombrar tests por requisito (p.ej. test_cli_08_reassignment_revokes_access); `traceability.md` es índice de criterios previstos. Datos nuevos en BD de prueba; nunca producción. Controlar fecha con timezone/patch explícito, no reloj fijo en código. Cada prueba comprueba estado, efectos y ausencia de cambios no autorizados.

## Fixtures mínimas
Admin activo, sales A/B activos, sales inactivo sin clientes, cliente de A y B, empresa compartida y exclusiva, cliente sin empresa, interacción de otro autor tras reasignación, nota interna, cliente sin contacto, valores 0 y céntimos, ganados/perdidos, pendientes ayer/hoy/mañana, completado/cancelado. Al probar concurrentes usar conexiones independientes y PostgreSQL si se publica; SQLite no demuestra select_for_update. Probar integridad DB con savepoint/atomic para capturar IntegrityError.

## E2E (Playwright, entorno aislado)
| ID | Flujo | Resultado |
|---|---|---|
| E2E-01 | Login/logout | Sesión y redirección correctas, error genérico inválido |
| E2E-02 | Crear empresa y cliente admin | Ambos visibles, relación correcta |
| E2E-03 | Comercial editar y buscar cliente | Persistencia, filtros y lista propios |
| E2E-04 | Interacción con seguimiento | Timeline y pendiente consistentes |
| E2E-05 | Reprogramar y completar | Mismo pendiente reprogramado, luego final histórico |
| E2E-06 | Cambio desde pipeline | Columna, conteos y fecha cierre correctos |
| E2E-07 | Reasignación | Nuevo responsable ve historial, antiguo pierde acceso |
| E2E-08 | Diferencias de rol | Admin equipo, sales sin menú y 403 directo; objeto ajeno 404 |
| E2E-09 | Estadísticas y CSV | Periodo modifica métricas fechadas, archivo filtrado autorizado |
| E2E-10 | Móvil 390px | Menú, login, ficha, formulario y pipeline usables sin desbordamiento global |

Usar selectores por role/label y datos propios; no depender de sleeps fijos. Servidor y BD temporales (LiveServerTestCase o configuración e2e documentada), seed específico o fixtures de test, no base local del usuario. Capturas solo en fallo si útiles. Verificación manual adicional 1440,1280,768,390 y teclado/foco/contraste.

## Comandos de cierre (previstos, validar al implementar)
`python manage.py check`, `python manage.py makemigrations --check --dry-run`, `python manage.py test`, `ruff check .`, `ruff format --check .`, `python manage.py findstatic css/main.css --verbosity 0`, comando Playwright definido en SPEC-001. Verificar que los CSS comunes y específicos, los JS y los recursos locales se cargan sin 404 en navegador; comprobar los estilos y breakpoints sin procesos de compilación. No afirmar resultados hasta ejecutarlos. Si no se dispone del navegador, documentar el bloqueo y no marcar E2E como pasada. Antes de producción: ejecutar pruebas críticas también en PostgreSQL y `python manage.py check --deploy` con settings producción.
