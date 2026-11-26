# SPEC-010 — Estadísticas y exportación
**Estado:** implementada y verificada (ver [tasks.md](tasks.md)).  
**Dependencias:** SPEC-009.
## Historia de usuario
Como usuario, quiero analizar resultados por periodo y exportar mi cartera filtrada, sin exponer datos ajenos.
## Fuentes normativas
[constitution](../../docs/constitution.md) · [product](../../docs/product.md) · [architecture](../../docs/architecture.md) · [data-model](../../docs/data-model.md) · [business-rules](../../docs/business-rules.md) · [permissions](../../docs/permissions.md) · [design-system](../../docs/design-system.md) · [ui-specification](../../docs/ui-specification.md) · [security](../../docs/security.md) · [testing-strategy](../../docs/testing-strategy.md) · [deployment](../../docs/deployment.md)
## Requisitos y aceptación (EARS adaptado)
Los requisitos citados conservan sus IDs de negocio. El criterio describe el resultado esperado; no implica ejecución. Si hay un requisito diferido, rige el roadmap.
| ID | Requisito | Criterio de aceptación verificable |
|---|---|---|
| MET-01 | Dashboard muestra total clientes, activos, valor activo, ganadas y tasa de cierre, más captación, estados, actividad y seguimientos. | Fixture con 2 ganados, 2 perdidos, 12 activos produce 16 total, 12 activos, 2 ganados, 50%. |
| MET-02 | Tasa = ganadas/(ganadas+perdidas)*100; sin cerradas 0% con aclaración. | 2/4=50%, cero denominador no falla; activos excluidos. |
| MET-03 | Periodos naturales locales mes, trimestre, año; creación por created_at y ganadas/perdidas/valor ganado/tasa por closed_at. | Límites inicio inclusivo, siguiente inicio exclusivo; cambiar periodo cambia resultados. |
| MET-04 | Cartera activa, distribución por estado/servicio actuales no se filtran por periodo; etiquetar como actuales. | Cambiar periodo no altera snapshot; no inferir historial. |
| MET-05 | Gráficos incluyen intervalos vacíos; dashboard últimos seis meses naturales incluyendo actual; analítica mes por día, trimestre/año por mes. | Sin registros muestra ceros; cambio año y trimestre correcto. |
| MET-06 | Todas las métricas y actividad respetan scope; rendimiento por comercial solo admin, atribución por asignación actual. | A no ve filas de B ni métricas globales; reabrir elimina cierre de conteo. |
| MET-07 | Actividad reciente por occurred_at desc, máximo 5; dashboard muestra hasta 5 pendientes por categoría con enlaces a filtros. | Incluye hoy, vencidos, próximos; enlace abre categoría correcta. |
| MET-08 | Valor ganado es presupuesto estimado de oportunidades actuales ganadas, no ingreso real. | Etiqueta/aclaración visible; Decimal y céntimos preservados. |
| CSV-01 | Exportar todos los clientes del queryset autorizado con filtros y orden del listado, no solo página actual. | 9 resultados paginados exportan 9; comercial excluye ajenos. |
| CSV-02 | CSV UTF-8 BOM, separador ;, cabecera española, fecha dd/mm/aaaa, importe decimal español y archivo devlead-clientes-AAAA-MM-DD.csv. | Parseo verifica columnas, acentos, comillas, saltos, nombre y BOM. |
| CSV-03 | Neutralizar fórmulas en texto no confiable antes de csv.writer. | Valores que empiezan con =,+,-,@, tab, CR/LF o espacios seguidos de fórmula no ejecutan fórmula; texto legítimo se conserva. |

## Casos límite / límites de alcance
No histórico real de pipeline ni datos contables. CSV solo clientes; Excel nativo excluido.

## Requisitos transversales
Aplicar los SEC pertinentes, autorización de servidor, errores y validaciones accesibles, fechas locales, operaciones POST/CSRF, pruebas negativas y diseño responsive. Consultar matriz de permisos; no aceptar un caso feliz como prueba de seguridad.

## Cierre
Comprobar criterios, tareas, pruebas de regresión y dependencias diferidas según [roadmap](../../docs/implementation-roadmap.md). No declarar fase completada si falta evidencia.
