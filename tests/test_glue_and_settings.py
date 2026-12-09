from __future__ import annotations

from config.settings import load_settings
from glue.crawler import CRAWLER_EXCLUDE, crawler_notes, crawler_s3_targets, glue_table_names
from producers.topics import TOPICS
from streaming.spark_job import lake_base


def test_crawler_targets_cover_all_topics() -> None:
    targets = crawler_s3_targets("demo-bucket")
    assert len(targets) == len(TOPICS)
    assert targets[0].startswith("s3://demo-bucket/topics/")
    assert glue_table_names() == [topic.value for topic in TOPICS]
    assert any("_spark_metadata" in item for item in CRAWLER_EXCLUDE)


def test_crawler_notes_mention_athena_and_spectrum() -> None:
    notes = crawler_notes(bucket="demo-bucket", database="smart_city_catalog", role_arn="arn:aws:iam::1:role/glue")
    assert "smart_city_catalog" in notes
    assert "CREATE EXTERNAL SCHEMA" in notes
    assert "aws glue start-crawler" in notes


def test_load_settings_defaults(monkeypatch) -> None:
    monkeypatch.delenv("KAFKA_BOOTSTRAP", raising=False)
    monkeypatch.delenv("AWS_ACCESS_KEY_ID", raising=False)
    monkeypatch.delenv("AWS_SECRET_ACCESS_KEY", raising=False)
    monkeypatch.delenv("S3_ENDPOINT", raising=False)
    settings = load_settings()
    assert settings.kafka_bootstrap == "localhost:9092"
    assert settings.object_store_configured is False
    assert settings.output_format == "parquet"


def test_load_settings_minio(monkeypatch) -> None:
    monkeypatch.setenv("S3_ENDPOINT", "http://localhost:9000")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "minio")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "minio123")
    monkeypatch.setenv("S3_BUCKET", "smart-city-lake")
    settings = load_settings()
    assert settings.uses_minio is True
    assert lake_base(settings).startswith("s3a://smart-city-lake")


def test_lake_base_local_file(monkeypatch) -> None:
    monkeypatch.setenv("LAKE_URI", "file:./data/lake")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "")
    monkeypatch.setenv("S3_ENDPOINT", "")
    settings = load_settings()
    assert lake_base(settings) == "file:./data/lake"


def test_spark_job_imports_without_pyspark() -> None:
    from streaming import spark_job

    assert "spark-sql-kafka" in spark_job.spark_packages()
