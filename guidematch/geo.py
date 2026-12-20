"""Geography, departure schedule, seat availability, and origin matching helpers."""

from __future__ import annotations

import math
import re
from datetime import date, timedelta

from django.templatetags.static import static

SEAT_CAPACITY = 8

ORIGINS: list[dict[str, object]] = [
    {"id": "almaty", "keys": ["алматы", "almaty"]},
    {"id": "astana", "keys": ["астана", "astana", "нур-султан", "нурсултан", "nursultan"]},
    {"id": "aktau", "keys": ["актау", "ақтау", "aktau"]},
    {"id": "shymkent", "keys": ["шымкент", "шимкент", "shymkent"]},
    {"id": "turkestan", "keys": ["туркестан", "туркістан", "түркістан", "turkestan", "turkistan"]},
    {"id": "saty", "keys": ["саты", "saty"]},
    {"id": "katon", "keys": ["катон", "қатон", "katon"]},
    {"id": "medeu", "keys": ["медеу", "medeu"]},
]

_STOP_PHOTO_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"шарын|чарын|charyn"), "tours/charyn.jpg"),
    (re.compile(r"көлсай|кольсай|kolsai"), "tours/kolsai.jpg"),
    (re.compile(r"бозж|бозжыра|bozzhyra"), "tours/bozzhyra.jpg"),
    (re.compile(r"қайынды|каинды|kaindy"), "tours/kaindy.jpg"),
    (re.compile(r"бурабай|burabay"), "tours/burabay.jpg"),
    (re.compile(r"ақсу|аксу|aksu"), "tours/aksu.jpg"),
    (re.compile(r"құм|бархан|dune"), "tours/dune.jpg"),
    (re.compile(r"сауран|sauran|түркістан|туркестан|turkestan"), "tours/yasawi.jpg"),
    (re.compile(r"рахман|rakhman|белух|belukha|берел|berel|жота"), "tours/altai.jpg"),
    (re.compile(r"жайл|zhailau"), "tours/meadow.jpg"),
    (re.compile(r"алматы көл|алматинск|big almaty|үлкен алматы"), "tours/bal.jpg"),
]


def haversine(a: list[float] | tuple[float, float], b: list[float] | tuple[float, float]) -> float:
    """Great-circle distance in kilometers between two [lat, lng] coordinates."""
    r = 6371.0
    d_lat = math.radians(b[0] - a[0])
    d_lng = math.radians(b[1] - a[1])
    lat1 = math.radians(a[0])
    lat2 = math.radians(b[0])
    h = math.sin(d_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(d_lng / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(h)))


def route_km(route: list[list[float]] | list[tuple[float, float]]) -> int:
    """Total rounded length in km along a polyline of [lat, lng] points."""
    km = 0.0
    for idx in range(1, len(route)):
        km += haversine(route[idx - 1], route[idx])
    return round(km)


def upcoming_saturdays(count: int = 6, today: date | None = None) -> list[str]:
    """Return ISO YYYY-MM-DD strings for the next `count` upcoming Saturdays."""
    start = today or date.today()
    # Match JS Date.getDay(): Sunday=0..Saturday=6
    js_day = (start.weekday() + 1) % 7
    add = (6 - js_day + 7) % 7 or 7
    return [(start + timedelta(days=add + i * 7)).isoformat() for i in range(count)]


def seed_taken(tour_id: str, iso_date: str) -> int:
    """Deterministic demo seat occupancy matching the original frontend hash."""
    h = 0
    key = f"{tour_id}:{iso_date}"
    for ch in key:
        h = (h * 33 + ord(ch)) & 0xFFFFFFFF
    return h % 5


def seats_left(tour_id: str, iso_date: str, held_people: int = 0) -> int:
    """Compute remaining available seats for a tour on a specific Saturday."""
    return max(0, SEAT_CAPACITY - seed_taken(tour_id, iso_date) - int(held_people))


def match_origin(raw: str) -> str | None:
    """Resolve user-entered city query to a canonical departure origin id."""
    query = raw.strip().lower().replace("ё", "е")
    if len(query) < 4:
        return None
    for origin in ORIGINS:
        keys = origin["keys"]
        if any(query in key or key in query for key in keys):  # type: ignore[operator]
            return str(origin["id"])
    return None


def stop_photo_url(tour_image: str, index: int, total_stops: int, names_blob: str) -> str | None:
    """Pick a stop popup photo URL based on stop name or final stop fallback."""
    blob = names_blob.lower()
    for pattern, image_path in _STOP_PHOTO_PATTERNS:
        if pattern.search(blob):
            return static(image_path)
    if index == total_stops - 1 and tour_image:
        return static(tour_image)
    return None
