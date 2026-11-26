# Design System — referencia visual oficial

Fuente: `../design/DevLead CRM.dc.html`, componentes `Avatar.dc.html` y `StatusBadge.dc.html` del ZIP final. Inspeccionar HTML y sección Design System al implementar cada vista. No ejecutar el prototipo: runtime/assets excluidos a propósito. No importar etiquetas x-dc, sc-if, sc-for, support.js, React ni Babel. Recrear logotipo geométrico de dos puntos y flecha con SVG local/CSS, sin recursos excluidos. No trasladar selector de rol demo ni sección de documentación visual a navegación final.

## Implementación de estilos
CSS nativo organizado en `static/css/base/`, `layout/`, `components/` y `pages/`. `main.css` sirve como entrada común; todos los archivos son editables directamente, sin paso de transformación. Declarar los tokens en `:root` (`--color-primary`, `--color-background`, `--color-surface`, `--color-text`, `--spacing-*`, `--radius-*`) y reutilizarlos con `var()`. Emplear Grid/Flexbox, media queries y estados de foco nativos; no duplicar valores ni depender de clases de un framework. Conservar el aspecto y la accesibilidad del HTML de referencia. Ver `architecture.md` para la carga de archivos y las dependencias locales.

## Tokens
| Token | Valor |
|---|---|
| primary / hover / soft | #4F46E5 / #4338CA / #EEF2FF |
| background / surface | #F7F7F9 / #FFFFFF |
| heading / body / muted | #15161C / #374151 / #6B7280 |
| input border / card border | #D1D5DB / #E5E7EB |
| success / danger / info / warning | #15803D / #DC2626 / #2563EB / #D97706 |
| negotiation | #7C3AED |

Inter 400/500/600/700/800; fallback system sans. Referencia de tamaños px 32 display, 22 formulario, 19 ficha, 16.5 título página, 15 sección, 14 cuerpo, 13 tabla, 12 meta. Evitar texto informativo inferior a 12; escala relativa rem. Espaciado 4/6/8/10/12/14/16/20/24/32 px; radios discretos 5–10px (avatares circulares), bordes 1px, sombras suaves solo menús/modales. Ajustar contraste WCAG AA como objetivo; no usar color solo. Focus visible 2px primario + offset. Reducir animaciones con prefers-reduced-motion.

| Estado | Texto | Fondo |
|---|---|---|
| Nuevo contacto | #6B7280 | #F3F4F6 |
| Contactado | #2563EB | #EFF6FF |
| En negociación | #7C3AED | #F5F3FF |
| Propuesta enviada | #92400E | #FFFBEB |
| Ganado | #15803D | #F0FDF4 |
| Perdido | #DC2626 | #FEF2F2 |

Propuesta enviada oscurecida respecto al HTML para contraste. Verificar todos los pares y corregir si no cumplen. Seguimientos vencidos rojo, hoy ámbar oscuro, futuros índigo, completados verde; siempre texto.

## Componentes y comportamiento
- Sidebar con marca, navegación principal, administración solo admin, perfil/logout inferior; activo con fondo primario claro, colapsable en desktop; menú overlay en móvil, Escape/click fuera y foco restaurado.
- Header contextual y breadcrumbs; acciones primarias a la derecha o en fila inferior móvil. Iconos Lucide con nombre accesible para botones sin texto.
- Botones primario/secundario/destructivo/icono: default/hover/focus/disabled/loading; estados disabled no sustituir validación. Formularios agrupados, labels asociados, errores inline y resumen, required visible, campos inválidos aria-invalid y aria-describedby.
- Tablas compactas, encabezados ordenables con aria-sort, badges con texto, avatar iniciales escapadas, menú de acciones por permisos, paginación y filtros preservados. Sin resultados de búsqueda distinto de entidad vacía.
- KPI con etiqueta, valor y contexto; gráficos Chart.js con alternativa textual/tabla, leyenda y colores consistentes. Timeline ordenado por fecha, icono, autor, descripción y seguimiento si existe.
- Kanban seis columnas con conteo y suma; cards con nombre, empresa, servicio, valor, comercial y fecha pendiente, selector de estado. Scroll horizontal dentro del tablero, no del body.
- Modales destructivos/confirmaciones: título, consecuencias, cancelar y confirmar; focus trap, Escape, retorno foco, scroll vertical. Fallback a página/formulario servidor si JS desactivado. Toast/mensajes accesibles, no ocultar errores importantes automáticamente. Loading/skeleton solo donde real, no simular carga.

## Responsive
Referencia breakpoints 1280,1024,900,768,480 px. Validar 1440/1280/768/390: desktop 5 KPI cuando caben; <=1280 3, <=768 2 o 1 si necesario; <=1024 sidebar overlay; <=900 paneles apilados; <=768 formularios 1 columna, header wrap; <=480 login una columna, controles icon-only con accessible name. Tablas/pipeline scroll interno y acciones accesibles. Modales dentro viewport, sin scroll global lateral. No truncar datos importantes sin alternativa. Verificar 200% zoom, teclado y foco antes de cerrar.
