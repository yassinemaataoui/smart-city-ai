
---

## 7. Kafka Setup Script

**scripts/setup-kafka.sh**
```bash
#!/bin/bash

# Create Kafka topics
echo "Creating Kafka topics..."

docker exec smartcity-kafka kafka-topics --create --if-not-exists \
    --bootstrap-server localhost:9092 \
    --replication-factor 1 \
    --partitions 3 \
    --topic traffic_topic

docker exec smartcity-kafka kafka-topics --create --if-not-exists \
    --bootstrap-server localhost:9092 \
    --replication-factor 1 \
    --partitions 3 \
    --topic weather_topic

docker exec smartcity-kafka kafka-topics --create --if-not-exists \
    --bootstrap-server localhost:9092 \
    --replication-factor 1 \
    --partitions 3 \
    --topic pollution_topic

docker exec smartcity-kafka kafka-topics --create --if-not-exists \
    --bootstrap-server localhost:9092 \
    --replication-factor 1 \
    --partitions 3 \
    --topic alerts_topic

docker exec smartcity-kafka kafka-topics --create --if-not-exists \
    --bootstrap-server localhost:9092 \
    --replication-factor 1 \
    --partitions 3 \
    --topic prediction_topic

echo "Topics created successfully!"
echo ""
echo "Listing topics:"
docker exec smartcity-kafka kafka-topics --list --bootstrap-server localhost:9092