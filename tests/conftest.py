from __future__ import annotations

import json
from pathlib import Path

import pytest

from producers.bus import MemoryBus
from producers.journey import GeoPoint

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture
def project_root() -> Path:
    return ROOT


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES


@pytest.fixture
def london() -> GeoPoint:
    return GeoPoint(51.5074, -0.1278)


@pytest.fixture
def birmingham() -> GeoPoint:
    return GeoPoint(52.4862, -1.8904)


@pytest.fixture
def memory_bus() -> MemoryBus:
    return MemoryBus()


@pytest.fixture
def sample_events() -> dict[str, dict]:
    payload = {}
    for path in FIXTURES.glob("*.json"):
        payload[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    return payload
