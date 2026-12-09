# Contributing

Thanks for improving this pipeline. Keep changes small, tested, and free of secrets.

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
make install
```

Copy examples, never commit the filled-in files:

```bash
cp .env.example .env
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
```

## Checks to run locally

```bash
make lint
make test
```

GitHub Actions runs the same Ruff + Pytest job on Python 3.11. Unit tests must pass without Kafka, Spark, MinIO, or AWS credentials.

## Project conventions

- IoT generators live in `producers/`. They publish through `EventBus` (`MemoryBus` in tests, `KafkaBus` at runtime).
- JSON contracts live in `streaming/schemas.py`. Spark `StructType` is built only when PySpark is installed.
- Glue crawler notes stay in `glue/`; Athena/Redshift SQL stays in `sql/`.
- Add fixtures under `tests/fixtures/` for each Kafka topic. Do not start Docker in unit tests.
- Pin new Python dependencies in `requirements.txt` (runtime) or `requirements-dev.txt` (CI only).
- Do not commit `.env`, `terraform.tfvars`, keys, tokens, or lake dumps.

## Pull requests

1. Branch from `main`.
2. Include tests for producer, schema, or path behavior changes.
3. Describe whether you touched the local file demo, Kafka/MinIO compose, Spark submit, or AWS Terraform.
