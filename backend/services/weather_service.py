import httpx
import os
from datetime import datetime

class WeatherService:
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY", "")
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    async def get_current_weather(self, city: str = "Casablanca", lat: float = None, lon: float = None):
        """Fetch current weather data"""
        if not self.api_key:
            # Return simulated data
            return {
                "type": "weather",
                "city": city,
                "temperature": 22.5 + (hash(datetime.utcnow().isoformat()) % 10 - 5),
                "humidity": 65 + (hash(datetime.utcnow().isoformat()) % 20 - 10),
                "wind_speed": 12.3 + (hash(datetime.utcnow().isoformat()) % 6 - 3),
                "pressure": 1013,
                "description": "Partly cloudy",
                "timestamp": datetime.utcnow().isoformat()
            }
        
        params = {
            "appid": self.api_key,
            "units": "metric"
        }
        
        if lat and lon:
            params["lat"] = lat
            params["lon"] = lon
        else:
            params["q"] = city
        
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/weather", params=params)
            if response.status_code == 200:
                data = response.json()
                return {
                    "type": "weather",
                    "city": city,
                    "temperature": data["main"]["temp"],
                    "humidity": data["main"]["humidity"],
                    "wind_speed": data["wind"]["speed"],
                    "pressure": data["main"]["pressure"],
                    "description": data["weather"][0]["description"],
                    "timestamp": datetime.utcnow().isoformat()
                }
            return None
    
    async def get_forecast(self, city: str = "Casablanca"):
        """Get 5-day weather forecast"""
        if not self.api_key:
            return []
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/forecast",
                params={
                    "q": city,
                    "appid": self.api_key,
                    "units": "metric"
                }
            )
            if response.status_code == 200:
                data = response.json()
                return [
                    {
                        "datetime": item["dt_txt"],
                        "temperature": item["main"]["temp"],
                        "humidity": item["main"]["humidity"],
                        "description": item["weather"][0]["description"]
                    }
                    for item in data.get("list", [])
                ]
            return []