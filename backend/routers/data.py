from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
import httpx
import os
from datetime import datetime

router = APIRouter()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY", "")

@router.get("/weather")
async def get_weather(city: str = "Casablanca"):
    """Get current weather data"""
    if not OPENWEATHER_API_KEY:
        # Return mock data if no API key
        return {
            "city": city,
            "temperature": 22.5,
            "humidity": 65,
            "wind_speed": 12.3,
            "description": "Partly cloudy",
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.openweathermap.org/data/2.5/weather",
            params={
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric"
            }
        )
        if response.status_code != 200:
            raise HTTPException(status_code=404, detail="City not found")
        
        data = response.json()
        return {
            "city": city,
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"],
            "description": data["weather"][0]["description"],
            "timestamp": datetime.utcnow().isoformat()
        }

@router.get("/traffic")
async def get_traffic(lat: float = 33.5731, lon: float = -7.5898):
    """Get traffic data for a location"""
    if not TOMTOM_API_KEY:
        # Return mock data if no API key
        return {
            "latitude": lat,
            "longitude": lon,
            "flow": 65,
            "congestion_level": "moderate",
            "average_speed": 35.5,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json",
            params={
                "key": TOMTOM_API_KEY,
                "point": f"{lat},{lon}"
            }
        )
        if response.status_code != 200:
            raise HTTPException(status_code=404, detail="Traffic data not available")
        
        data = response.json()
        flow = data.get("flowSegmentData", {})
        return {
            "latitude": lat,
            "longitude": lon,
            "flow": flow.get("confidence", 0),
            "congestion_level": flow.get("congestionLevel", "unknown"),
            "average_speed": flow.get("currentSpeed", 0),
            "timestamp": datetime.utcnow().isoformat()
        }

@router.get("/pollution")
async def get_pollution(lat: float = 33.5731, lon: float = -7.5898):
    """Get air quality data"""
    if not OPENWEATHER_API_KEY:
        # Return mock data if no API key
        return {
            "latitude": lat,
            "longitude": lon,
            "aqi": 3,
            "pm25": 15.2,
            "pm10": 28.5,
            "no2": 12.3,
            "o3": 45.6,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://api.openweathermap.org/data/2.5/air_pollution",
            params={
                "lat": lat,
                "lon": lon,
                "appid": OPENWEATHER_API_KEY
            }
        )
        if response.status_code != 200:
            raise HTTPException(status_code=404, detail="Pollution data not available")
        
        data = response.json()
        aqi_data = data.get("list", [{}])[0]
        main = aqi_data.get("main", {})
        components = aqi_data.get("components", {})
        
        return {
            "latitude": lat,
            "longitude": lon,
            "aqi": main.get("aqi", 0),
            "pm25": components.get("pm2_5", 0),
            "pm10": components.get("pm10", 0),
            "no2": components.get("no2", 0),
            "o3": components.get("o3", 0),
            "timestamp": datetime.utcnow().isoformat()
        }