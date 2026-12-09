"""Environment-driven settings. No secrets are stored in this module."""

from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional at runtime
    load_dotenv = None

_DOTENV_LOADED = False


def _env(name: str, default: str = "") -> str:
    value = os.environ.get(name)
    return default if value is None or value == "" else value


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    return default if raw is None or raw == "" else float(raw)


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    return default if raw is None or raw == "" else int(raw)


@dataclass(frozen=True)
class Settings:
    kafka_bootstrap: str
    kafka_client_id: str
    device_id: str
    steps: int
    interval_seconds: float
    start_lat: float
    start_lon: float
    end_lat: float
    end_lon: float
    lake_uri: str
    checkpoint_uri: str
    s3_bucket: str
    s3_endpoint: str
    aws_region: str
    aws_access_key_id: str
    aws_secret_access_key: str
    glue_database: str
    output_format: str
    spark_master: str

    @property
    def uses_minio(self) -> bool:
        return bool(self.s3_endpoint)

    @property
    def object_store_configured(self) -> bool:
        return bool(self.aws_access_key_id and self.aws_secret_access_key)


def load_settings() -> Settings:
    """Read process environment. Empty AWS keys are valid for the local file/MinIO demo."""
    global _DOTENV_LOADED
    if load_dotenv is not None and not _DOTENV_LOADED:
        load_dotenv()
        _DOTENV_LOADED = True
    return Settings(
        kafka_bootstrap=_env("KAFKA_BOOTSTRAP", "localhost:9092"),
        kafka_client_id=_env("KAFKA_CLIENT_ID", "smart-city-producer"),
        device_id=_env("DEVICE_ID", "veh-001"),
        steps=_env_int("JOURNEY_STEPS", 80),
        interval_seconds=_env_float("PRODUCE_INTERVAL_SECONDS", 1.0),
        start_lat=_env_float("START_LAT", 51.5074),
        start_lon=_env_float("START_LON", -0.1278),
        end_lat=_env_float("END_LAT", 52.4862),
        end_lon=_env_float("END_LON", -1.8904),
        lake_uri=_env("LAKE_URI", "file:./data/lake"),
        checkpoint_uri=_env("CHECKPOINT_URI", "file:./data/checkpoints"),
        s3_bucket=_env("S3_BUCKET", "smart-city-lake"),
        s3_endpoint=_env("S3_ENDPOINT", ""),
        aws_region=_env("AWS_REGION", "us-east-1"),
        aws_access_key_id=_env("AWS_ACCESS_KEY_ID", ""),
        aws_secret_access_key=_env("AWS_SECRET_ACCESS_KEY", ""),
        glue_database=_env("GLUE_DATABASE", "smart_city_catalog"),
        output_format=_env("OUTPUT_FORMAT", "parquet"),
        spark_master=_env("SPARK_MASTER", "local[*]"),
    )
