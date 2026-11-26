# Reglas de negocio — fuente normativa
Cada ID es estable. El criterio de prueba es una expectativa, no una prueba ejecutada. Las especificaciones referencian estos IDs. Los detalles de esquema y autorización se encuentran en sus documentos normativos.

## AUTH
| ID | Requisito | Comprobación de aceptación |
|---|---|---|
| AUTH-01 | No existe registro público. | GET/POST a ruta de registro no disponible; anónimo no crea usuarios. |
| AUTH-02 | Cuando un usuario proporciona username y contraseña válidos y está activo, iniciar sesión; comparar username sin distinguir mayúsculas. | Credenciales válidas (incluida variante de mayúsculas) autentican; inválidas no. |
| AUTH-03 | Solo un administrador activo crea cuentas y asigna su rol inicial. | Comercial recibe 403 en GET y POST; admin crea cuenta con rol válido. |
| AUTH-04 | Username y email de cuenta son obligatorios y únicos sin distinguir mayúsculas; nombre y apellidos obligatorios. | Variantes de mayúsculas y campos vacíos son rechazados; constraint evita duplicados directos. |
| AUTH-05 | Usar hash y validadores de contraseña Django para alta, cambio y reset. | check_password funciona, BD no contiene texto plano; contraseña débil rechazada. |
| AUTH-06 | Usuario inactivo no puede iniciar sesión ni continuar una sesión existente. | Desactivar cuenta sin cartera; siguiente petición de sesión previa redirige a login. |
| AUTH-07 | Anónimo no accede a ninguna información comercial. | GET y POST protegidos redirigen a login sin filtrar datos. |
| AUTH-08 | Cada usuario edita nombre, apellidos, email y contraseña propios; username/rol no editables en perfil. | POST manipulado no modifica rol ni usuario ajeno; cambio válido mantiene sesión. |
| AUTH-09 | Logout solo mediante POST con CSRF. | GET no cierra sesión; POST válido la cierra; CSRF ausente devuelve 403. |
| AUTH-10 | Un administrador no puede desactivarse a sí mismo. | POST de auto-desactivación rechazado. |
| AUTH-11 | No se puede desactivar al último administrador activo. | Operación rechazada; permanece al menos uno. |
| AUTH-12 | No se puede desactivar un comercial con clientes asignados, incluidos cerrados. | Con cualquier cliente se rechaza; tras reasignar todos se permite. |
| AUTH-13 | Usuarios no se eliminan físicamente ni cambian rol desde interfaz. Admin puede editar datos, resetear contraseña y reactivar. | No ruta de borrado/rol; reset invalida sesiones previas de la cuenta y autoría se conserva. |

## CLI
| ID | Requisito | Comprobación de aceptación |
|---|---|---|
| CLI-01 | Cada cliente tiene un comercial activo de rol sales; comercial que crea se autoasigna. | Admin elige comercial activo; manipular assigned_to como sales no cambia propietario; inactivo/admin rechazado. |
| CLI-02 | La empresa es opcional; se permite asociar una existente por selector mínimo ID/nombre. | Alta sin empresa y alta con empresa existente funcionan; ID inexistente rechazado. |
| CLI-03 | Valor estimado no negativo, Decimal con dos decimales, cero permitido. | 0 y 12,34 válidos; negativo, exceso de precisión o rango rechazados. |
| CLI-04 | Nombre y apellidos obligatorios; al menos email válido o teléfono no vacío. | Ambos medios vacíos o email inválido rechazan; solo teléfono válido acepta. |
| CLI-05 | Email de cliente no es único. | Dos clientes distintos pueden compartir email. |
| CLI-06 | Estado inicial por defecto new; si se selecciona un cerrado al crear, aplicar PIP-03. | Alta por defecto new sin closed_at; alta won con closed_at. |
| CLI-07 | Solo admin puede reasignar a comercial activo. | Comercial no puede reasignar mediante formulario o POST directo. |
| CLI-08 | Reasignación revoca acceso anterior de inmediato a cliente, interacciones, seguimientos y exportación. | Tras A -> B, A recibe 404, desaparece de listas y métricas. |
| CLI-09 | Nuevo responsable puede leer historial completo sin alterar autores. | B ve interacciones de A pero no puede editarlas/eliminarlas. |
| CLI-10 | Eliminar cliente autorizado elimina interacciones y seguimientos por cascada. | No quedan huérfanos; empresa y usuarios se conservan. |
| CLI-11 | Eliminar exige confirmación explícita mediante POST protegido. | GET no borra; POST autorizado y confirmado borra. |
| CLI-12 | Crear cliente no registra contacto; last_contact deriva de INT-09 a INT-11. | Cliente nuevo muestra Sin contactar. |
| CLI-13 | Buscar por nombre, apellidos, nombre completo, email o empresa, sin distinguir mayúsculas; filtrar por estado y admin por comercial. | Búsqueda parcial y nombre completo coinciden solo dentro de scope; combinaciones se intersectan. |
| CLI-14 | Ordenar nombre, valor, creación o último contacto en ambos sentidos; por defecto creación desc, nulos al final, PK desempata; paginar 8. | 9 registros muestran 8+1; filtros persisten y orden estable; query inválida usa default seguro. |

