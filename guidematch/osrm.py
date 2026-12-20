"""Server-side route tracing via OSRM and Valhalla with trail/straight fallback."""

from __future__ import annotations

import threading
from typing import Any

import requests

from guidematch.geo import haversine, route_km

_CACHE: dict[str, dict[str, Any]] = {}
_CACHE_LOCK = threading.Lock()


def decimate(points: list[list[float]], max_points: int) -> list[list[float]]:
    """Downsample a polyline to at most `max_points` vertices preserving endpoints."""
    if len(points) <= max_points:
        return points
    step = (len(points) - 1) / (max_points - 1)
    return [points[round(i * step)] for i in range(max_points)]


def hugs_line(sample: list[list[float]], line: list[list[float]], km: float = 0.55) -> bool:
    """Return True if >70% of sampled points stay within `km` of `line`."""
    if len(line) < 2 or len(sample) < 2:
        return False
    step = max(1, (len(line) + 89) // 90)
    hits = 0
    for pt in sample:
        if any(haversine(pt, line[i]) < km for i in range(0, len(line), step)):
            hits += 1
    return (hits / len(sample)) > 0.7


def as_trail(points: list[list[float]]) -> dict[str, Any]:
    """Build a trail fallback result."""
    positions = decimate(points, 220)
    return {
        "ok": len(positions) > 1,
        "positions": positions,
        "km": route_km(positions),
        "profile": "trail",
    }


def straight(points: list[list[float]], profile: str) -> dict[str, Any]:
    """Build a straight-line schematic fallback result."""
    return {
        "ok": False,
        "positions": points,
        "km": route_km(points),
        "profile": profile,
    }


def decode6(encoded: str) -> list[list[float]]:
    """Decode Valhalla precision-6 polyline string into [[lat, lng], ...]."""
    index = 0
    lat = 0
    lng = 0
    out: list[list[float]] = []
    factor = 1e6
    length = len(encoded)
    while index < length:
        for coord_index in range(2):
            result = 0
            shift = 0
            while index < length:
                b = ord(encoded[index]) - 63
                index += 1
                result |= (b & 0x1F) << shift
                shift += 5
                if b < 0x20:
                    break
            delta = ~(result >> 1) if (result & 1) else (result >> 1)
            if coord_index == 0:
                lat += delta
            else:
                lng += delta
        out.append([lat / factor, lng / factor])
    return out


def osrm_leg(profile: str, points: list[list[float]]) -> dict[str, Any] | None:
    """Query public OSRM API for driving or foot routing."""
    coords = ";".join(f"{lng:.5f},{lat:.5f}" for lat, lng in points)
    url = f"https://router.project-osrm.org/route/v1/{profile}/{coords}?overview=full&geometries=geojson&steps=false"
    res = requests.get(url, timeout=12, headers={"Accept": "application/json"})
    if not res.ok:
        return None
    data = res.json()
    routes = data.get("routes") or []
    if data.get("code") != "Ok" or not routes:
        return None
    route = routes[0]
    geom = (route.get("geometry") or {}).get("coordinates") or []
    if len(geom) < 2:
        return None
    positions = decimate([[lat, lng] for lng, lat in geom], 220)
    return {
        "ok": True,
        "positions": positions,
        "km": round((route.get("distance") or 0) / 1000),
        "profile": "foot" if profile == "foot" else "car",
    }


def jeep_leg(points: list[list[float]]) -> dict[str, Any] | None:
    """Query Valhalla API preferring unpaved tracks for 4x4 tours."""
    res = requests.post(
        "https://valhalla1.openstreetmap.de/route",
        timeout=12,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        json={
            "locations": [{"lat": lat, "lon": lon} for lat, lon in points],
            "costing": "auto",
            "costing_options": {
                "auto": {"use_highways": 0.05, "use_tolls": 0, "use_tracks": 1, "exclude_unpaved": False}
            },
            "directions_options": {"units": "kilometers"},
        },
    )
    if not res.ok:
        return None
    data = res.json()
    trip = data.get("trip") or {}
    legs = trip.get("legs") or []
    positions: list[list[float]] = []
    for leg in legs:
        shape = leg.get("shape")
        if shape:
            positions.extend(decode6(shape))
    positions = decimate(positions, 220)
    if len(positions) < 2:
        return None
    summary_length = (trip.get("summary") or {}).get("length")
    km = round(summary_length) if summary_length is not None else route_km(positions)
    return {"ok": True, "positions": positions, "km": km, "profile": "jeep"}


def _cache_key(mode: str, points: list[list[float]]) -> str:
    pts = ";".join(f"{lat:.3f},{lng:.3f}" for lat, lng in points)
    return f"{mode}:{pts}"


def trace_tour(mode: str, points: list[list[float]], trail: list[list[float]] | None = None) -> dict[str, Any]:
    """Resolve route polyline for a tour according to transport mode with caching and fallback."""
    trail_pts = trail if (trail and len(trail) >= 2) else points
    key = _cache_key(mode, points)
    with _CACHE_LOCK:
        cached = _CACHE.get(key)
    if cached is not None:
        return cached

    try:
        if mode == "trail":
            result = as_trail(trail_pts)
        elif mode == "jeep":
            track = jeep_leg(points)
            drive = osrm_leg("driving", points)
            if track and (not drive or not hugs_line(decimate(track["positions"], 20), drive["positions"])):
                result = track
            else:
                result = as_trail(trail_pts)
        elif mode == "foot":
            walked = osrm_leg("foot", points)
            drive = osrm_leg("driving", points)
            if walked and (not drive or not hugs_line(decimate(walked["positions"], 20), drive["positions"])):
                result = walked
            else:
                result = as_trail(trail_pts)
        elif mode == "mixed" and len(points) >= 3:
            road = osrm_leg("driving", points[:-1])
            last = as_trail(trail_pts[-2:])
            if road and len(last["positions"]) >= 2:
                result = {
                    "ok": True,
                    "positions": [*road["positions"], *last["positions"][1:]],
                    "km": road["km"] + last["km"],
                    "profile": "car",
                }
            elif road:
                result = road
            else:
                result = as_trail(trail_pts)
        else:
            traced = osrm_leg("driving", points)
            result = traced if traced else straight(trail_pts, "car")
    except Exception:
        result = straight(trail_pts, "car") if mode == "car" else as_trail(trail_pts)

    with _CACHE_LOCK:
        _CACHE[key] = result
    return result
