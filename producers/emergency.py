"""Emergency incident generator. Most ticks emit an idle/clear record."""

from __future__ import annotations

import hashlib
import random
from uuid import uuid4

from producers.journey import GeoPoint, isoformat

INCIDENT_TYPES = ("accident", "fire", "medical", "breakdown", "hazard")
STATUSES = ("reported", "dispatched", "on_scene", "cleared")


def _rng(device_id: str, timestamp: str) -> random.Random:
    digest = hashlib.sha256(f"emergency:{device_id}:{timestamp}".encode()).hexdigest()
    return random.Random(int(digest[:16], 16))


def generate_emergency(
    *,
    device_id: str,
    point: GeoPoint,
    timestamp: str | None = None,
    event_id: str | None = None,
    active_probability: float = 0.12,
) -> dict:
    ts = timestamp or isoformat()
    rng = _rng(device_id, ts)
    active = rng.random() < active_probability
    incident_type = rng.choice(INCIDENT_TYPES) if active else "none"
    status = rng.choice(STATUSES) if active else "cleared"
    description = (
        f"{incident_type} reported near {point.as_location()}" if active else "no active incident"
    )
    return {
        "id": event_id or str(uuid4()),
        "device_id": device_id,
        "incident_id": str(uuid4()) if active else "",
        "type": incident_type,
        "timestamp": ts,
        "location": point.as_location(),
        "status": status,
        "description": description,
    }
