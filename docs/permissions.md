# Autorización — matriz normativa

Roles de negocio admin y sales (no is_staff/is_superuser como sustituto). Toda consulta/mutación requiere usuario activo autenticado. Anónimo redirige a login, rol no autorizado 403, objeto inexistente o ajeno 404. Operación de autoría no permitida sobre objeto visible: 403. No revelar datos ajenos en mensajes, filtros, agregados, errores ni exportación.

| Recurso / operación | Admin | Sales |
|---|---|---|
| Clientes list/detail/search/export | Todos | assigned_to=request.user |
| Crear cliente | Elige sales activo | Autoasignado |
| Editar/eliminar/cambiar estado | Todos | Solo propios |
| Reasignar | Sí | No |
| Empresas list/detail | Todas | Vinculadas a al menos un cliente propio |
| Selector de empresa en alta/edición | ID/nombre de todas | ID/nombre de todas, sin más campos (excepción explícita) |
| Crear/editar/eliminar empresa | Sí | No |
| Contactos/actividad/totales empresa | Todos de empresa | Solo contactos propios y datos derivados |
| Interacciones read/create | Todos los clientes | Clientes propios |
| Interacciones edit/delete | Todas | Cliente propio y created_by=request.user |
| Seguimientos read/create/reprogram/complete/cancel | Todos | Cliente propio |
| Dashboard/analítica | Global; rendimiento comercial | Propia; sin rendimiento de otros |
| Equipo list/create/edit/reset/activate/deactivate/assign | Sí, con reglas AUTH | No |
| Perfil/cambio password/logout | Propio | Propio |

## Patrón de implementación
Centralizar `visible_clients(user)`, `visible_companies(user)`, `visible_interactions(user)`, `visible_followups(user)`; derivar las tres últimas de clientes autorizados (empresa distinct). En GET y POST recuperar objeto por queryset acotado con get_object_or_404; para interacción visible verificar autor al escribir. Crear interacción/seguimiento: queryset de opciones autorizado y nueva comprobación en servicio. No confiar en hidden fields; role, owner, autor, closed_at y timestamps no editables por usuario salvo asignación explícita admin. En empresa usar conteos y sumas scopeados, no reverse relation sin filtrar. Equipo y métricas globales con guard de rol.

## Casos de seguridad
Fixture A/B (sales activos), admin y desactivado; empresa compartida y exclusiva. A intenta GET y POST de IDs de B, query strings con owner ajeno, exportación, interacción de B y seguimientos; 404 o 403 según contrato. A puede ver interacción histórica de B en su cliente reasignado pero no editarla. B debe ganar acceso tras reasignación y A perderlo en todos los endpoints. Probar selectores y HTML, no solo status HTTP. Verificar `is_staff=True` sin role admin no otorga permisos comerciales; no exponer admin técnico a usuarios ordinarios. No usar permisos de interfaz como control.
