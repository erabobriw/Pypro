"""Template context processor providing active language, dictionary, and booking count."""

from __future__ import annotations

from django.http import HttpRequest

from guidematch.i18n_data import SUPPORTED_LANGS, get_dict
from guidematch.models import Booking


def resolve_lang(request: HttpRequest) -> str:
    """Resolve active UI language (`kk`, `ru`, or `en`) from session or cookie."""
    lang = request.session.get("gm_lang") or request.COOKIES.get("gm_lang") or "kk"
    return lang if lang in SUPPORTED_LANGS else "kk"


def i18n_context(request: HttpRequest) -> dict[str, object]:
    """Inject translation strings, language code, active nav state, and booking count."""
    lang = resolve_lang(request)
    t = get_dict(lang)
    path = request.path or "/"
    sk = request.session.session_key
    bookings_count = Booking.objects.filter(session_key=sk).count() if sk else 0
    return {
        "lang": lang,
        "t": t,
        "bookings_count": bookings_count,
        "lang_options": [
            {"code": "kk", "label": t["langNameKk"]},
            {"code": "ru", "label": t["langNameRu"]},
            {"code": "en", "label": t["langNameEn"]},
        ],
        "nav_active": {
            "tours": path.startswith("/explore") or path.startswith("/tours"),
            "guides": path.startswith("/guides"),
            "bookings": path.startswith("/bookings"),
        },
    }
