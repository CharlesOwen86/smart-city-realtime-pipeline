-- Athena over Glue-crawled Smart City parquet.
-- Workgroup output: s3://<bucket>/athena-results/

-- Latest vehicle telemetry
SELECT
    device_id,
    timestamp,
    location,
    speed,
    direction,
    make,
    model,
    fuel_type
FROM smart_city_catalog.vehicle_data
ORDER BY timestamp DESC
LIMIT 50;

-- GPS speed histogram
SELECT
    vehicle_type,
    ROUND(speed, 0) AS speed_kmh,
    COUNT(*) AS readings
FROM smart_city_catalog.gps_data
GROUP BY vehicle_type, ROUND(speed, 0)
ORDER BY speed_kmh;

-- Cameras that saw the device
SELECT camera_id, COUNT(*) AS frames
FROM smart_city_catalog.traffic_data
GROUP BY camera_id
ORDER BY frames DESC;

-- Weather along the route
SELECT
    timestamp,
    location,
    temperature,
    weather_condition,
    humidity,
    air_quality_index
FROM smart_city_catalog.weather_data
ORDER BY timestamp;

-- Active incidents joined to vehicle location (ELT join lives here, not in Spark)
SELECT
    e.timestamp,
    e.type,
    e.status,
    e.description,
    v.location AS vehicle_location,
    v.speed
FROM smart_city_catalog.emergency_data e
JOIN smart_city_catalog.vehicle_data v
    ON e.device_id = v.device_id
    AND e.timestamp = v.timestamp
WHERE e.type <> 'none'
ORDER BY e.timestamp;
