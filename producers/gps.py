"""GPS receiver stream generator."""

from __future__ import annotations

from uuid import uuid4

from producers.journey import GeoPoint, compass_from_bearing, isoformat


def generate_gps(
    *,
    device_id: str,
    point: GeoPoint,
    previous: GeoPoint | None,
    interval_seconds: float,
    timestamp: str | None = None,
    event_id: str | None = None,
    vehicle_type: str = "private",
) -> dict:
    from producers.journey import bearing_degrees, haversine_km, speed_kmh

    prior = previous or point
    bearing = 0.0 if previous is None else bearing_degrees(prior, point)
    distance = 0.0 if previous is None else haversine_km(prior, point)
    speed = 0.0 if previous is None else round(speed_kmh(distance, interval_seconds), 2)
    return {
        "id": event_id or str(uuid4()),
        "device_id": device_id,
        "timestamp": timestamp or isoformat(),
        "speed": speed,
        "direction": compass_from_bearing(bearing),
        "vehicle_type": vehicle_type,
    }
