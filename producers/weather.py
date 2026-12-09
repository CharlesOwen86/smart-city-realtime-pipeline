"""Deterministic weather sensor generator (seeded from device + timestamp)."""

from __future__ import annotations

import hashlib
import random
from uuid import uuid4

from producers.journey import GeoPoint, isoformat

CONDITIONS = ("sunny", "cloudy", "rain", "fog", "wind")


def _rng(device_id: str, timestamp: str) -> random.Random:
    digest = hashlib.sha256(f"{device_id}:{timestamp}".encode()).hexdigest()
    return random.Random(int(digest[:16], 16))


def generate_weather(
    *,
    device_id: str,
    point: GeoPoint,
    timestamp: str | None = None,
    event_id: str | None = None,
) -> dict:
    ts = timestamp or isoformat()
    rng = _rng(device_id, ts)
    return {
        "id": event_id or str(uuid4()),
        "device_id": device_id,
        "location": point.as_location(),
        "timestamp": ts,
        "temperature": round(rng.uniform(4.0, 28.0), 1),
        "weather_condition": rng.choice(CONDITIONS),
        "humidity": round(rng.uniform(35.0, 95.0), 1),
        "wind_speed": round(rng.uniform(0.0, 18.0), 1),
        "precipitation": round(rng.uniform(0.0, 8.0), 2),
        "air_quality_index": rng.randint(15, 160),
    }
