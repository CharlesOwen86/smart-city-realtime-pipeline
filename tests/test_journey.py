from __future__ import annotations

import pytest

from producers.journey import (
    BIRMINGHAM,
    LONDON,
    bearing_degrees,
    compass_from_bearing,
    haversine_km,
    interpolate,
    lerp,
    speed_kmh,
)


def test_lerp_midpoint() -> None:
    assert lerp(0.0, 10.0, 0.5) == 5.0


def test_interpolate_endpoints(london, birmingham) -> None:
    points = interpolate(london, birmingham, 5)
    assert len(points) == 5
    assert points[0] == london
    assert points[-1] == birmingham


def test_interpolate_rejects_tiny_steps() -> None:
    with pytest.raises(ValueError):
        interpolate(LONDON, BIRMINGHAM, 1)


def test_haversine_london_birmingham() -> None:
    km = haversine_km(LONDON, BIRMINGHAM)
    assert 150 < km < 180


def test_bearing_is_northwestish() -> None:
    bearing = bearing_degrees(LONDON, BIRMINGHAM)
    assert 270 < bearing < 360
    assert compass_from_bearing(bearing) in {"NW", "W", "N"}


def test_speed_capped_at_45() -> None:
    assert speed_kmh(100.0, 1.0) == 45.0
    assert speed_kmh(0.01, 1.0) == pytest.approx(36.0)
