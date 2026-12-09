from __future__ import annotations

from producers.emergency import generate_emergency
from producers.gps import generate_gps
from producers.journey import GeoPoint
from producers.runner import simulate
from producers.tick import generate_tick
from producers.topics import TOPICS, TopicName
from producers.traffic import generate_traffic
from producers.vehicle import generate_vehicle
from producers.weather import generate_weather
from streaming.parse import parse_event


def test_tick_has_five_topics(london) -> None:
    events = generate_tick(
        device_id="veh-001",
        point=london,
        previous=None,
        interval_seconds=1.0,
        timestamp="2026-12-09T18:00:00Z",
        bucket="smart-city-lake",
    )
    assert set(events) == set(TOPICS)
    for topic, payload in events.items():
        parsed = parse_event(topic, __import__("json").dumps(payload))
        assert parsed["device_id"] == "veh-001"
        assert parsed["timestamp"] == "2026-12-09T18:00:00Z"


def test_weather_is_deterministic(london) -> None:
    kwargs = {
        "device_id": "veh-001",
        "point": london,
        "timestamp": "2026-12-09T18:00:00Z",
        "event_id": "w1",
    }
    assert generate_weather(**kwargs) == generate_weather(**kwargs)


def test_vehicle_and_gps_speed(london) -> None:
    nxt = GeoPoint(london.lat + 0.01, london.lon)
    vehicle = generate_vehicle(
        device_id="veh-001",
        point=nxt,
        previous=london,
        interval_seconds=60.0,
        timestamp="2026-12-09T18:01:00Z",
        event_id="v1",
    )
    gps = generate_gps(
        device_id="veh-001",
        point=nxt,
        previous=london,
        interval_seconds=60.0,
        timestamp="2026-12-09T18:01:00Z",
        event_id="g1",
    )
    assert 0 < vehicle["speed"] <= 45
    assert vehicle["speed"] == gps["speed"]
    assert vehicle["direction"] == gps["direction"]


def test_traffic_snapshot_uses_bucket(london) -> None:
    row = generate_traffic(
        device_id="veh-001",
        point=london,
        bucket="demo-bucket",
        timestamp="2026-12-09T18:00:00Z",
        event_id="t1",
        camera_id="cam-1",
    )
    assert row["snapshot"].startswith("s3://demo-bucket/cameras/cam-1/")


def test_emergency_schema(london) -> None:
    row = generate_emergency(
        device_id="veh-001",
        point=london,
        timestamp="2026-12-09T18:00:00Z",
        event_id="e1",
    )
    parse_event(TopicName.EMERGENCY, __import__("json").dumps(row))


def test_simulate_memory_bus(memory_bus, london, birmingham) -> None:
    published = simulate(
        memory_bus,
        device_id="veh-001",
        start=london,
        end=birmingham,
        steps=4,
        interval_seconds=1.0,
        bucket="smart-city-lake",
        sleep=False,
    )
    assert published == 4 * len(TOPICS)
    assert {row.topic for row in memory_bus.records} == set(TOPICS)
    assert memory_bus.records[0].key == "veh-001"
    assert memory_bus.records[0].payload.startswith(b"{")
