# Contrato de interfaz y navegación

Referencia visual: [design-system.md](design-system.md) y la interfaz implementada (el prototipo HTML original se retiró del repositorio tras la implementación). Enlaces y rutas propuestas en inglés, etiquetas españolas. Las reglas y permisos mandan sobre el prototipo. Todas las páginas de datos: estados vacío, sin resultados, error de validación, mensaje de éxito, confirmación destructiva, accesibilidad y responsive de design-system.md. GET solo lectura; formularios POST con CSRF y redirect seguro. Conservar filtros en paginación/ordenación; limpiar página al cambiar filtro.

| Pantalla / ruta propuesta | Datos y acciones | Estados / permisos |
|---|---|---|
| Login `/login/` | username, contraseña, mostrar/ocultar, entrar | Error genérico credenciales, next local; sin selector de rol, registro ni recuperación email |
| Dashboard `/` | 5 KPI, captación 6 meses, estados, vencidos/hoy/próximos, actividad, nuevo cliente/interacción | Scope por rol, enlaces a categoría, sin datos -> ceros y orientación |
| Clientes `/clients/` | tabla nombre, empresa, email, estado, servicio, valor, responsable, creación, último contacto, acciones; búsqueda, filtros, orden, 8/pág, CSV | admin filtro comercial; comercial solo propios; vacíos diferenciados |
| Cliente `/clients/<pk>/` | contacto, empresa, cargo, notas, responsable, servicio, valor, estado, creación, último contacto, pendiente; timeline | Sin contactar/empresa/pendiente; editar/eliminar; programar/completar/reprogramar/cancelar, interacción con permisos |
| Alta/edición `/clients/new/`, `/clients/<pk>/edit/` | nombre, apellidos, email, teléfono, cargo, empresa, responsable admin, estado, servicio, valor, notas | campos obligatorios y errores; sales responsable fijo; confirmación borrado separada |
| Empresas `/companies/` | tabla nombre, sector, web, contactos, acciones; búsqueda/sector, ordenar, 8/pág | admin alta/edición/borrado; sales vinculadas, solo lectura |
| Empresa `/companies/<pk>/` | nombre, sector, sitio, email/teléfono/dirección, descripción, clientes, valor, actividad autorizada | sin responsable independiente; enlace a cliente autorizado; borrado bloqueado si contactos |
| Empresa alta/edición | campos Company; guardar/cancelar | admin; URL válida http/https, error inline |
| Interacción alta `/interactions/new/` y edición por PK | cliente (preseleccionado en ficha), tipo, fecha/hora, descripción, fecha seguimiento opcional al alta | lista scopeada; autor/cliente inmutables al editar; confirmar reprogramación si pendiente; errores visibles |
| Seguimientos `/followups/` | vencidos/hoy/próximos/completados, cancelados por filtro; fecha, cliente/empresa, origen, responsable, estado; crear, completar, reprogramar, cancelar, enlace ficha/registro interacción | scope, filtros por estado/fecha inclusiva, orden fecha; finales sin mutaciones; origen ausente se indica |
| Pipeline `/clients/pipeline/` | seis columnas, count/suma, tarjetas con seguimiento, selector estado, búsqueda y filtro comercial admin | columnas vacías se mantienen; no drag; cambio POST, error recuperable |
| Estadísticas `/analytics/` | periodo mes/trimestre/año; nuevos, ganados/perdidos, tasa, valor ganado, cartera actual, gráficos, rendimiento admin | aclarar snapshot actual, cero denominador, gráficos accesibles y sin datos |
| Equipo `/team/` | nombre/email/rol/estado, clientes, activos/ganados, crear/editar/reset/activar/desactivar/asignar | admin; contraseña inicial, advertencia bloqueante si cartera; usuario inactivo excluido de asignación; no cambio rol |
| Perfil `/profile/` | nombre/apellidos/email, rol/username read-only, cambio password, logout | datos actuales precargados desde ambos accesos; errores validación |
| Errores | 403,404,500 | español, acción volver a inicio/login, sin datos sensibles/traceback en producción |

## Navegación
Principal Dashboard, Clientes, Empresas, Pipeline comercial, Seguimientos, Estadísticas; administración Equipo comercial solo admin, Configuración/perfil para ambos. Perfil puede estar en pie de sidebar. Logout POST. Ruta / exportación y acciones auxiliares con namespaces; URL exacta de mutación se define en planes sin romper contratos. No crear pantallas adicionales de prototipo. Fichas y formularios comparten layout; modales pueden ser progressive enhancement sobre páginas de confirmación funcionales.

## Mensajes y formato
Fechas dd/mm/aaaa, hora HH:mm, dinero EUR es-ES con dos decimales donde relevante; valor cero no significa desconocido a nivel de modelo. Texto sin contacto y sin seguimiento explícitos. Errores específicos de validación pero genéricos para acceso y login. Mostrar contraseña nunca persiste ni se devuelve. No usar datos hardcodeados de demo en vistas.

## CSV — columnas exactas en orden
Nombre; Apellidos; Email; Teléfono; Cargo; Empresa; Servicio; Estado comercial; Valor estimado; Comercial responsable; Fecha de creación; Último contacto. Campos opcionales vacíos; fecha de último contacto vacía cuando no existe. Etiquetas de estado/servicio en español. Importe decimal con coma y dos decimales, sin símbolo EUR dentro de la celda numérica.
