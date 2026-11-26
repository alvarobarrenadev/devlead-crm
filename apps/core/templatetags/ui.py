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
