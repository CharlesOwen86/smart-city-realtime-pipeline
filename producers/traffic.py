"""Traffic camera snapshot generator (URL placeholder, not a binary blob)."""

from __future__ import annotations

from uuid import uuid4

from producers.journey import GeoPoint, isoformat


def camera_id_for(point: GeoPoint) -> str:
    grid_lat = int(point.lat * 100)
    grid_lon = int(point.lon * 100)
    return f"cam-{grid_lat}-{grid_lon}"


def generate_traffic(
    *,
    device_id: str,
    point: GeoPoint,
    bucket: str,
    timestamp: str | None = None,
    event_id: str | None = None,
    camera_id: str | None = None,
) -> dict:
    eid = event_id or str(uuid4())
    cam = camera_id or camera_id_for(point)
    return {
        "id": eid,
        "device_id": device_id,
        "camera_id": cam,
        "location": point.as_location(),
        "timestamp": timestamp or isoformat(),
        "snapshot": f"s3://{bucket}/cameras/{cam}/{eid}.jpg",
    }
