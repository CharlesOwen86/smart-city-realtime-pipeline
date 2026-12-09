"""Spark Structured Streaming job: Kafka JSON → watermark → parquet/json lake.

PySpark is imported only when the job runs. Unit tests cover schemas, paths, and JSON parse.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config.settings import Settings, load_settings  # noqa: E402
from producers.topics import TOPICS, WATERMARK_COLUMN  # noqa: E402
from streaming.paths import lake_path, s3a_uri, topic_checkpoint  # noqa: E402
from streaming.schemas import spark_packages, to_spark_struct  # noqa: E402

LOGGER = logging.getLogger("smartcity.spark")


def configure_s3a(spark, settings: Settings):
    hadoop = spark.sparkContext._jsc.hadoopConfiguration()
    if settings.aws_access_key_id:
        hadoop.set("fs.s3a.access.key", settings.aws_access_key_id)
        hadoop.set("fs.s3a.secret.key", settings.aws_secret_access_key)
    hadoop.set("fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    hadoop.set("fs.s3a.aws.credentials.provider", "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider")
    hadoop.set("fs.s3a.path.style.access", "true")
    if settings.s3_endpoint:
        hadoop.set("fs.s3a.endpoint", settings.s3_endpoint)
        hadoop.set("fs.s3a.connection.ssl.enabled", "false")
        hadoop.set("fs.s3a.change.detection.mode", "none")
    hadoop.set("fs.s3a.endpoint.region", settings.aws_region)
    return spark


def build_spark(settings: Settings):
    from pyspark.sql import SparkSession

    builder = (
        SparkSession.builder.appName("smart-city-realtime")
        .master(settings.spark_master)
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    )
    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return configure_s3a(spark, settings)


def lake_base(settings: Settings) -> str:
    if settings.object_store_configured or settings.uses_minio:
        return s3a_uri(settings.s3_bucket, "topics").rsplit("/", 1)[0]
    return settings.lake_uri.rstrip("/")


def read_kafka_topic(spark, settings: Settings, topic: str):
    from pyspark.sql.functions import col, from_json, to_timestamp

    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", settings.kafka_bootstrap)
        .option("subscribe", topic)
        .option("startingOffsets", "earliest")
        .option("failOnDataLoss", "false")
        .load()
    )
    schema = to_spark_struct(topic)
    parsed = (
        raw.selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), schema).alias("data"))
        .select("data.*")
        .withColumn(WATERMARK_COLUMN, to_timestamp(col(WATERMARK_COLUMN)))
        .withWatermark(WATERMARK_COLUMN, "2 minutes")
    )
    return parsed


def write_topic_stream(frame, settings: Settings, topic: str):
    fmt = settings.output_format
    if fmt not in {"parquet", "json"}:
        raise ValueError(f"unsupported output format {fmt}")
    base = lake_base(settings)
    path = lake_path(base, topic, fmt)
    checkpoint = topic_checkpoint(settings.checkpoint_uri.rstrip("/"), topic)
    LOGGER.info("writing %s to %s (checkpoint %s)", topic, path, checkpoint)
    return (
        frame.writeStream.format(fmt)
        .option("path", path)
        .option("checkpointLocation", checkpoint)
        .outputMode("append")
        .queryName(f"smartcity-{topic}")
        .start()
    )


def start_all_streams(spark, settings: Settings):
    queries = []
    for topic in TOPICS:
        frame = read_kafka_topic(spark, settings, topic)
        queries.append(write_topic_stream(frame, settings, topic))
    return queries


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = load_settings()
    LOGGER.info("spark packages hint: %s", spark_packages())
    spark = build_spark(settings)
    queries = start_all_streams(spark, settings)
    LOGGER.info("started %s streaming queries", len(queries))
    spark.streams.awaitAnyTermination()


if __name__ == "__main__":
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    main()
