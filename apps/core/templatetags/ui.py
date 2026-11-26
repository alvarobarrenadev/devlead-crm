import re

from django import template
from django.templatetags.static import static
from django.utils.html import format_html

register = template.Library()

ICON_NAME = re.compile(r"^[a-z0-9-]+$")


@register.simple_tag
def icon(name, css_class="", label=""):
    """Render a Lucide icon from the local sprite.

    Decorative by default (aria-hidden). Pass ``label`` for a standalone icon
    that needs an accessible name.
    """
    if not ICON_NAME.match(name or ""):
        raise template.TemplateSyntaxError(f"Nombre de icono no válido: {name!r}")
    href = f"{static('vendor/lucide/sprite.svg')}#{name}"
    classes = f"icon {css_class}".strip()
    if label:
        return format_html(
            '<svg class="{}" role="img" aria-label="{}" focusable="false">'
            '<use href="{}"></use></svg>',
            classes,
            label,
            href,
        )
    return format_html(
        '<svg class="{}" aria-hidden="true" focusable="false"><use href="{}"></use></svg>',
        classes,
        href,
    )


@register.filter
def initials(value):
    """Up to two uppercase initials from the first two words of a name."""
    parts = str(value or "").split()
    return "".join(part[0] for part in parts[:2]).upper()


WIDGET_CLASSES = {
    "select": "select",
    "selectmultiple": "select",
    "textarea": "textarea",
}


@register.filter
def widget(bound_field, extra_class=""):
    """Render a form widget with design classes and ARIA error wiring."""
    widget_type = bound_field.widget_type
    css = WIDGET_CLASSES.get(widget_type, "input")
    if widget_type in ("checkbox", "radioselect", "checkboxselectmultiple"):
        css = ""
    attrs = {}
    classes = f"{css} {extra_class}".strip()
    if classes:
        existing = bound_field.field.widget.attrs.get("class", "")
        attrs["class"] = f"{existing} {classes}".strip()
    described_by = []
    if bound_field.help_text:
        described_by.append(f"{bound_field.auto_id}_help")
    if bound_field.errors:
        attrs["aria-invalid"] = "true"
        described_by.append(f"{bound_field.auto_id}_error")
    if described_by:
        attrs["aria-describedby"] = " ".join(described_by)
    return bound_field.as_widget(attrs=attrs)


@register.inclusion_tag("components/sort_header.html", takes_context=True)
def sort_header(context, field, label, current, css_class=""):
    """Sortable column header with aria-sort; toggles asc/desc and resets the page."""
    if current == field:
        state, next_sort, icon_name = "ascending", f"-{field}", "arrow-up"
    elif current == f"-{field}":
        state, next_sort, icon_name = "descending", field, "arrow-down"
    else:
        state, next_sort, icon_name = "none", field, "arrow-up-down"
    params = context["request"].GET.copy()
    params["sort"] = next_sort
    params.pop("page", None)
    return {
        "label": label,
        "state": state,
        "href": f"?{params.urlencode()}",
        "icon_name": icon_name,
        "css_class": css_class,
    }


@register.filter
def money(value):
    """Format a Decimal as Spanish euros: 12500.5 -> "12.500,50 €" (no float conversion)."""
    from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

    try:
        amount = Decimal(value or 0).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError):
        return ""
    sign = "-" if amount < 0 else ""
    integer, cents = f"{abs(amount):.2f}".split(".")
    groups = []
    while len(integer) > 3:
        groups.insert(0, integer[-3:])
        integer = integer[:-3]
    groups.insert(0, integer)
    return f"{sign}{'.'.join(groups)},{cents} €"
