"""IoT producer entry point. Publishes a London→Birmingham journey onto five Kafka topics."""

from __future__ import annotations

import logging
import time
from datetime import timedelta

from config.settings import load_settings
from producers.bus import EventBus, KafkaBus, MemoryBus
from producers.journey import GeoPoint, interpolate, isoformat, utc_now
from producers.tick import generate_tick
from producers.topics import TOPICS

LOGGER = logging.getLogger("smartcity.producer")


def simulate(
    bus: EventBus,
    *,
    device_id: str,
    start: GeoPoint,
    end: GeoPoint,
    steps: int,
    interval_seconds: float,
    bucket: str,
    sleep: bool = False,
) -> int:
    points = interpolate(start, end, steps)
    origin = utc_now()
    previous: GeoPoint | None = None
    published = 0
    for index, point in enumerate(points):
        timestamp = isoformat(origin + timedelta(seconds=index * interval_seconds))
        events = generate_tick(
            device_id=device_id,
            point=point,
            previous=previous,
            interval_seconds=interval_seconds,
            timestamp=timestamp,
            bucket=bucket,
        )
        for topic, payload in events.items():
            bus.publish(topic, key=device_id, value=payload)
            published += 1
        previous = point
        LOGGER.info("tick %s/%s location=%s", index + 1, steps, point.as_location())
        if sleep and interval_seconds > 0:
            time.sleep(interval_seconds)
    bus.flush()
    return published


def build_bus(kind: str = "kafka") -> EventBus:
    settings = load_settings()
    if kind == "memory":
        return MemoryBus()
    return KafkaBus(settings.kafka_bootstrap, settings.kafka_client_id)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = load_settings()
    LOGGER.info(
        "producing %s ticks to %s topics on %s",
        settings.steps,
        len(TOPICS),
        settings.kafka_bootstrap,
    )
    bus = build_bus("kafka")
    count = simulate(
        bus,
        device_id=settings.device_id,
        start=GeoPoint(settings.start_lat, settings.start_lon),
        end=GeoPoint(settings.end_lat, settings.end_lon),
        steps=settings.steps,
        interval_seconds=settings.interval_seconds,
        bucket=settings.s3_bucket,
        sleep=True,
    )
    LOGGER.info("published %s records", count)


if __name__ == "__main__":
    main()
