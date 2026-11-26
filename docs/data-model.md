# Modelo de datos — contrato técnico

Cinco modelos; claves primarias BigAutoField. Nombres en inglés. `created_at`/`updated_at` con auto_now_add/auto_now donde se indican. `USE_TZ=True`; fechas de negocio en Europe/Madrid. Las migraciones iniciales se crean por fase; no editar migraciones aplicadas.

## User (accounts.User, AbstractUser)
Campos heredados: username (150), first_name, last_name, email, password hash, is_active, is_staff, is_superuser, date_joined, last_login. Nombre, apellidos y email obligatorios en formularios/manager; `role` CharField(10), choices admin/sales, por defecto sales. Restricciones funcionales case-insensitive `Lower(username)` y `Lower(email)` además del username único nativo, email no vacío; normalizar trim y email lower. Autenticación por username (insensible a mayúsculas; backend mínimo derivado de ModelBackend, conserva user_can_authenticate y comportamiento de seguridad). Superuser bootstrap role=admin, no promover is_staff/is_superuser desde UI. Crear contraseña con set_password, validadores Django. No borrar usuarios; PROTECT desde relaciones. Roles inmutables en UI. Los usuarios admin de negocio no requieren acceso al admin de Django.

## Company (companies.Company)
| Campo | Tipo / restricciones |
|---|---|
| name | CharField(150), obligatorio |
| sector | CharField(100), blank |
| website | URLField(200), blank, http/https |
| email | EmailField, blank |
| phone | CharField(30), blank |
| address | CharField(255), blank |
| description | TextField, blank |
| created_at, updated_at | DateTimeField automáticos |

Sin responsable. No exigir unicidad de nombre. Cliente -> empresa opcional, PROTECT. Bloquear borrado si hay contactos.

## Client (clients.Client)
| Campo | Tipo / restricciones |
|---|---|
| first_name, last_name | CharField(100), no vacíos |
| email | EmailField, blank, no único |
| phone | CharField(30), blank |
| position | CharField(100), blank |
| company | FK Company null/blank, PROTECT, related_name=clients |
| assigned_to | FK User obligatorio, PROTECT, related_name=assigned_clients; activo y sales |
| service | CharField(32), choices abajo |
| status | CharField(20), choices abajo, default new |
| estimated_value | DecimalField(12,2), default 0, >=0 |
| notes | TextField, blank |
| closed_at | DateTimeField null/blank, gestionado por servicio |
| created_at, updated_at | DateTimeField automáticos |

Al menos email o teléfono no vacío (trim en formularios/servicio, check no ambos vacíos); no guardar `last_contact`. Estado y servicio con CheckConstraint de choices. Check de closed_at: nulo exactamente en estados activos; no nulo en cerrados. Índices en status, created_at, closed_at y compuesto assigned_to/status; FKs indexadas por defecto. `last_contact` se anota con Max de occurred_at de tipos de contacto, no notas. Resolver orden nulos al final y desempate PK.

Estados (valor interno -> etiqueta): new Nuevo contacto; contacted Contactado; negotiation En negociación; proposal_sent Propuesta enviada; won Ganado; lost Perdido. Los cuatro primeros activos. Servicios: web Desarrollo web; ecommerce Comercio electrónico; web_app Aplicación web; mobile_app Aplicación móvil; redesign Rediseño web; maintenance Mantenimiento; consulting Consultoría tecnológica; seo SEO; other Otros.

## Interaction (interactions.Interaction)
| Campo | Tipo / restricciones |
|---|---|
| client | FK Client CASCADE, related_name=interactions |
| created_by | FK User PROTECT, related_name=created_interactions, inmutable |
| type | CharField(16), choices call/email/meeting/video_call/note |
| description | TextField obligatorio, trim |
| occurred_at | DateTimeField, no futuro en validación |
| created_at, updated_at | DateTimeField automáticos |

Tipos: Llamada telefónica, Correo electrónico, Reunión, Videollamada, Nota interna. Check choices. Índice (client, occurred_at). Cliente inmutable en edición. Autor actual al crear; no inferirlo del responsable. Orden occurred_at desc, pk desc.

## FollowUp (followups.FollowUp)
| Campo | Tipo / restricciones |
|---|---|
| client | FK Client CASCADE, related_name=followups |
| source_interaction | FK Interaction null/blank, SET_NULL, related_name=followups |
| due_date | DateField obligatorio |
| status | CharField(12) pending/completed/cancelled, default pending |
| completed_at | DateTimeField null/blank |
| created_at, updated_at | DateTimeField automáticos |

UniqueConstraint(fields=['client'], condition=Q(status='pending')) para pendiente único. Check status válido y completed_at no nulo si y solo si completed. Índice (status,due_date). Validar source_interaction.client_id==client_id dentro de servicio. No campo assigned_to ni next_date duplicado; derivar de Client y FollowUp. Pendientes vencidos/hoy/futuros son categorías calculadas.

## Integridad transversal
No usar `save()` como sustituto de validación completa: ModelForms + servicios y constraints, paths de escritura controlados (incluido seed y admin técnico si se expone). Validar usuario asignado activo/sales y desactivación/reasignación transaccionalmente con orden de bloqueo consistente. No bypass por bulk_update. SQLite permite restricciones parciales/funcionales compatibles; comprobar migraciones y pruebas en PostgreSQL si se despliega. Borrados: Client CASCADE interacciones/seguimientos; Company PROTECT; User PROTECT; Interaction SET_NULL en seguimiento. No historial avanzado ni modelos adicionales.
