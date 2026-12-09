"""Helpers for Glue crawler layout. Live AWS calls are not made from unit tests."""

from __future__ import annotations

from producers.topics import TOPICS
from streaming.paths import crawler_exclusions

CRAWLER_EXCLUDE = crawler_exclusions()


def glue_table_names() -> list[str]:
    return [topic.value for topic in TOPICS]


def crawler_s3_targets(bucket: str, prefix: str = "topics") -> list[str]:
    root = f"s3://{bucket.rstrip('/')}/{prefix.strip('/')}"
    return [f"{root}/{topic.value}/" for topic in TOPICS]


def crawler_notes(*, bucket: str, database: str, role_arn: str) -> str:
    targets = "\n".join(f"  - {path}" for path in crawler_s3_targets(bucket))
    excludes = "\n".join(f"  - {pattern}" for pattern in CRAWLER_EXCLUDE)
    return f"""AWS Glue crawler notes (Smart City lake)

Database: {database}
IAM role: {role_arn}

S3 targets (one folder per Kafka topic, parquet or json):
{targets}

Exclude patterns (Spark streaming internals):
{excludes}

Table grouping: set crawler Table level to 4 so Glue creates one table per
s3://{bucket}/topics/<topic>/<format>/ prefix (vehicle_data, gps_data, ...).

After the first Spark micro-batch lands:
  aws glue start-crawler --name smart-city-topics-crawler

Athena uses the Glue catalog; Redshift Spectrum uses CREATE EXTERNAL SCHEMA
FROM DATA CATALOG DATABASE '{database}' IAM_ROLE '<redshift-role>'.
"""
