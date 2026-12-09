# Smart City realtime IoT pipeline

Simulated vehicle, GPS, traffic-camera, weather, and emergency events stream into **Apache Kafka**, Spark Structured Streaming parses JSON with explicit schemas and watermarks, and parquet (or JSON) lands on **S3** or local **MinIO**. **AWS Glue** crawls the lake, **Athena** queries it, and **Redshift** loads via COPY or Spectrum.

This repository recreates the architecture from CodeWithYu’s [Smart City End to End Realtime Data Engineering](https://www.youtube.com/watch?v=Vv_fvwF41_0) (`Vv_fvwF41_0`, ~2h27) on the playlist [AWS End to End Data Engineering Projects](https://www.youtube.com/watch?v=LSlt6iVI_9Y&list=PL_Ct8Cox2p8WjETeFftZePYTvuTRDx5h-). It is **original code**, not a copy of paid/buymeacoffee sources.

Sibling of `C:\Users\thoma\OneDrive\Documents\data-projects\reddit-aws-pipeline` (Reddit batch + MWAA). Do not mix the two trees.

## Architecture

```mermaid
flowchart LR
  subgraph Producers
    V[Vehicle]
    G[GPS]
    T[Traffic camera]
    W[Weather]
    E[Emergency]
  end

  subgraph Local["Docker Compose"]
    Kafka[Kafka KRaft]
    Spark[Spark Structured Streaming]
    MinIO[MinIO S3 API]
  end

  subgraph AWS
    S3[S3 lake topics/]
    Crawler[Glue crawler]
    Catalog[Glue Data Catalog]
    Athena[Athena]
    RS[Redshift COPY / Spectrum]
  end

  V --> Kafka
  G --> Kafka
  T --> Kafka
  W --> Kafka
  E --> Kafka
  Kafka --> Spark
  Spark --> MinIO
  Spark --> S3
  S3 --> Crawler
  Crawler --> Catalog
  Catalog --> Athena
  Catalog --> RS
  S3 --> RS
```

Spark is **ELT ingest only** (parse + watermark + write). Cross-topic joins live in Athena/Redshift SQL so the streaming job stays stateless.

## How to run locally without AWS keys

Unit tests and the file-lake demo need only Python 3.11:

```powershell
cd C:\Users\thoma\OneDrive\Documents\data-projects\smart-city-realtime-pipeline
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements-dev.txt
copy .env.example .env
python -m pytest
python -m streaming.local_demo
```

That writes parquet + JSON under `data/lake/topics/<topic>/` from an in-memory bus. No Kafka, Docker, MinIO, or cloud credentials.

Optional Docker stack (Kafka KRaft + MinIO; Spark is a compose profile):

```powershell
copy .env.example .env
docker compose up -d kafka kafka-init minio minio-init
docker compose --profile produce up --build producer
```

Point Spark at MinIO with the keys in `.env.example` (`minioadmin` / `S3_ENDPOINT=http://minio:9000` inside the compose network). Leave real `AWS_ACCESS_KEY_ID` empty to keep writes on `file:./data/lake`.

Spark UI (when the spark profile is up): [http://localhost:9090](http://localhost:9090). MinIO console: [http://localhost:9001](http://localhost:9001).

## Playlist coverage

| Source | What this repo implements |
| --- | --- |
| Smart City realtime (`Vv_fvwF41_0`) | Five IoT generators, Kafka topics, Spark schemas/watermarks, parquet/json lake, Glue crawler notes, Athena SQL, Redshift COPY + Spectrum IAM, parameterized Terraform |
| Local substitute for S3 | MinIO in Compose; `streaming.local_demo` for a no-broker run |

The video used ZooKeeper + Confluent broker. This compose uses **Kafka 3.7 in KRaft mode** (same client protocol, no ZK). Spark master/worker is optional (`docker compose --profile spark up`).

## Repository layout

```
producers/       vehicle, GPS, traffic, weather, emergency + Kafka/Memory bus
streaming/       schemas, JSON parse, Spark job, local parquet/json sink
glue/            crawler helpers + CRAWLER.md
sql/             Athena, Redshift COPY, Spectrum, IAM notes
terraform/       S3, Glue, Athena, IAM, optional Redshift Serverless
tests/           fixtures per topic; no live Kafka
data/lake        local demo output (gitignored)
```

## Kafka topics and schemas

| Topic | Fields |
| --- | --- |
| `vehicle_data` | id, device_id, timestamp, location, speed, direction, make, model, year, fuel_type |
| `gps_data` | id, device_id, timestamp, speed, direction, vehicle_type |
| `traffic_data` | id, device_id, camera_id, location, timestamp, snapshot (S3 URL placeholder) |
| `weather_data` | id, device_id, location, timestamp, temperature, weather_condition, humidity, wind_speed, precipitation, air_quality_index |
| `emergency_data` | id, device_id, incident_id, type, timestamp, location, status, description |

Join keys: `device_id` + `timestamp`. Watermark column: `timestamp` (2 minutes).

## Spark submit (Compose)

```powershell
docker compose --profile spark up -d --build
docker compose --profile spark exec spark-master spark-submit `
  --master spark://spark-master:7077 `
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262 `
  /opt/spark-work/streaming/spark_job.py
```

Inside the Spark container set `KAFKA_BOOTSTRAP=kafka:29092`. For MinIO also set `S3_ENDPOINT=http://minio:9000` and the minioadmin keys. Structured Streaming **requires `s3:DeleteObject`** on checkpoints (`_spark_metadata`).

## AWS (optional)

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform plan
terraform apply
```

**Always created:** S3 lake (`topics/`, `checkpoints/`, `cameras/`, `athena-results/`, `scripts/`), Glue database + crawler (excludes `_spark_metadata`), Athena workgroup, IAM for Glue / Spark / Redshift COPY+Spectrum.

**Parameterized:** `enable_redshift` (default `false`) — Redshift Serverless namespace/workgroup (needs `vpc_id`, `subnet_ids`, admin password).

Then: Glue crawler notes in `glue/CRAWLER.md`, Athena in `sql/athena_explore.sql`, COPY in `sql/redshift_copy.sql`, Spectrum + IAM traps in `sql/redshift_spectrum.sql` and `sql/IAM.md`.

## Configuration

| File | Purpose |
| --- | --- |
| `.env.example` | Kafka, MinIO, optional AWS. Copy to `.env` (gitignored) |
| `terraform/terraform.tfvars.example` | AWS resource names; copy to `terraform.tfvars` |

Environment variables are read by `config/settings.py`. Empty AWS keys keep the lake on `LAKE_URI`.

## License

MIT — see [LICENSE](LICENSE).
