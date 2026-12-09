"""One simulation tick: five sensor events sharing device_id and timestamp."""

from __future__ import annotations

from producers.emergency import generate_emergency
from producers.gps import generate_gps
from producers.journey import GeoPoint
from producers.topics import TopicName
from producers.traffic import generate_traffic
from producers.vehicle import generate_vehicle
from producers.weather import generate_weather


def generate_tick(
    *,
    device_id: str,
    point: GeoPoint,
    previous: GeoPoint | None,
    interval_seconds: float,
    timestamp: str,
    bucket: str,
) -> dict[str, dict]:
    return {
        TopicName.VEHICLE: generate_vehicle(
            device_id=device_id,
            point=point,
            previous=previous,
            interval_seconds=interval_seconds,
            timestamp=timestamp,
        ),
        TopicName.GPS: generate_gps(
            device_id=device_id,
            point=point,
            previous=previous,
            interval_seconds=interval_seconds,
            timestamp=timestamp,
        ),
        TopicName.TRAFFIC: generate_traffic(
            device_id=device_id,
            point=point,
            bucket=bucket,
            timestamp=timestamp,
        ),
        TopicName.WEATHER: generate_weather(
            device_id=device_id,
            point=point,
            timestamp=timestamp,
        ),
        TopicName.EMERGENCY: generate_emergency(
            device_id=device_id,
            point=point,
            timestamp=timestamp,
        ),
    }
