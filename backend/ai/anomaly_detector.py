from datetime import datetime

class AnomalyDetector:
    def __init__(self):
        # Define thresholds for anomalies
        self.weather_thresholds = {
            "temp_high": 40.0,
            "temp_low": 0.0,
            "wind_high": 20.0
        }
        self.traffic_thresholds = {
            "flow_low": 20,
            "congestion": ["heavy"]
        }
        self.pollution_thresholds = {
            "aqi_high": 4, # 4 is Poor, 5 is Very Poor
            "pm25_high": 50.0
        }

    def check_weather_anomaly(self, data: dict):
        if not data:
            return None
        
        anomalies = []
        if data.get("temperature", 20) > self.weather_thresholds["temp_high"]:
            anomalies.append("High Temperature Alert")
        elif data.get("temperature", 20) < self.weather_thresholds["temp_low"]:
            anomalies.append("Low Temperature Alert")
            
        if data.get("wind_speed", 0) > self.weather_thresholds["wind_high"]:
            anomalies.append("High Wind Speed Alert")
            
        if anomalies:
            return {
                "type": "weather_anomaly",
                "severity": "high",
                "message": " | ".join(anomalies),
                "data": data,
                "timestamp": datetime.utcnow().isoformat()
            }
        return None

    def check_traffic_anomaly(self, data: dict):
        if not data:
            return None
            
        anomalies = []
        if data.get("flow", 100) < self.traffic_thresholds["flow_low"]:
            anomalies.append("Severe Traffic Jam")
            
        if data.get("congestion_level") in self.traffic_thresholds["congestion"]:
            anomalies.append("Heavy Congestion")
            
        if anomalies:
            return {
                "type": "traffic_anomaly",
                "severity": "high",
                "message": " | ".join(anomalies),
                "data": data,
                "timestamp": datetime.utcnow().isoformat()
            }
        return None

    def check_pollution_anomaly(self, data: dict):
        if not data:
            return None
            
        anomalies = []
        if data.get("aqi", 1) >= self.pollution_thresholds["aqi_high"]:
            anomalies.append("Poor Air Quality")
            
        if data.get("pm25", 0) > self.pollution_thresholds["pm25_high"]:
            anomalies.append("High PM2.5 Levels")
            
        if anomalies:
            return {
                "type": "pollution_anomaly",
                "severity": "high",
                "message": " | ".join(anomalies),
                "data": data,
                "timestamp": datetime.utcnow().isoformat()
            }
        return None
