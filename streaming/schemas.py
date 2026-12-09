"""JSON contracts for the five IoT topics. Spark StructType is built only when PySpark is present."""

from __future__ import annotations

from producers.topics import TopicName, topic_key

FieldSpec = tuple[str, str]

SCHEMA_FIELDS: dict[str, tuple[FieldSpec, ...]] = {
    TopicName.VEHICLE.value: (
        ("id", "string"),
        ("device_id", "string"),
        ("timestamp", "string"),
        ("location", "string"),
        ("speed", "double"),
        ("direction", "string"),
        ("make", "string"),
        ("model", "string"),
        ("year", "int"),
        ("fuel_type", "string"),
    ),
    TopicName.GPS.value: (
        ("id", "string"),
        ("device_id", "string"),
        ("timestamp", "string"),
        ("speed", "double"),
        ("direction", "string"),
        ("vehicle_type", "string"),
    ),
    TopicName.TRAFFIC.value: (
        ("id", "string"),
        ("device_id", "string"),
        ("camera_id", "string"),
        ("location", "string"),
        ("timestamp", "string"),
        ("snapshot", "string"),
    ),
    TopicName.WEATHER.value: (
        ("id", "string"),
        ("device_id", "string"),
        ("location", "string"),
        ("timestamp", "string"),
        ("temperature", "double"),
        ("weather_condition", "string"),
        ("humidity", "double"),
        ("wind_speed", "double"),
        ("precipitation", "double"),
        ("air_quality_index", "int"),
    ),
    TopicName.EMERGENCY.value: (
        ("id", "string"),
        ("device_id", "string"),
        ("incident_id", "string"),
        ("type", "string"),
        ("timestamp", "string"),
        ("location", "string"),
        ("status", "string"),
        ("description", "string"),
    ),
}

REQUIRED_FIELDS: dict[str, tuple[str, ...]] = {
    topic: tuple(name for name, _typ in fields) for topic, fields in SCHEMA_FIELDS.items()
}

NUMERIC_TYPES = {"double": float, "int": int}


def field_names(topic: str) -> tuple[str, ...]:
    return REQUIRED_FIELDS[topic_key(topic)]


def spark_packages() -> str:
    return ",".join(
        [
            "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1",
            "org.apache.hadoop:hadoop-aws:3.3.4",
            "com.amazonaws:aws-java-sdk-bundle:1.12.262",
        ]
    )


def to_spark_struct(topic: str):
    from pyspark.sql.types import DoubleType, IntegerType, StringType, StructField, StructType

    mapping = {"string": StringType(), "double": DoubleType(), "int": IntegerType()}
    return StructType(
        [StructField(name, mapping[typ], True) for name, typ in SCHEMA_FIELDS[topic_key(topic)]]
    )