## COM
| ID | Requisito | Comprobación de aceptación |
|---|---|---|
| COM-01 | Solo admin crea, edita o elimina empresas. | Comercial 403 en acciones de gestión. |
| COM-02 | Una empresa puede tener cero o más clientes. | Empresa vacía válida y visible a admin. |
| COM-03 | Cliente tiene máximo una empresa. | Cambiar asociación no cambia otros clientes. |
| COM-04 | Empresa no tiene responsable comercial propio. | No campo owner en modelo/formulario/listado. |
| COM-05 | Comercial solo ve fichas y listado de empresas vinculadas a clientes propios. | Empresa ajena da 404; selector mínimo de CLI-02 es excepción explícita. |
| COM-06 | En empresa compartida, mostrar solo clientes e interacciones autorizados. | A ve su contacto, no contacto ni actividad de B. |
| COM-07 | No eliminar empresa con clientes asociados. | PROTECT y error amable; eliminar después de desvincular permitido. |
| COM-08 | Agregados y número de clientes de empresa se calculan sobre clientes autorizados. | Empresa compartida: total de A excluye valor de B. |
| COM-09 | Buscar nombre/sector, filtrar sector y ordenar nombre o número de clientes, paginar 8. | Orden y recuentos respetan scope, filtros y desempate PK. |

## INT
| ID | Requisito | Comprobación de aceptación |
|---|---|---|
| INT-01 | Toda interacción pertenece a cliente existente y autorizado. | POST con cliente ajeno o inexistente no crea registro. |
| INT-02 | Autor es usuario autenticado e inmutable; cliente inmutable al editar. | Manipular autor/cliente no altera relaciones. |
| INT-03 | Descripción no vacía y tipo válido obligatorios. | Whitespace y tipo inválido rechazados. |
| INT-04 | Fecha y hora de interacción no pueden ser futuras. | Futuro rechazado; pasado y presente aceptados con zona correcta. |
| INT-05 | Historial ordenado por fecha de interacción desc y PK desc. | Registro retroactivo aparece en posición cronológica. |
| INT-06 | Comercial edita/elimina solo sus interacciones de clientes actualmente asignados. | Interacción de otro autor visible pero escritura 403; cliente ajeno 404. |
| INT-07 | Admin edita/elimina cualquier interacción autorizada. | Admin modifica interacción de otro autor sin cambiar autor. |
| INT-08 | Reasignación no modifica autoría histórica. | A sigue figurando como autor tras A -> B. |
| INT-09 | Notas internas no cuentan como contacto realizado. | Solo nota no modifica último contacto. |
| INT-10 | Último contacto es Max(occurred_at) de llamada, correo, reunión o videollamada. | Editar/eliminar última interacción recalcula y no usa created_at. |
| INT-11 | Sin interacción de contacto mostrar Sin contactar. | Cliente sin contacto o solo notas muestra etiqueta. |
| INT-12 | Eliminar interacción conserva seguimiento y desvincula origen; editar no cambia seguimiento implícitamente. | SET_NULL preserva fecha/estado; editar descripción no reprograma. |
| INT-13 | Registrar interacción no cambia estado comercial automáticamente. | Registrar llamada deja status anterior. |

## FOL
| ID | Requisito | Comprobación de aceptación |
|---|---|---|
| FOL-01 | Máximo un seguimiento pendiente por cliente. | Segundo pendiente viola constraint; petición duplicada sin confirmación no genera duplicado. |
| FOL-02 | Conservar cualquier número de completados/cancelados. | Crear pendiente tras cerrar anterior conserva histórico. |
| FOL-03 | Programar al registrar interacción o independientemente desde ficha/seguimientos. | Alta con/sin origen funciona; origen del mismo cliente únicamente. |
| FOL-04 | Fecha nueva o reprogramada no anterior a hoy local. | Ayer rechaza; hoy acepta; datos históricos vencen por paso del tiempo. |
| FOL-05 | Si existe pendiente, pedir confirmación explícita antes de reprogramar; comprobar ID y versión/fecha vigente. | Sin confirmar no muta ni crea interacción parcial; confirmación obsoleta se rechaza. |
| FOL-06 | Reprogramar actualiza pendiente sin duplicarlo; nueva interacción confirmada sustituye origen; reprogramación directa conserva origen. | Mismo PK y fecha nueva, origen coherente. |
| FOL-07 | Completar pendiente registra completed_at. | POST válido cambia status y timestamp; repetición no cambia timestamp. |
| FOL-08 | Cancelar pendiente conserva registro y requiere confirmación. | Estado cancelled, completed_at nulo y registro histórico accesible. |
| FOL-09 | Completados/cancelados no se reprograman ni reabren. | POST directo no cambia estado ni fecha final. |
| FOL-10 | Responsable deriva del cliente actual. | Tras reasignación solo B accede; no campo owner duplicado. |
| FOL-11 | Completar no crea automáticamente interacción. | Número de interacciones permanece igual. |
| FOL-12 | Cambios comerciales no cancelan seguimientos automáticamente. | Pasar a won/lost conserva pendiente. |
| FOL-13 | Eliminar cliente elimina seguimientos. | Cascada sin huérfanos. |
| FOL-14 | Crear interacción con seguimiento es atómico; conflictos se comunican y no guardan parcialmente. | Fecha inválida o conflicto deja ambos modelos sin cambios. |
| FOL-15 | Categorías: pendiente y fecha < hoy vencido, = hoy para hoy, > hoy próximo; completados y cancelados por estado. | Fecha local congelada prueba límites; cancelado solo filtro/historial; orden pendientes fecha asc/PK. |

