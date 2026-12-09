"""Kafka topic names shared by producers, Spark, Glue, and SQL."""

from __future__ import annotations

from enum import Enum


class TopicName(str, Enum):
    VEHICLE = "vehicle_data"
    GPS = "gps_data"
    TRAFFIC = "traffic_data"
    WEATHER = "weather_data"
    EMERGENCY = "emergency_data"

    def __str__(self) -> str:
        return str(self.value)


TOPICS: tuple[TopicName, ...] = tuple(TopicName)

WATERMARK_COLUMN = "timestamp"
JOIN_KEYS: tuple[str, ...] = ("device_id", "timestamp")


def topic_key(topic: str) -> str:
    if isinstance(topic, TopicName):
        return topic.value
    return TopicName(topic).value
