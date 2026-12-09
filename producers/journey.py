"""Interpolate a vehicle route (default London → Birmingham) as lat/lon steps."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import atan2, cos, degrees, radians, sin, sqrt


@dataclass(frozen=True)
class GeoPoint:
    lat: float
    lon: float

    def as_location(self) -> str:
        return f"{self.lat:.6f},{self.lon:.6f}"


LONDON = GeoPoint(51.5074, -0.1278)
BIRMINGHAM = GeoPoint(52.4862, -1.8904)

COMPASS = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")


def lerp(start: float, end: float, t: float) -> float:
    return start + (end - start) * t


def interpolate(start: GeoPoint, end: GeoPoint, steps: int) -> list[GeoPoint]:
    if steps < 2:
        raise ValueError("steps must be at least 2")
    points: list[GeoPoint] = []
    for i in range(steps):
        t = i / (steps - 1)
        points.append(GeoPoint(lat=lerp(start.lat, end.lat, t), lon=lerp(start.lon, end.lon, t)))
    return points


def haversine_km(a: GeoPoint, b: GeoPoint) -> float:
    radius = 6371.0
    dlat = radians(b.lat - a.lat)
    dlon = radians(b.lon - a.lon)
    x = sin(dlat / 2) ** 2 + cos(radians(a.lat)) * cos(radians(b.lat)) * sin(dlon / 2) ** 2
    return 2 * radius * atan2(sqrt(x), sqrt(1 - x))


def bearing_degrees(a: GeoPoint, b: GeoPoint) -> float:
    lat1, lat2 = radians(a.lat), radians(b.lat)
    dlon = radians(b.lon - a.lon)
    x = sin(dlon) * cos(lat2)
    y = cos(lat1) * sin(lat2) - sin(lat1) * cos(lat2) * cos(dlon)
    return (degrees(atan2(x, y)) + 360.0) % 360.0


def compass_from_bearing(bearing: float) -> str:
    idx = int((bearing + 22.5) // 45) % 8
    return COMPASS[idx]


def speed_kmh(distance_km: float, interval_seconds: float) -> float:
    if interval_seconds <= 0:
        raise ValueError("interval_seconds must be positive")
    return max(0.0, min(45.0, distance_km / (interval_seconds / 3600.0)))


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)  # noqa: UP017


def isoformat(ts: datetime | None = None) -> str:
    stamp = ts or utc_now()
    return stamp.replace(microsecond=0).isoformat().replace("+00:00", "Z")
