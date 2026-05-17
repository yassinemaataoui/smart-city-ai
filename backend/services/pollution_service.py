import httpx
import os
import random
from datetime import datetime

class PollutionService:
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY", "")
        self.base_url = "http://api.openweathermap.org/data/2.5/air_pollution"
    
    async def get_pollution_data(self, lat: float = 33.5731, lon: float = -7.5898):
        """Fetch air quality data"""
        if not self.api_key:
            # Return simulated data
            aqi = random.randint(1, 5)
            return {
                "type": "pollution",
                "latitude": lat,
                "longitude": lon,
                "aqi": aqi,
                "pm25": round(random.uniform(5, 50), 1),
                "pm10": round(random.uniform(10, 80), 1),
                "no2": round(random.uniform(5, 40), 1),
                "o3": round(random.uniform(20, 100), 1),
                "so2": round(random.uniform(1, 20), 1),
                "co": round(random.uniform(200, 1000), 1),
                "status": self._get_aqi_status(aqi),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.base_url,
                params={
                    "lat": lat,
                    "lon": lon,
                    "appid": self.api_key
                }
            )
            if response.status_code == 200:
                data = response.json()
                aqi_data = data.get("list", [{}])[0]
                main = aqi_data.get("main", {})
                components = aqi_data.get("components", {})
                aqi = main.get("aqi", 1)
                
                return {
                    "type": "pollution",
                    "latitude": lat,
                    "longitude": lon,
                    "aqi": aqi,
                    "pm25": components.get("pm2_5", 0),
                    "pm10": components.get("pm10", 0),
                    "no2": components.get("no2", 0),
                    "o3": components.get("o3", 0),
                    "so2": components.get("so2", 0),
                    "co": components.get("co", 0),
                    "status": self._get_aqi_status(aqi),
                    "timestamp": datetime.utcnow().isoformat()
                }
            return None
    
    def _get_aqi_status(self, aqi: int) -> str:
        """Get AQI status description"""
        statuses = {
            1: "Good",
            2: "Fair",
            3: "Moderate",
            4: "Poor",
            5: "Very Poor"
        }
        return statuses.get(aqi, "Unknown")
    
    async def get_historical_pollution(self, lat: float, lon: float, start: int, end: int):
        """Get historical pollution data"""
        if not self.api_key:
            return []
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/history",
                params={
                    "lat": lat,
                    "lon": lon,
                    "start": start,
                    "end": end,
                    "appid": self.api_key
                }
            )
            if response.status_code == 200:
                return response.json().get("list", [])
            return []