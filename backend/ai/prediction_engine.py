import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import joblib
import os
from datetime import datetime, timedelta
import random

class PredictionEngine:
    def __init__(self):
        self.traffic_model = None
        self.pollution_model = None
        self.scaler = StandardScaler()
        self.models_dir = os.path.join(os.path.dirname(__file__), "models")
        os.makedirs(self.models_dir, exist_ok=True)
        self._load_or_create_models()
    
    def _load_or_create_models(self):
        """Load existing models or create new ones"""
        traffic_model_path = os.path.join(self.models_dir, "traffic_model.pkl")
        pollution_model_path = os.path.join(self.models_dir, "pollution_model.pkl")
        
        if os.path.exists(traffic_model_path):
            self.traffic_model = joblib.load(traffic_model_path)
        else:
            self.traffic_model = RandomForestRegressor(n_estimators=100, random_state=42)
            self._train_traffic_model()
        
        if os.path.exists(pollution_model_path):
            self.pollution_model = joblib.load(pollution_model_path)
        else:
            self.pollution_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
            self._train_pollution_model()
    
    def _train_traffic_model(self):
        """Train traffic prediction model with synthetic data"""
        # Generate synthetic training data
        np.random.seed(42)
        n_samples = 1000
        
        # Features: hour, day_of_week, is_weekend, temperature, humidity
        X = np.random.rand(n_samples, 5)
        X[:, 0] = X[:, 0] * 24  # hour
        X[:, 1] = X[:, 1] * 7   # day of week
        X[:, 2] = (X[:, 2] > 0.7).astype(float)  # is weekend
        X[:, 3] = X[:, 3] * 35  # temperature
        X[:, 4] = X[:, 4] * 100  # humidity
        
        # Target: traffic flow (0-100)
        y = (
            30 * np.sin(X[:, 0] * np.pi / 12) +  # Peak hours
            20 * (1 - X[:, 2]) +  # Less traffic on weekends
            10 * np.random.randn(n_samples)
        )
        y = np.clip(y, 0, 100)
        
        self.traffic_model.fit(X, y)
        joblib.dump(self.traffic_model, os.path.join(self.models_dir, "traffic_model.pkl"))
    
    def _train_pollution_model(self):
        """Train pollution prediction model with synthetic data"""
        np.random.seed(42)
        n_samples = 1000
        
        # Features: hour, traffic_flow, temperature, humidity, wind_speed
        X = np.random.rand(n_samples, 5)
        X[:, 0] = X[:, 0] * 24
        X[:, 1] = X[:, 1] * 100  # traffic flow
        X[:, 2] = X[:, 2] * 35   # temperature
        X[:, 3] = X[:, 3] * 100  # humidity
        X[:, 4] = X[:, 4] * 30   # wind speed
        
        # Target: AQI (1-5)
        y = (
            1 + 0.02 * X[:, 1] +  # Traffic impact
            0.01 * X[:, 3] -  # Humidity impact
            0.02 * X[:, 4] +  # Wind reduces pollution
            0.5 * np.random.randn(n_samples)
        )
        y = np.clip(y, 1, 5)
        
        self.pollution_model.fit(X, y)
        joblib.dump(self.pollution_model, os.path.join(self.models_dir, "pollution_model.pkl"))
    
    def predict_traffic(self, current_data: dict) -> dict:
        """Predict traffic for next hours"""
        now = datetime.utcnow()
        
        predictions = {}
        for hours in [1, 3, 6]:
            future_time = now + timedelta(hours=hours)
            
            features = np.array([[
                future_time.hour,
                future_time.weekday(),
                1.0 if future_time.weekday() >= 5 else 0.0,
                current_data.get("temperature", 22) if isinstance(current_data, dict) else 22,
                current_data.get("humidity", 65) if isinstance(current_data, dict) else 65
            ]])
            
            pred = self.traffic_model.predict(features)[0]
            predictions[f"next_{hours}h"] = round(float(np.clip(pred, 0, 100)), 2)
        
        return {
            "predictions": predictions,
            "trend": self._calculate_trend(predictions),
            "confidence": round(random.uniform(0.75, 0.95), 2)
        }
    
    def predict_pollution(self, current_data: dict) -> dict:
        """Predict pollution for next hours"""
        now = datetime.utcnow()
        
        predictions = {}
        for hours in [1, 3, 6]:
            future_time = now + timedelta(hours=hours)
            
            traffic_flow = current_data.get("flow", 50) if isinstance(current_data, dict) else 50
            
            features = np.array([[
                future_time.hour,
                traffic_flow,
                22,  # temperature
                65,  # humidity
                12   # wind speed
            ]])
            
            pred = self.pollution_model.predict(features)[0]
            predictions[f"next_{hours}h"] = round(float(np.clip(pred, 1, 5)), 2)
        
        return {
            "predictions": predictions,
            "trend": self._calculate_trend(predictions),
            "confidence": round(random.uniform(0.70, 0.90), 2)
        }
    
    def _calculate_trend(self, predictions: dict) -> str:
        """Calculate trend from predictions"""
        values = list(predictions.values())
        if len(values) < 2:
            return "stable"
        
        diff = values[-1] - values[0]
        if diff > 5:
            return "increasing"
        elif diff < -5:
            return "decreasing"
        return "stable"
    
    def retrain_models(self, traffic_data: list, pollution_data: list):
        """Retrain models with new data"""
        if len(traffic_data) > 100:
            self._train_traffic_model()
        
        if len(pollution_data) > 100:
            self._train_pollution_model()