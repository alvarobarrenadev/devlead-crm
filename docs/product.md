# Producto y alcance v1.0

## Visión
DevLead es un CRM B2B para una agencia tecnológica ficticia (Vortex Digital). Centraliza contactos, conversaciones y próximos pasos, con pipeline y métricas. Proyecto académico de Django y pieza de portfolio; una sola agencia, una oportunidad por cliente. No es contabilidad ni un CRM multitenant.

## Usuarios
Administrador: gestiona cartera global, empresas y equipo. Comercial: gestiona clientes asignados y seguimiento diario, ve empresas vinculadas y métricas propias. Sin registro público. Español, EUR, fechas españolas, zona Europe/Madrid.

## Incluido
Autenticación y perfil; equipo y asignación; CRUD empresas, clientes e interacciones; búsqueda por nombre/email/empresa, filtros, ordenación, paginación; seguimiento pendiente por cliente; pipeline de seis estados con selector; dashboard; estadísticas por periodo; exportación CSV; responsive y errores 403/404/500. El dashboard y estadísticas son páginas diferentes. El cambio de rol de demostración y el Design System del prototipo no se implementan como pantallas del producto.

## Excluido
Drag and drop, modo oscuro, IA, WhatsApp, correo automático, pagos, facturación, importación masiva, API REST pública, chat, multitenancy, múltiples oportunidades por cliente, recuperación pública por correo, historial completo de cambios de estado, automatizaciones y calendario avanzado. Despliegue público opcional y fuera del cierre local.

## Trazabilidad académica
Página 7 del PDF: CRM Básico. Modelos sugeridos Client, Interaction, User y Company; CRUD clientes/interacciones, asignación comercial y buscador por nombre/email/empresa son obligatorios. Estadísticas y exportación Excel o CSV son extras elegidos. FollowUp es ampliación deliberada. Consultar `traceability.md`.

## Decisiones consolidadas y precisiones para evitar ambigüedad
- Revisión v1.1 aprobada por el usuario: CSS nativo en lugar de un preprocesador, sin compilación de estilos ni procesos de desarrollo adicionales. Decisión técnica complementaria: incorporar Chart.js y Lucide como distribuciones locales versionadas, sin requerir Node o gestor de paquetes JS. El alcance funcional permanece igual.
- Última versión estable Django, no 5.x; 6.1.3 a fecha del paquete, fijar la versión vigente al inicializar. El prototipo HTML original se usó como referencia visual y se retiró del repositorio tras la implementación.
- Un comercial crea clientes autoasignados y puede eliminar los propios, con confirmación y cascada; se prohíbe eliminar empresas con contactos. No eliminar usuarios; bloquear desactivación propia, último admin y comercial con cartera. Roles inmutables en UI. Los administradores también pueden gestionar su perfil.
- Precisiones editoriales necesarias (no nuevas funcionalidades): los selectores de empresa muestran únicamente ID/nombre de todas las empresas existentes para permitir asociación; el resto de datos exige acceso vinculado. Los presupuestos admiten céntimos. La edición de una interacción no cambia cliente ni autor, ni modifica seguimiento implícitamente; se reprograma por su acción explícita. Se permite programar seguimiento independiente desde ficha o seguimientos para clientes autorizados, sin interacción origen. Cancelar se confirma y registra estado; no requiere nuevo campo de fecha. La reprogramación conserva origen, salvo nueva interacción confirmada, que pasa a ser el origen. Si el pendiente cambia entre pantalla de confirmación y POST, rechazar y pedir revisar. El restablecimiento por administrador usa contraseña nueva validada, no envío por email. No mostrar credenciales demo en login de producción.
- Para facilitar el orden de fases, la regla de cierre comercial se implementa con Client en SPEC-005 y se reutiliza en SPEC-008. Gestión de equipo sin reasignación ni desactivación de comerciales hasta que exista Client (SPEC-005); creación de interacción con seguimiento se activa en SPEC-007. Ninguna fase se considera completa con su cierre diferido sin registrar la dependencia.
- Estadísticas son una fotografía de datos existentes; atribución por responsable actual, no histórico. Eliminar o reabrir modifica resultados históricos; no simular ingresos. Períodos naturales, límites locales.
- Si una precisión editorial no encaja con la expectativa del usuario, modificar la fuente normativa antes de implementar la tarea afectada, no ampliar alcance por cuenta propia.
