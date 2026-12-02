"""Template helpers for the Prospect design (issue #70). Use with {% load prospect %}."""

from django import template
from django.utils.html import format_html

register = template.Library()

# Simple 24x24 line icons, from the design handoff (design/design_handoff_prospect_redesign, `ic` and `navDef`).
ICONS = {
    "home": "M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
    "jobs": "M3 7h18v13H3zM8 7V4h8v3",
    "companies": "M4 21V3h11v18M15 9h5v12M8 7h3M8 11h3M8 15h3M2 21h20",
    "for_you": "M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z",
    "tracker": "M3 4h5v16H3zM10 4h5v10h-5zM17 4h4v7h-4z",
    "search": "M11 4a7 7 0 1 0 0 14a7 7 0 1 0 0-14zM16.5 16.5L21 21",
    "save": "M6 3h12v18l-6-4-6 4z",
    "out": "M7 17L17 7M8 7h9v9",
    "profile": "M12 12a4 4 0 1 0 0-8a4 4 0 0 0 0 8zM4 21a8 8 0 0 1 16 0",
    "logout": "M15 4h4v16h-4M10 8l-4 4 4 4M6 12h10",
}


@register.simple_tag
def icon(name, size=20):
    """An inline SVG icon that takes the colour of the text around it. Decorative: screen readers skip it."""
    return format_html(
        '<svg class="icon" width="{0}" height="{0}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        '<path d="{1}"></path></svg>',
        size,
        ICONS[name],
    )
