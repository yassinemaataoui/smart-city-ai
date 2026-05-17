#!/bin/bash

# Run ksqlDB queries
echo "Setting up ksqlDB streams and tables..."

docker exec -i smartcity-ksqldb ksql http://localhost:8088 <<EOF
SET 'auto.offset.reset' = 'earliest';

CREATE STREAM IF NOT EXISTS traffic_stream (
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

CREATE STREAM IF NOT EXISTS weather_stream (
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

CREATE STREAM IF NOT EXISTS pollution_stream (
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

SHOW STREAMS;
EOF

echo "ksqlDB setup complete!"