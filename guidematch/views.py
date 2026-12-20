"""Views and JSON API endpoints for GuideMatch."""

from __future__ import annotations

import json
import uuid
from datetime import date

from django.db import transaction
from django.db.models import Sum
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_GET, require_POST

from guidematch.context_processors import resolve_lang
from guidematch.geo import match_origin, seats_left, stop_photo_url, upcoming_saturdays
from guidematch.i18n_data import (
    FEE_MAX,
    FEE_MIN,
    SUPPORTED_LANGS,
    format_kzt,
    format_short_day,
    get_dict,
    quote,
    transport_label,
)
from guidematch.models import Booking, Guide, Region, Tour
from guidematch.osrm import trace_tour

TRANSPORTS = ["car", "suv", "bus", "horse", "mixed", "hike"]
DIFFICULTIES = ["easy", "moderate", "hard"]


def _ensure_session_key(request: HttpRequest) -> str:
    if not request.session.session_key:
        request.session.create()
    return str(request.session.session_key)


def _to_map_tour(tour: Tour, lang: str, t: dict[str, str]) -> dict[str, object]:
    stops = list(tour.stops.all())
    nights = sum(1 for stop in stops if stop.is_night)
    return {
        "id": tour.slug,
        "title": tour.title(lang),
        "priceLabel": format_kzt(tour.price_kzt),
        "transport": tour.transport,
        "transportLabel": transport_label(tour.transport, t),
        "position": [tour.lat, tour.lng],
        "route": tour.route_json,
        "days": tour.days,
        "nights": nights,
        "includes": tour.includes(lang)[:4],
        "url": reverse("tour_detail", args=[tour.slug]),
        "stops": [
            {
                "name": stop.name(lang),
                "position": [stop.lat, stop.lng],
                "night": stop.is_night,
                "photo": stop_photo_url(
                    tour.image,
                    idx,
                    len(stops),
                    f"{stop.name_kk} {stop.name_ru} {stop.name_en}",
                ),
            }
            for idx, stop in enumerate(stops)
        ],
    }


def _map_config(
    tours_list: list[Tour],
    lang: str,
    t: dict[str, str],
    *,
    focus_id: str | None = None,
    compact: bool = False,
    show_chips: bool = True,
    transport_filter: str = "all",
    navigate_on_focus: bool = False,
) -> dict[str, object]:
    return {
        "tours": [_to_map_tour(tour, lang, t) for tour in tours_list],
        "focusId": focus_id,
        "compact": compact,
        "showChips": show_chips,
        "transportFilter": transport_filter or "all",
        "navigateOnFocus": navigate_on_focus,
        "exploreUrl": reverse("explore"),
        "traceUrl": reverse("trace_route_api"),
        "labels": {
            "loading": t["mapLoading"],
            "open": t["mapOpen"],
            "km": t["km"],
            "all": t["filtersAll"],
            "night": t["nightLabel"],
            "days": t["daysShort"],
            "nights": t["nightsShort"],
            "includes": t["includesShort"],
            "book": t["bookCta"],
            "transports": {
                "car": t["trCar"],
                "suv": t["trSuv"],
                "bus": t["trBus"],
                "horse": t["trHorse"],
                "mixed": t["trMixed"],
                "hike": t["trHike"],
            },
            "profiles": {
                "car": t["profileCar"],
                "foot": t["profileFoot"],
                "jeep": t["profileJeep"],
                "trail": t["profileTrail"],
                "wait": t["profileWait"],
                "sketch": t["profileSketch"],
            },
        },
    }


