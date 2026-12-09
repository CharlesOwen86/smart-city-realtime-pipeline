"""Offline demo: generate a short journey and write parquet/json under data/lake. No Kafka, Spark, or AWS."""

from __future__ import annotations

import logging
from collections import defaultdict
from pathlib import Path

from config.settings import load_settings
from producers.bus import MemoryBus
from producers.journey import GeoPoint
from producers.runner import simulate
from streaming.local_sink import write_batch
from streaming.parse import parse_event

LOGGER = logging.getLogger("smartcity.local_demo")


def run(lake_root: Path | None = None, steps: int = 8) -> dict[str, Path]:
    settings = load_settings()
    bus = MemoryBus()
    simulate(
        bus,
        device_id=settings.device_id,
        start=GeoPoint(settings.start_lat, settings.start_lon),
        end=GeoPoint(settings.end_lat, settings.end_lon),
        steps=steps,
        interval_seconds=settings.interval_seconds,
        bucket=settings.s3_bucket,
        sleep=False,
    )
    grouped: dict[str, list[dict]] = defaultdict(list)
    for record in bus.records:
        grouped[record.topic].append(parse_event(record.topic, record.payload))
    root = lake_root or Path("data/lake")
    written: dict[str, Path] = {}
    for topic, rows in grouped.items():
        written[f"{topic}.parquet"] = write_batch(rows, topic=topic, lake_root=root, fmt="parquet")
        written[f"{topic}.json"] = write_batch(rows, topic=topic, lake_root=root, fmt="json")
    return written


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    paths = run()
    for label, path in sorted(paths.items()):
        LOGGER.info("%s -> %s", label, path)


if __name__ == "__main__":
    main()
