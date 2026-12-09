-- Warehouse analytics. Works in Athena (swap smart_city_catalog) or
-- Redshift Spectrum (swap smart_city).

-- Route speed profile
SELECT
    timestamp,
    speed,
    location
FROM smart_city.vehicle_data
ORDER BY timestamp;

-- Weather vs speed (same tick)
SELECT
    v.timestamp,
    v.speed,
    w.weather_condition,
    w.temperature,
    w.air_quality_index
FROM smart_city.vehicle_data v
JOIN smart_city.weather_data w
    ON v.device_id = w.device_id
    AND v.timestamp = w.timestamp
ORDER BY v.timestamp;

-- Incidents with nearest camera snapshot
SELECT
    e.timestamp,
    e.type,
    e.status,
    t.camera_id,
    t.snapshot
FROM smart_city.emergency_data e
JOIN smart_city.traffic_data t
    ON e.device_id = t.device_id
    AND e.timestamp = t.timestamp
WHERE e.type <> 'none';
