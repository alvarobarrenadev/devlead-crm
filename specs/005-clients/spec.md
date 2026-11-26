# SPEC-005 — Clientes, cartera y búsqueda
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-002, SPEC-003, SPEC-004.
## Historia de usuario
Como comercial, quiero gestionar mi cartera y buscar clientes; como administrador, quiero distribuirla sin filtrar datos entre comerciales.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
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
| COM-05 | Comercial solo ve fichas y listado de empresas vinculadas a clientes propios. | Empresa ajena da 404; selector mínimo de CLI-02 es excepción explícita. |
| COM-06 | En empresa compartida, mostrar solo clientes e interacciones autorizados. | A ve su contacto, no contacto ni actividad de B. |
| COM-07 | No eliminar empresa con clientes asociados. | PROTECT y error amable; eliminar después de desvincular permitido. |
| COM-08 | Agregados y número de clientes de empresa se calculan sobre clientes autorizados. | Empresa compartida: total de A excluye valor de B. |
| COM-09 | Buscar nombre/sector, filtrar sector y ordenar nombre o número de clientes, paginar 8. | Orden y recuentos respetan scope, filtros y desempate PK. |
| AUTH-12 | No se puede desactivar un comercial con clientes asignados, incluidos cerrados. | Con cualquier cliente se rechaza; tras reasignar todos se permite. |
| PIP-01 | Todo cliente tiene un estado válido. | Choice inválido rechazado en formulario y DB. |
| PIP-02 | Transiciones libres entre seis estados; ganadas/perdidas alternativos. | Saltar, retroceder y reabrir permitidos con autorización. |
| PIP-03 | Pasar de activo a cerrado o crear cerrado registra closed_at actual. | new -> won fija timestamp. |
| PIP-04 | Reabrir a activo limpia closed_at. | won -> negotiation deja nulo. |
| PIP-05 | Cambiar won <-> lost actualiza closed_at. | Cambio de resultado fija nuevo timestamp. |
| PIP-06 | Guardar sin cambiar estado conserva closed_at. | Editar notas de won no altera cierre; POST repetido conserva fecha. |

## Casos límite / límites de alcance
No implementar pipeline visual todavía. Todas las mutaciones de estado pasan por servicio de esta fase. Las pruebas completas de reasignación se amplían en 007 y 010.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
