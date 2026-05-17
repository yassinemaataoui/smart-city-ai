-- Create streams from Kafka topics
CREATE STREAM traffic_stream (
    type VARCHAR,
    latitude DOUBLE,
    longitude DOUBLE,
    flow DOUBLE,
    congestion_level VARCHAR,
    average_speed DOUBLE,
    incidents INT,
    timestamp VARCHAR
) WITH (
    KAFKA_TOPIC = 'traffic_topic',
    VALUE_FORMAT = 'JSON',
    TIMESTAMP = 'timestamp'
);

CREATE STREAM weather_stream (
    type VARCHAR,
    city VARCHAR,
    temperature DOUBLE,
    humidity DOUBLE,
    wind_speed DOUBLE,
    pressure DOUBLE,
    description VARCHAR,
    timestamp VARCHAR
) WITH (
    KAFKA_TOPIC = 'weather_topic',
    VALUE_FORMAT = 'JSON',
    TIMESTAMP = 'timestamp'
);

CREATE STREAM pollution_stream (
    type VARCHAR,
    latitude DOUBLE,
    longitude DOUBLE,
    aqi INT,
    pm25 DOUBLE,
    pm10 DOUBLE,
    no2 DOUBLE,
    o3 DOUBLE,
    so2 DOUBLE,
    co DOUBLE,
    status VARCHAR,
    timestamp VARCHAR
) WITH (
    KAFKA_TOPIC = 'pollution_topic',
    VALUE_FORMAT = 'JSON',
    TIMESTAMP = 'timestamp'
);

-- Average traffic speed in last 5 minutes
CREATE TABLE avg_traffic_speed AS
SELECT
    congestion_level,
    AVG(average_speed) as avg_speed,
    AVG(flow) as avg_flow,
    COUNT(*) as record_count
FROM traffic_stream
WINDOW TUMBLING (SIZE 5 MINUTES)
GROUP BY congestion_level
EMIT CHANGES;

-- Congestion detection
CREATE TABLE congestion_alerts AS
SELECT
    congestion_level,
    COUNT(*) as congested_zones,
    AVG(flow) as avg_flow
FROM traffic_stream
WINDOW TUMBLING (SIZE 5 MINUTES)
WHERE flow < 30
GROUP BY congestion_level
HAVING COUNT(*) > 2
EMIT CHANGES;

-- Pollution aggregation by AQI level
CREATE TABLE pollution_summary AS
SELECT
    status,
    AVG(aqi) as avg_aqi,
    AVG(pm25) as avg_pm25,
    AVG(pm10) as avg_pm10,
    COUNT(*) as location_count
FROM pollution_stream
WINDOW TUMBLING (SIZE 10 MINUTES)
GROUP BY status
EMIT CHANGES;

-- High pollution alert
CREATE TABLE high_pollution_alert AS
SELECT
    status,
    AVG(aqi) as avg_aqi,
    MAX(pm25) as max_pm25
FROM pollution_stream
WINDOW TUMBLING (SIZE 5 MINUTES)
WHERE aqi >= 4
GROUP BY status
EMIT CHANGES;

-- Combined city health score
CREATE TABLE city_health_score AS
SELECT
    'city_health' as metric,
    AVG(t.average_speed) as avg_traffic_speed,
    AVG(p.aqi) as avg_pollution,
    AVG(w.temperature) as avg_temperature,
    COUNT(*) as total_records
FROM traffic_stream t
LEFT JOIN pollution_stream p WITHIN 10 MINUTES ON t.type = p.type
LEFT JOIN weather_stream w WITHIN 10 MINUTES ON t.type = w.type
WINDOW TUMBLING (SIZE 15 MINUTES)
GROUP BY 'city_health'
EMIT CHANGES;