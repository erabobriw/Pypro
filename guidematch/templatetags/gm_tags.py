"""Custom Django template filters and tags for GuideMatch."""

from __future__ import annotations

from datetime import date

from django import template

from guidematch.geo import route_km
from guidematch.i18n_data import (
    day_label,
    difficulty_label,
    format_kzt,
    format_short_day,
    lang_list,
    transport_label,
)

register = template.Library()


@register.filter
def tx(obj: object, lang: str) -> str:
    """Call localized attribute/method on a model instance or dict."""
    if isinstance(obj, dict):
        return str(obj.get(lang) or obj.get("kk") or "")
    return str(obj)


@register.simple_tag
def model_tx(obj: object, field: str, lang: str) -> str:
    """Invoke a model localization method such as `tour.title(lang)`."""
    fn = getattr(obj, field, None)
    if callable(fn):
        return str(fn(lang))
    return ""


@register.filter
def kzt(value: int | float) -> str:
    """Format an integer amount in Kazakhstani tenge."""
    return format_kzt(value or 0)


@register.simple_tag
def days_text(days: int, lang: str) -> str:
    return day_label(days, lang)


@register.simple_tag
def transport_text(transport: str, t: dict[str, str]) -> str:
    return transport_label(transport, t)


@register.simple_tag
def difficulty_text(difficulty: str, t: dict[str, str]) -> str:
    return difficulty_label(difficulty, t)


@register.filter
def langs_text(codes: list[str]) -> str:
    return lang_list(codes or [])


@register.filter
def tour_km(tour: object) -> int:
    route = getattr(tour, "route_json", None) or []
    return route_km(route) if len(route) > 1 else 0


@register.filter
def pad2(value: int) -> str:
    return f"{int(value):02d}"


@register.simple_tag
def short_day(iso_day: str | date, lang: str) -> str:
    return format_short_day(iso_day, lang)


@register.simple_tag
def split_guide_pct(pay: int, fee: int) -> float:
    if pay <= 0:
        return 88.0
    return round(max(pay - fee, 0) / pay * 100.0, 2)


@register.simple_tag
def split_fee_pct(pay: int, fee: int) -> float:
    if pay <= 0:
        return 12.0
    return round(fee / pay * 100.0, 2)
