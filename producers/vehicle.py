"""Vehicle telemetry generator."""

from __future__ import annotations

from uuid import uuid4

from producers.journey import (
    GeoPoint,
    bearing_degrees,
    compass_from_bearing,
    haversine_km,
    isoformat,
    speed_kmh,
)


def generate_vehicle(
    *,
    device_id: str,
    point: GeoPoint,
    previous: GeoPoint | None,
    interval_seconds: float,
    timestamp: str | None = None,
    event_id: str | None = None,
    make: str = "Toyota",
    model: str = "Prius",
    year: int = 2021,
    fuel_type: str = "hybrid",
) -> dict:
    prior = previous or point
    if previous is None:
        bearing = 0.0
        speed = 0.0
    else:
        bearing = bearing_degrees(prior, point)
        distance = haversine_km(prior, point)
        speed = round(speed_kmh(distance, interval_seconds), 2)
    return {
        "id": event_id or str(uuid4()),
        "device_id": device_id,
        "timestamp": timestamp or isoformat(),
        "location": point.as_location(),
        "speed": speed,
        "direction": compass_from_bearing(bearing),
        "make": make,
        "model": model,
        "year": year,
        "fuel_type": fuel_type,
    }
