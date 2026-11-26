# Roadmap de implementación
Estado: las 11 fases están implementadas y cerradas (26/11/2026). Evidencia de cada fase en su `tasks.md` y cobertura de requisitos en [traceability.md](traceability.md).
## Secuencia
| Fase | Dependencia | Objetivo / gate |
|---|---|---|
| [001 Fundamentos y layout](../specs/001-foundation/spec.md) | — | No crear dashboard falso ni CRUD provisional. El modelo User se crea aquí para evitar migraciones inconsistentes; autenticación real en 002. |
| [002 Autenticación y perfil](../specs/002-authentication/spec.md) | 001 | Creación de usuarios y reset por admin se hacen en 003. No mostrar enlaces a recuperación pública. |
| [003 Gestión del equipo](../specs/003-team-management/spec.md) | 002 | AUTH-12 y asignación de clientes se cierran en 005; SPEC-003 no debe declarar esas operaciones completadas. |
| [004 Gestión de empresas](../specs/004-companies/spec.md) | 003 | COM-05/06/08 y parte de COM-07/09 dependen de Client; actividad de 006. No ampliar permisos temporales. |
| [005 Clientes, cartera y búsqueda](../specs/005-clients/spec.md) | 002, 003, 004 | No implementar pipeline visual todavía. Todas las mutaciones de estado pasan por servicio de esta fase. Las pruebas completas de reasignación se amplían en 007 y 010. |
| [006 Interacciones e historial](../specs/006-interactions/spec.md) | 005 | Creación atómica con seguimiento, edición sin efecto en seguimiento y SET_NULL se cierran en 007. |
| [007 Seguimientos](../specs/007-followups/spec.md) | 006 | Un solo pendiente por cliente. No cron, Celery, email ni scheduler. |
| [008 Pipeline comercial](../specs/008-sales-pipeline/spec.md) | 005, 007 | No historial de transiciones, drag and drop ni estados configurables. |
| [009 Dashboard](../specs/009-dashboard/spec.md) | 007, 008 | Dashboard sin filtro periodo: snapshot actual y captación seis meses. Analítica con periodos en 010. |
| [010 Estadísticas y exportación](../specs/010-analytics-export/spec.md) | 009 | No histórico real de pipeline ni datos contables. CSV solo clientes; Excel nativo excluido. |
| [011 Validación final y entrega](../specs/011-final-validation/spec.md) | 010 | No despliegue ni infraestructura en esta fase. Los requisitos de producción quedan como checklist condicionado. |

## Integraciones diferidas obligatorias
| Desde | Cierre | Requisitos |
|---|---|---|
| 003 | 005 | AUTH-12, asignación y métricas de equipo |
| 004 | 005 | COM-05 a COM-09: relación Client, permisos, PROTECT y agregados |
| 004/005 | 006 | COM-06, INT-05 a INT-11: actividad empresa, historial y último contacto |
| 005 | 006/007 | CLI-08 a CLI-12: cascada, autoría, reasignación y seguimiento |
| 006 | 007 | INT-12, FOL-03/FOL-14: origen y creación atómica |
| 005 | 008 | PIP-01 a PIP-09: reutilizar servicio de cierre, tablero y selector |
| 005/007 | 010 | CLI-08, MET-06, CSV-01: revocación de acceso en métricas y exportación |

Las fases intermedias pueden avanzar con integración diferida explícita, pero no marcar como satisfecho el requisito no implementado. SPEC-011 cierra todo.
## Prioridades
001–007 cubren el núcleo exigido por el máster (CRUD, asignación, búsqueda). 008–010 añaden diferenciación sin modificar alcance; 011 integra y documenta. Si falta tiempo, informar al usuario y priorizar el núcleo, no eliminar requisitos unilateralmente.
## Gate por fase
Leer spec/plan/tasks y reglas; implementar incrementalmente; ejecutar pruebas previstas; revisar diff, migraciones, seguridad y UI; registrar evidencia real. No generar nuevas specs redundantes ni implementar fuera del alcance.
