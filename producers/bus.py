"""Pluggable event bus. Tests use MemoryBus; live runs use KafkaBus."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Protocol


class EventBus(Protocol):
    def publish(self, topic: str, key: str, value: dict) -> None: ...

    def flush(self) -> None: ...


@dataclass
class MemoryRecord:
    topic: str
    key: str
    value: dict
    payload: bytes


@dataclass
class MemoryBus:
    records: list[MemoryRecord] = field(default_factory=list)

    def publish(self, topic: str, key: str, value: dict) -> None:
        payload = json.dumps(value, separators=(",", ":")).encode("utf-8")
        self.records.append(MemoryRecord(topic=topic, key=key, value=dict(value), payload=payload))

    def flush(self) -> None:
        return None

    def by_topic(self, topic: str) -> list[MemoryRecord]:
        return [row for row in self.records if row.topic == topic]


class KafkaBus:
    """Thin wrapper around confluent-kafka. Imported only when constructed."""

    def __init__(self, bootstrap: str, client_id: str) -> None:
        from confluent_kafka import Producer

        self._producer = Producer(
            {
                "bootstrap.servers": bootstrap,
                "client.id": client_id,
                "acks": "all",
                "retries": 3,
            }
        )

    def publish(self, topic: str, key: str, value: dict) -> None:
        payload = json.dumps(value, separators=(",", ":")).encode("utf-8")
        self._producer.produce(topic=topic, key=key.encode("utf-8"), value=payload)
        self._producer.poll(0)

    def flush(self) -> None:
        self._producer.flush(10)
