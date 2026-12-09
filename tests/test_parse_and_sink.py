from __future__ import annotations

import json

import pandas as pd
import pytest

from producers.topics import TopicName
from streaming.local_sink import write_batch
from streaming.parse import SchemaError, parse_event, parse_event_timestamp
from streaming.paths import crawler_exclusions, file_uri, lake_path, s3a_uri, topic_checkpoint
from streaming.schemas import SCHEMA_FIELDS, field_names, spark_packages


def test_fixtures_match_schema(sample_events) -> None:
    for topic in TopicName:
        parsed = parse_event(topic, json.dumps(sample_events[topic.value]))
        assert list(parsed) == list(field_names(topic))


def test_parse_rejects_missing_field(sample_events) -> None:
    payload = dict(sample_events["gps_data"])
    del payload["speed"]
    with pytest.raises(SchemaError, match="missing"):
        parse_event(TopicName.GPS, json.dumps(payload))


def test_parse_rejects_extra_field(sample_events) -> None:
    payload = dict(sample_events["gps_data"])
    payload["noise"] = True
    with pytest.raises(SchemaError, match="unexpected"):
        parse_event(TopicName.GPS, json.dumps(payload))


def test_parse_timestamp() -> None:
    ts = parse_event_timestamp({"timestamp": "2026-12-09T18:00:00Z"})
    assert ts.year == 2026
    assert ts.hour == 18


def test_paths() -> None:
    assert lake_path("s3a://bucket", "vehicle_data") == "s3a://bucket/topics/vehicle_data/parquet"
    assert topic_checkpoint("file:./data/checkpoints", "gps_data") == "file:./data/checkpoints/topics/gps_data"
    assert s3a_uri("lake") == "s3a://lake/topics"
    assert file_uri("C:/tmp/lake").startswith("file://")
    assert "_spark_metadata" in " ".join(crawler_exclusions())


def test_unknown_topic_path() -> None:
    with pytest.raises(ValueError):
        lake_path("s3a://bucket", "not_a_topic")


def test_spark_packages_include_kafka_and_s3() -> None:
    pkgs = spark_packages()
    assert "spark-sql-kafka" in pkgs
    assert "hadoop-aws" in pkgs


def test_every_topic_has_schema() -> None:
    assert set(SCHEMA_FIELDS) == {topic.value for topic in TopicName}


def test_local_parquet_and_json(sample_events, tmp_path) -> None:
    parquet_path = write_batch(
        [sample_events["vehicle_data"]],
        topic=TopicName.VEHICLE,
        lake_root=tmp_path,
        fmt="parquet",
    )
    json_path = write_batch(
        [sample_events["vehicle_data"]],
        topic=TopicName.VEHICLE,
        lake_root=tmp_path,
        fmt="json",
    )
    frame = pd.read_parquet(parquet_path)
    assert frame.iloc[0]["device_id"] == "veh-001"
    lines = json_path.read_text(encoding="utf-8").strip().splitlines()
    assert json.loads(lines[0])["make"] == "Toyota"