## PIP
| ID | Requisito | Comprobación de aceptación |
|---|---|---|
| PIP-01 | Todo cliente tiene un estado válido. | Choice inválido rechazado en formulario y DB. |
| PIP-02 | Transiciones libres entre seis estados; ganadas/perdidas alternativos. | Saltar, retroceder y reabrir permitidos con autorización. |
| PIP-03 | Pasar de activo a cerrado o crear cerrado registra closed_at actual. | new -> won fija timestamp. |
| PIP-04 | Reabrir a activo limpia closed_at. | won -> negotiation deja nulo. |
| PIP-05 | Cambiar won <-> lost actualiza closed_at. | Cambio de resultado fija nuevo timestamp. |
| PIP-06 | Guardar sin cambiar estado conserva closed_at. | Editar notas de won no altera cierre; POST repetido conserva fecha. |
| PIP-07 | Cada columna suma valor Decimal y cuenta clientes autorizados filtrados. | Totales no incluyen otros responsables ni filas fuera de filtros. |
| PIP-08 | Cambio por selector mediante POST CSRF, lógica compartida con Client. | No drag and drop; POST de cliente ajeno 404. |
| PIP-09 | Tarjeta muestra próximo pendiente y etiqueta de fecha si existe. | Pendiente hoy visible; completado no se muestra. |

## MET
| ID | Requisito | Comprobación de aceptación |
|---|---|---|
| MET-01 | Dashboard muestra total clientes, activos, valor activo, ganadas y tasa de cierre, más captación, estados, actividad y seguimientos. | Fixture con 2 ganados, 2 perdidos, 12 activos produce 16 total, 12 activos, 2 ganados, 50%. |
| MET-02 | Tasa = ganadas/(ganadas+perdidas)*100; sin cerradas 0% con aclaración. | 2/4=50%, cero denominador no falla; activos excluidos. |
| MET-03 | Periodos naturales locales mes, trimestre, año; creación por created_at y ganadas/perdidas/valor ganado/tasa por closed_at. | Límites inicio inclusivo, siguiente inicio exclusivo; cambiar periodo cambia resultados. |
| MET-04 | Cartera activa, distribución por estado/servicio actuales no se filtran por periodo; etiquetar como actuales. | Cambiar periodo no altera snapshot; no inferir historial. |
| MET-05 | Gráficos incluyen intervalos vacíos; dashboard últimos seis meses naturales incluyendo actual; analítica mes por día, trimestre/año por mes. | Sin registros muestra ceros; cambio año y trimestre correcto. |
| MET-06 | Todas las métricas y actividad respetan scope; rendimiento por comercial solo admin, atribución por asignación actual. | A no ve filas de B ni métricas globales; reabrir elimina cierre de conteo. |
| MET-07 | Actividad reciente por occurred_at desc, máximo 5; dashboard muestra hasta 5 pendientes por categoría con enlaces a filtros. | Incluye hoy, vencidos, próximos; enlace abre categoría correcta. |
| MET-08 | Valor ganado es presupuesto estimado de oportunidades actuales ganadas, no ingreso real. | Etiqueta/aclaración visible; Decimal y céntimos preservados. |

## CSV
| ID | Requisito | Comprobación de aceptación |
|---|---|---|
| CSV-01 | Exportar todos los clientes del queryset autorizado con filtros y orden del listado, no solo página actual. | 9 resultados paginados exportan 9; comercial excluye ajenos. |
| CSV-02 | CSV UTF-8 BOM, separador ;, cabecera española, fecha dd/mm/aaaa, importe decimal español y archivo devlead-clientes-AAAA-MM-DD.csv. | Parseo verifica columnas, acentos, comillas, saltos, nombre y BOM. |
| CSV-03 | Neutralizar fórmulas en texto no confiable antes de csv.writer. | Valores que empiezan con =,+,-,@, tab, CR/LF o espacios seguidos de fórmula no ejecutan fórmula; texto legítimo se conserva. |
