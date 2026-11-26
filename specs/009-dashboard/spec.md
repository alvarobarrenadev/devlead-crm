# SPEC-009 — Dashboard
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-007, SPEC-008.
## Historia de usuario
Como usuario, quiero conocer mi cartera y las tareas de hoy de un vistazo.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| MET-01 | Dashboard muestra total clientes, activos, valor activo, ganadas y tasa de cierre, más captación, estados, actividad y seguimientos. | Fixture con 2 ganados, 2 perdidos, 12 activos produce 16 total, 12 activos, 2 ganados, 50%. |
| MET-02 | Tasa = ganadas/(ganadas+perdidas)*100; sin cerradas 0% con aclaración. | 2/4=50%, cero denominador no falla; activos excluidos. |
| MET-05 | Gráficos incluyen intervalos vacíos; dashboard últimos seis meses naturales incluyendo actual; analítica mes por día, trimestre/año por mes. | Sin registros muestra ceros; cambio año y trimestre correcto. |
| MET-06 | Todas las métricas y actividad respetan scope; rendimiento por comercial solo admin, atribución por asignación actual. | A no ve filas de B ni métricas globales; reabrir elimina cierre de conteo. |
| MET-07 | Actividad reciente por occurred_at desc, máximo 5; dashboard muestra hasta 5 pendientes por categoría con enlaces a filtros. | Incluye hoy, vencidos, próximos; enlace abre categoría correcta. |
| MET-08 | Valor ganado es presupuesto estimado de oportunidades actuales ganadas, no ingreso real. | Etiqueta/aclaración visible; Decimal y céntimos preservados. |

## Casos límite / límites de alcance
Dashboard sin filtro periodo: snapshot actual y captación seis meses. Analítica con periodos en 010.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