@require_GET
def home(request: HttpRequest) -> HttpResponse:
    """Landing page with search, problem overview, Kazakhstan map, featured tours, and calculator."""
    lang = resolve_lang(request)
    t = get_dict(lang)
    regions = list(Region.objects.all())
    guides_count = Guide.objects.count()
    all_tours = list(Tour.objects.select_related("region", "guide").prefetch_related("stops").all())
    featured = [tour for tour in all_tours if tour.is_featured][:3] or all_tours[:3]

    fee_rows = []
    for label, price in [(t["exampleLow"], 25000), (t["exampleHigh"], 80000)]:
        min_fee = round(price * FEE_MIN)
        max_fee = round(price * FEE_MAX)
        fee_rows.append(
            {
                "label": label,
                "price": format_kzt(price),
                "platform": f"{format_kzt(min_fee)} – {format_kzt(max_fee)}",
                "guide": f"{format_kzt(price - max_fee)} – {format_kzt(price - min_fee)}",
            }
        )

    calc_default = quote(45000, 2)
    map_cfg = _map_config(
        all_tours,
        lang,
        t,
        focus_id=None,
        compact=True,
        show_chips=True,
        navigate_on_focus=True,
    )

    return render(
        request,
        "guidematch/home.html",
        {
            "regions": regions,
            "featured_tours": featured,
            "stats": [
                (str(len(all_tours)), t["catalogCount"]),
                (str(guides_count), t["guideCount"]),
                (str(len(regions)), t["regionWord"]),
                ("12%", t["feeLabel"]),
            ],
            "hero_region_name": regions[2].name(lang) if len(regions) > 2 else "",
            "fee_rows": fee_rows,
            "calc_default": calc_default,
            "map_config": map_cfg,
        },
    )


@require_GET
def explore(request: HttpRequest) -> HttpResponse:
    """Interactive catalog and map explorer with multi-facet filtering."""
    lang = resolve_lang(request)
    t = get_dict(lang)

    q = (request.GET.get("q") or "").strip()
    from_val = (request.GET.get("from") or "").strip()
    region_val = (request.GET.get("region") or "all").strip() or "all"
    transport_val = (request.GET.get("transport") or "all").strip() or "all"
    difficulty_val = (request.GET.get("difficulty") or "all").strip() or "all"
    focus_val = (request.GET.get("focus") or "").strip()

    if request.GET.get("src") == "hero" and not from_val and q and match_origin(q):
        from_val = q
        q = ""

    all_tours = list(Tour.objects.select_related("region", "guide").prefetch_related("stops").all())
    regions = list(Region.objects.all())

    filtered: list[Tour] = []
    origin_match = match_origin(from_val) if from_val else None
    q_lower = q.lower()
    from_lower = from_val.lower()

    for tour in all_tours:
        if region_val != "all" and tour.region_id != region_val:
            continue
        if transport_val != "all" and tour.transport != transport_val:
            continue
        if difficulty_val != "all" and tour.difficulty != difficulty_val:
            continue
        if from_val:
            if origin_match:
                if tour.origin_id != origin_match:
                    continue
            elif from_lower not in tour.meeting(lang).lower():
                continue
        if q_lower:
            blob = " ".join(
                [
                    tour.title_kk,
                    tour.title_ru,
                    tour.title_en,
                    tour.summary_kk,
                    tour.summary_ru,
                    tour.summary_en,
                    tour.region.name_kk,
                    tour.region.name_ru,
                    tour.region.name_en,
                    tour.guide.name,
                    tour.guide.village_kk,
                    tour.guide.village_ru,
                    tour.guide.village_en,
                ]
            ).lower()
            if q_lower not in blob:
                continue
        filtered.append(tour)

    focus_id = focus_val if any(tour.slug == focus_val for tour in filtered) else None
    map_cfg = _map_config(
        filtered,
        lang,
        t,
        focus_id=focus_id,
        compact=False,
        show_chips=True,
        transport_filter=transport_val,
        navigate_on_focus=False,
    )

    return render(
        request,
        "guidematch/explore.html",
        {
            "tours": filtered,
            "regions": regions,
            "transports": [(code, transport_label(code, t)) for code in TRANSPORTS],
            "difficulties": [
                (code, t["diffEasy"] if code == "easy" else t["diffHard"] if code == "hard" else t["diffModerate"])
                for code in DIFFICULTIES
            ],
            "search": {
                "q": q,
                "from": from_val,
                "region": region_val,
                "transport": transport_val,
                "difficulty": difficulty_val,
                "focus": focus_id or "",
            },
            "focus_id": focus_id,
            "map_config": map_cfg,
        },
    )


