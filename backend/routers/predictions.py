from fastapi import APIRouter
from datetime import datetime
import random

router = APIRouter()

@router.get("/traffic")
async def predict_traffic():
    """Get traffic predictions"""
    return {
        "prediction": {
            "next_hour": random.uniform(40, 80),
            "next_3_hours": random.uniform(35, 85),
            "next_6_hours": random.uniform(30, 90)
        },
        "trend": "increasing",
        "confidence": 0.85,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/pollution")
async def predict_pollution():
    """Get pollution predictions"""
    return {
        "prediction": {
            "next_hour": random.uniform(2, 5),
            "next_3_hours": random.uniform(2, 6),
            "next_6_hours": random.uniform(1, 7)
        },
        "trend": "stable",
        "confidence": 0.78,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/anomalies")
async def detect_anomalies():
    """Get anomaly detection results"""
    return {
        "anomalies_detected": [
            {
                "type": "traffic_spike",
                "location": "Highway A1 - KM 15",
                "severity": "high",
                "confidence": 0.92
            },
            {
                "type": "weather_anomaly",
                "location": "Downtown",
                "severity": "medium",
                "confidence": 0.76
            }
        ],
        "timestamp": datetime.utcnow().isoformat()
    }