PYTHON ?= python
COMPOSE ?= docker compose

.PHONY: help install test lint fmt up down up-spark produce demo submit-spark

help:
	@echo "install       pip install requirements-dev.txt"
	@echo "test          pytest (no Kafka/AWS)"
	@echo "lint          ruff check"
	@echo "fmt           ruff format"
	@echo "up            Kafka KRaft + MinIO"
	@echo "up-spark      Kafka + MinIO + Spark master/worker"
	@echo "down          docker compose down"
	@echo "produce       IoT generators -> Kafka (needs compose up)"
	@echo "demo          local parquet/json lake, no Kafka"
	@echo "submit-spark  spark-submit streaming job inside the master container"

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements-dev.txt

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check .

fmt:
	$(PYTHON) -m ruff format .

up:
	$(COMPOSE) up -d kafka kafka-init minio minio-init

up-spark:
	$(COMPOSE) --profile spark up -d --build

down:
	$(COMPOSE) --profile spark --profile produce down

produce:
	$(PYTHON) -m producers.runner

demo:
	$(PYTHON) -m streaming.local_demo

submit-spark:
	$(COMPOSE) --profile spark exec spark-master spark-submit --master spark://spark-master:7077 --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262 /opt/spark-work/streaming/spark_job.py
