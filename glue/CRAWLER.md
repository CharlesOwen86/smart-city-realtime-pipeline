# Glue crawler notes

Spark Structured Streaming writes one folder per Kafka topic:

```
s3://<bucket>/topics/vehicle_data/parquet/
s3://<bucket>/topics/gps_data/parquet/
s3://<bucket>/topics/traffic_data/parquet/
s3://<bucket>/topics/weather_data/parquet/
s3://<bucket>/topics/emergency_data/parquet/
```

Checkpoints stay under `s3://<bucket>/checkpoints/` (or a local `file:` URI). Do not crawl checkpoints.

## Console steps (matches the video)

1. Glue → Data catalog → Databases → create `smart_city_catalog` (Terraform does this).
2. Crawlers → Add crawler → S3 data source `s3://<bucket>/topics/`.
3. **Exclude patterns:** `_spark_metadata/**`, `checkpoints/**`, `*_SUCCESS`.
4. IAM role: the Glue role Terraform creates (`smart-city-*-glue`). It needs `s3:GetObject`, `s3:ListBucket`, and `s3:DeleteObject` is *not* required for crawling.
5. Output: database `smart_city_catalog`. Table prefix empty.
6. Run the crawler after Spark has flushed at least one parquet/json batch. Expect **five tables**.

## CLI

```bash
aws glue start-crawler --name smart-city-dev-topics-crawler
aws glue get-crawler --name smart-city-dev-topics-crawler
aws glue get-tables --database-name smart_city_catalog
```

## Schema drift

Producers and Spark share `streaming/schemas.py`. If you add a field, restart Spark so `from_json` picks it up, land a new batch, then **re-run the crawler** (`updateBehavior = UPDATE_IN_DATABASE`).