@require_GET
def guides_list(request: HttpRequest) -> HttpResponse:
    """List all local verified guides."""
    guides = list(Guide.objects.select_related("region").prefetch_related("tours").all())
    return render(request, "guidematch/guides.html", {"guides": guides})


@require_GET
def guide_detail(request: HttpRequest, guide_id: str) -> HttpResponse:
    """Detailed guide profile with their route map and tours."""
    lang = resolve_lang(request)
    t = get_dict(lang)
    guide = Guide.objects.select_related("region").filter(slug=guide_id).first()
    if guide is None:
        return render(
            request,
            "guidematch/missing.html",
            {"back_url": reverse("guides_list"), "back_label": t["navGuides"]},
            status=404,
        )

    guide_tours = list(
        Tour.objects.filter(guide=guide).select_related("region", "guide").prefetch_related("stops")
    )
    map_cfg = _map_config(guide_tours, lang, t, compact=True, show_chips=True)
    return render(
        request,
        "guidematch/guide_detail.html",
        {
            "guide": guide,
            "tours": guide_tours,
            "map_config": map_cfg,
        },
    )


def _departures_for_tour(tour: Tour, lang: str) -> list[dict[str, object]]:
    saturdays = upcoming_saturdays(6)
    taken_rows = (
        Booking.objects.filter(tour=tour, departure_date__in=saturdays)
        .values("departure_date")
        .annotate(total=Sum("people"))
    )
    held_by_date = {row["departure_date"].isoformat(): int(row["total"] or 0) for row in taken_rows}
    return [
        {
            "iso": day_str,
            "label": format_short_day(day_str, lang),
            "seats": seats_left(tour.slug, day_str, held_by_date.get(day_str, 0)),
        }
        for day_str in saturdays
    ]


def tour_detail(request: HttpRequest, tour_id: str) -> HttpResponse:
    """Tour details, route timeline, interactive map, and escrow booking panel."""
    lang = resolve_lang(request)
    t = get_dict(lang)
    tour = (
        Tour.objects.select_related("region", "guide")
        .prefetch_related("stops")
        .filter(slug=tour_id)
        .first()
    )
    if tour is None:
        return render(
            request,
            "guidematch/missing.html",
            {"back_url": reverse("explore"), "back_label": t["detailBack"]},
            status=404,
        )

    departures = _departures_for_tour(tour, lang)
    selected_date = request.GET.get("date") or (departures[0]["iso"] if departures else "")
    try:
        selected_people = int(request.GET.get("people") or 2)
    except ValueError:
        selected_people = 2
    selected_people = max(1, min(8, selected_people))

    booking_error: str | None = None
    booked = request.GET.get("booked") == "1"

    if request.method == "POST":
        post_date = (request.POST.get("date") or "").strip()
        try:
            post_people = int(request.POST.get("people") or 2)
        except ValueError:
            post_people = 2
        post_people = max(1, min(8, post_people))
        selected_date = post_date
        selected_people = post_people

        valid_dates = {d["iso"] for d in departures}
        if not post_date or post_date not in valid_dates:
            booking_error = "date"
        else:
            parsed_date = date.fromisoformat(post_date)
            with transaction.atomic():
                held_sum = (
                    Booking.objects.select_for_update()
                    .filter(tour=tour, departure_date=parsed_date)
                    .aggregate(total=Sum("people"))["total"]
                    or 0
                )
                available = seats_left(tour.slug, post_date, int(held_sum))
                if available < post_people:
                    booking_error = "full"
                else:
                    sk = _ensure_session_key(request)
                    numbers = quote(tour.price_kzt, post_people)
                    Booking.objects.create(
                        session_key=sk,
                        tour=tour,
                        departure_date=parsed_date,
                        people=post_people,
                        pay_kzt=numbers["pay"],
                        fee_kzt=numbers["fee"],
                        payout_kzt=numbers["payout"],
                    )
                    url = f"{reverse('tour_detail', args=[tour.slug])}?booked=1&date={post_date}&people={post_people}"
                    return redirect(url)

    stops = list(tour.stops.all())
    numbers = quote(tour.price_kzt, selected_people)
    active_dep = next((d for d in departures if d["iso"] == selected_date), None)
    active_seats = int(active_dep["seats"]) if active_dep else 0
    map_cfg = _map_config([tour], lang, t, focus_id=tour.slug, compact=False, show_chips=False)

    return render(
        request,
        "guidematch/tour_detail.html",
        {
            "tour": tour,
            "stops": stops,
            "road_tour": tour.transport != "hike",
            "departures": departures,
            "selected_date": selected_date,
            "selected_people": selected_people,
            "active_seats": active_seats,
            "people_range": range(1, 9),
            "quote": numbers,
            "booking_error": booking_error,
            "booked": booked,
            "map_config": map_cfg,
        },
    )


