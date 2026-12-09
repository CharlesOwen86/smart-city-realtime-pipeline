"""Lake and checkpoint URI helpers for local files, MinIO, or Amazon S3."""

from __future__ import annotations

from pathlib import Path

from producers.topics import topic_key


def _join(base: str, *parts: str) -> str:
    trimmed = base.rstrip("/")
    return "/".join((trimmed, *parts))


def lake_path(base: str, topic: str, fmt: str = "parquet") -> str:
    try:
        name = topic_key(topic)
    except ValueError as exc:
        raise ValueError(f"unknown topic {topic}") from exc
    return _join(base, "topics", name, fmt)


def topic_checkpoint(base: str, topic: str) -> str:
    return _join(base, "topics", topic_key(topic))


def s3a_uri(bucket: str, prefix: str = "topics") -> str:
    return f"s3a://{bucket.rstrip('/')}/{prefix.strip('/')}"


def file_uri(path: str | Path) -> str:
    resolved = Path(path).resolve().as_posix()
    if resolved.startswith("/"):
        return f"file://{resolved}"
    return f"file:///{resolved}"


def crawler_exclusions() -> list[str]:
    return [
        "**/_spark_metadata/**",
        "**/checkpoints/**",
        "**/*_SUCCESS",
        "**/tmp/**",
    ]
