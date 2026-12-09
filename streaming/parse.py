"""JSON parse + schema checks used by tests and the Spark job's Python side."""

from __future__ import annotations

import json
from datetime import datetime

from producers.topics import topic_key
from streaming.schemas import NUMERIC_TYPES, SCHEMA_FIELDS, field_names


class SchemaError(ValueError):
    pass


def decode_json(raw: str | bytes) -> dict:
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    payload = json.loads(raw)
    if not isinstance(payload, dict):
        raise SchemaError("payload must be a JSON object")
    return payload


def parse_event(topic: str, raw: str | bytes) -> dict:
    payload = decode_json(raw)
    key = topic_key(topic)
    expected = field_names(key)
    missing = [name for name in expected if name not in payload]
    if missing:
        raise SchemaError(f"{key} missing fields: {missing}")
    extra = [name for name in payload if name not in expected]
    if extra:
        raise SchemaError(f"{key} unexpected fields: {extra}")
    typed: dict = {}
    for name, typ in SCHEMA_FIELDS[key]:
        value = payload[name]
        if value is None:
            typed[name] = None
            continue
        if typ in NUMERIC_TYPES and not isinstance(value, NUMERIC_TYPES[typ]):
            if typ == "double":
                typed[name] = float(value)
            else:
                typed[name] = int(value)
        else:
            typed[name] = value
    return typed


def parse_event_timestamp(payload: dict) -> datetime:
    raw = payload.get("timestamp")
    if not isinstance(raw, str) or not raw:
        raise SchemaError("timestamp is required")
    normalized = raw.replace("Z", "+00:00")
    return datetime.fromisoformat(normalized)
