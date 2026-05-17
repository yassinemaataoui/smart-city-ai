import httpx
import os
import random
from datetime import datetime

class TrafficService:
    def __init__(self):
        self.api_key = os.getenv("TOMTOM_API_KEY", "")
        self.base_url = "https://api.tomtom.com/traffic/services/4"
    
    async def get_traffic_data(self, lat: float = 33.5731, lon: float = -7.5898):
        """Fetch real-time traffic data"""
        if not self.api_key:
            # Return simulated data
            base_flow = 65
            variation = random.uniform(-15, 15)
            flow = max(0, min(100, base_flow + variation))
            
            congestion = "low"
            if flow < 30:
                congestion = "heavy"
            elif flow < 60:
                congestion = "moderate"
            
            return {
                "type": "traffic",
                "latitude": lat,
                "longitude": lon,
                "flow": round(flow, 1),
                "congestion_level": congestion,
                "average_speed": round(60 * (flow / 100), 1),
                "incidents": random.randint(0, 5),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/flowSegmentData/absolute/10/json",
                params={
                    "key": self.api_key,
                    "point": f"{lat},{lon}"
                }
            )
            if response.status_code == 200:
                data = response.json()
                flow = data.get("flowSegmentData", {})
                return {
                    "type": "traffic",
                    "latitude": lat,
                    "longitude": lon,
                    "flow": flow.get("confidence", 0),
                    "congestion_level": flow.get("congestionLevel", "unknown"),
                    "average_speed": flow.get("currentSpeed", 0),
                    "free_flow_speed": flow.get("freeFlowSpeed", 0),
                    "timestamp": datetime.utcnow().isoformat()
                }
            return None
    
    async def get_incidents(self, bbox: str = "33.5,-7.6,33.6,-7.5"):
        """Get traffic incidents in bounding box"""
        if not self.api_key:
            return []
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.tomtom.com/traffic/services/5/incidentDetails",
                params={
                    "key": self.api_key,
                    "bbox": bbox,
                    "language": "en-GB",
                    "timeValidityFilter": "present"
                }
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("incidents", [])
            return []