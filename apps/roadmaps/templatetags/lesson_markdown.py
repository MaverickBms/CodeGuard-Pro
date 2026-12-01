"""Safe Markdown presentation for published lesson material."""

import bleach
import markdown
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

_ALLOWED_TAGS = {
    "a", "blockquote", "br", "code", "del", "em", "h1", "h2", "h3",
    "h4", "h5", "h6", "hr", "li", "ol", "p", "pre", "strong",
    "table", "thead", "tbody", "tfoot", "tr", "th", "td", "ul",
}
_ALLOWED_ATTRIBUTES = {
    "a": ["href", "title"],
    "code": ["class"],
    "pre": ["class"],
    "ol": ["start"],
    "th": ["align", "colspan", "rowspan"],
    "td": ["align", "colspan", "rowspan"],
}


@register.filter(name="render_lesson_markdown")
def render_lesson_markdown(value):
    """Render lesson Markdown to a small, sanitized semantic HTML subset.

    Raw HTML is sanitized after Markdown conversion; only safe link protocols
    and presentation attributes required by the supported Markdown extensions
    are retained. Empty values render as an empty string.
    """
    if value is None:
        return ""
    source = str(value).strip()
    if not source:
        return ""

    renderer = markdown.Markdown(
        extensions=["fenced_code", "tables", "sane_lists"],
        output_format="html5",
    )
    rendered = renderer.convert(source)
    sanitized = bleach.clean(
        rendered,
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRIBUTES,
        protocols={"http", "https", "mailto"},
        strip=True,
        strip_comments=True,
    )
    return mark_safe(sanitized)