@require_GET
def bookings_list(request: HttpRequest) -> HttpResponse:
    """Display active escrow bookings for the current visitor session."""
    sk = request.session.session_key
    items = (
        list(Booking.objects.filter(session_key=sk).select_related("tour").order_by("-created_at"))
        if sk
        else []
    )
    return render(request, "guidematch/bookings.html", {"bookings": items})


@require_POST
def cancel_booking(request: HttpRequest, booking_id: uuid.UUID) -> HttpResponse:
    """Cancel a booking belonging to the current session."""
    sk = request.session.session_key
    if sk:
        booking = get_object_or_404(Booking, id=booking_id, session_key=sk)
        booking.delete()
    return redirect("bookings_list")


def set_language(request: HttpRequest, code: str | None = None) -> HttpResponse:
    """Switch interface language (`kk`, `ru`, `en`) and redirect safely."""
    lang_code = code or request.POST.get("lang") or request.GET.get("lang") or "kk"
    if lang_code not in SUPPORTED_LANGS:
        lang_code = "kk"
    request.session["gm_lang"] = lang_code

    next_url = request.POST.get("next") or request.GET.get("next") or request.META.get("HTTP_REFERER") or "/"
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = "/"

    response = redirect(next_url)
    response.set_cookie("gm_lang", lang_code, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return response


@require_POST
def trace_route_api(request: HttpRequest) -> JsonResponse:
    """JSON endpoint tracing OSRM/Valhalla road geometry for map polylines."""
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    mode = payload.get("mode")
    points = payload.get("points")
    trail = payload.get("trail")

    if mode not in {"car", "foot", "jeep", "trail", "mixed"}:
        return JsonResponse({"error": "Invalid mode"}, status=400)
    if not isinstance(points, list) or not (2 <= len(points) <= 16):
        return JsonResponse({"error": "Invalid points"}, status=400)

    clean_points: list[list[float]] = []
    for pt in points:
        if not isinstance(pt, (list, tuple)) or len(pt) != 2:
            return JsonResponse({"error": "Invalid coordinate"}, status=400)
        try:
            clean_points.append([float(pt[0]), float(pt[1])])
        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid coordinate"}, status=400)

    clean_trail: list[list[float]] | None = None
    if isinstance(trail, list) and len(trail) <= 40:
        try:
            clean_trail = [[float(pt[0]), float(pt[1])] for pt in trail if isinstance(pt, (list, tuple)) and len(pt) == 2]
        except (TypeError, ValueError):
            clean_trail = None

    result = trace_tour(mode, clean_points, clean_trail)
    return JsonResponse(result)
