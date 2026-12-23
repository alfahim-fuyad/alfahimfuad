"""Template filter that renders the shared dashboard SVG icon set.

Usage in templates:

    {% load db_icons %}
    {{ link.key|icon }}          -> inline <svg> for that key
    {{ 'trash'|icon:"ico-sm" }}  -> with a custom CSS class
"""
from django import template
from django.utils.safestring import mark_safe

from dashboard.icons import svg

register = template.Library()


@register.filter
def icon(name, css_class="ico"):
    """Render a consistent stroke icon for the given key."""
    return mark_safe(svg(name or "dot", css_class or "ico"))
