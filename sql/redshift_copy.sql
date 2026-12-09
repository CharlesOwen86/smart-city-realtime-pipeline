-- Native COPY from parquet on S3 into Redshift (optional local warehouse tables).
-- Replace bucket and IAM role. The role must be attached to the namespace/cluster.

CREATE TABLE IF NOT EXISTS vehicle_data (
    id            VARCHAR(64),
    device_id     VARCHAR(64),
    timestamp     TIMESTAMP,
    location      VARCHAR(64),
    speed         DOUBLE PRECISION,
    direction     VARCHAR(8),
    make          VARCHAR(64),
    model         VARCHAR(64),
    year          INTEGER,
    fuel_type     VARCHAR(32)
);

COPY vehicle_data
FROM 's3://your-smart-city-bucket/topics/vehicle_data/parquet/'
IAM_ROLE 'arn:aws:iam::123456789012:role/smart-city-dev-redshift'
FORMAT AS PARQUET;

CREATE TABLE IF NOT EXISTS gps_data (
    id            VARCHAR(64),
    device_id     VARCHAR(64),
    timestamp     TIMESTAMP,
    speed         DOUBLE PRECISION,
    direction     VARCHAR(8),
    vehicle_type  VARCHAR(32)
);

COPY gps_data
FROM 's3://your-smart-city-bucket/topics/gps_data/parquet/'
IAM_ROLE 'arn:aws:iam::123456789012:role/smart-city-dev-redshift'
FORMAT AS PARQUET;

CREATE TABLE IF NOT EXISTS traffic_data (
    id            VARCHAR(64),
    device_id     VARCHAR(64),
    camera_id     VARCHAR(64),
    location      VARCHAR(64),
    timestamp     TIMESTAMP,
    snapshot      VARCHAR(512)
);

COPY traffic_data
FROM 's3://your-smart-city-bucket/topics/traffic_data/parquet/'
IAM_ROLE 'arn:aws:iam::123456789012:role/smart-city-dev-redshift'
FORMAT AS PARQUET;

CREATE TABLE IF NOT EXISTS weather_data (
    id                  VARCHAR(64),
    device_id           VARCHAR(64),
    location            VARCHAR(64),
    timestamp           TIMESTAMP,
    temperature         DOUBLE PRECISION,
    weather_condition   VARCHAR(32),
    humidity            DOUBLE PRECISION,
    wind_speed          DOUBLE PRECISION,
    precipitation       DOUBLE PRECISION,
    air_quality_index   INTEGER
);

COPY weather_data
FROM 's3://your-smart-city-bucket/topics/weather_data/parquet/'
IAM_ROLE 'arn:aws:iam::123456789012:role/smart-city-dev-redshift'
FORMAT AS PARQUET;

CREATE TABLE IF NOT EXISTS emergency_data (
    id            VARCHAR(64),
    device_id     VARCHAR(64),
    incident_id   VARCHAR(64),
    type          VARCHAR(32),
    timestamp     TIMESTAMP,
    location      VARCHAR(64),
    status        VARCHAR(32),
    description   VARCHAR(512)
);

COPY emergency_data
FROM 's3://your-smart-city-bucket/topics/emergency_data/parquet/'
IAM_ROLE 'arn:aws:iam::123456789012:role/smart-city-dev-redshift'
FORMAT AS PARQUET;
