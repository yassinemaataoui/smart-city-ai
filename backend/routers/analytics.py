from fastapi import APIRouter, Depends
from kafka import KafkaConsumer
import json
from datetime import datetime
import os

router = APIRouter()

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

@router.get("/traffic-stats")
async def get_traffic_stats():
    """Get aggregated traffic statistics"""
    # In production, this would query ksqlDB or a database
    return {
        "average_speed": 42.5,
        "congestion_zones": 3,
        "total_vehicles": 12500,
        "peak_hours": ["08:00", "18:00"],
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/weather-stats")
async def get_weather_stats():
    """Get weather statistics"""
    return {
        "average_temperature": 24.3,
        "max_temperature": 31.2,
        "min_temperature": 18.5,
        "average_humidity": 68,
        "rain_probability": 15,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/pollution-stats")
async def get_pollution_stats():
    """Get pollution statistics"""
    return {
        "average_aqi": 3.2,
        "clean_areas": 12,
        "polluted_areas": 3,
        "pm25_average": 18.5,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/alerts")
async def get_recent_alerts(limit: int = 10):
    """Get recent alerts from Kafka"""
    alerts = []
    try:
        consumer = KafkaConsumer(
            'alerts_topic',
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            auto_offset_reset='latest',
            consumer_timeout_ms=5000
        )
        
        for message in consumer:
            alerts.append(message.value)
            if len(alerts) >= limit:
                break
        
        consumer.close()
    except Exception as e:
        # Return mock alerts if Kafka is not available
        alerts = [
            {
                "type": "traffic",
                "severity": "high",
                "message": "Heavy congestion detected on Highway A1",
                "timestamp": datetime.utcnow().isoformat()
            },
            {
                "type": "pollution",
                "severity": "medium",
                "message": "PM2.5 levels above threshold in Downtown",
                "timestamp": datetime.utcnow().isoformat()
            }
        ]
    
    return {"alerts": alerts, "count": len(alerts)}