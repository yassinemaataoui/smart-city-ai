# 🏙️ Smart City AI - Real-Time Monitoring Platform

Enterprise-grade AI-powered Smart City Monitoring & Real-Time Analytics Platform.

## 🚀 Features

- **Real-Time Traffic Monitoring** - Live traffic flow, congestion detection, incident reporting
- **Weather Monitoring** - Temperature, humidity, wind speed, pressure, forecasts
- **Pollution Monitoring** - Air quality index, PM2.5, PM10, NO2, O3, SO2, CO levels
- **AI Predictions** - Machine learning models for traffic and pollution forecasting
- **Smart Alerts** - Automated anomaly detection with severity classification
- **Live Dashboard** - Real-time WebSocket updates with interactive maps and charts

## 🏗️ Architecture



## 🛠️ Tech Stack

### Backend
- FastAPI (Python)
- Kafka-python
- Scikit-learn, Pandas, NumPy
- JWT Authentication

### Streaming
- Apache Kafka
- Zookeeper
- ksqlDB

### Frontend
- HTML5, CSS3, Vanilla JavaScript (ES6)
- Chart.js
- Leaflet.js

### Infrastructure
- Docker & Docker Compose

## 📁 Project Structure


## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- OpenWeather API Key (optional)
- TomTom API Key (optional)

smart-city-ai/
│
├── backend/
│   ├── app/
│   │   └── __init__.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── data.py
│   │   ├── analytics.py
│   │   └── predictions.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── weather_service.py
│   │   ├── traffic_service.py
│   │   └── pollution_service.py
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── prediction_engine.py
│   │   ├── anomaly_detector.py
│   │   └── models/
│   │       ├── traffic_model.pkl
│   │       ├── pollution_model.pkl
│   │       ├── traffic_anomaly.pkl
│   │       ├── pollution_anomaly.pkl
│   │       └── weather_anomaly.pkl
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── config.js
│   │   ├── api.js
│   │   ├── websocket.js
│   │   ├── charts.js
│   │   ├── map.js
│   │   └── app.js
│   └── assets/
│       └── (images, icons)
│
├── docker/
│   ├── Dockerfile.backend
│   └── Dockerfile.frontend
│
├── ksqldb/
│   └── queries.sql
│
├── scripts/
│   ├── setup-kafka.sh
│   └── setup-ksqldb.sh
│
├── docker-compose.yml
├── .env.example
└── README.md

### 1. Clone & Configure

```bash
git clone <repository>
cd smart-city-ai
cp .env.example .env
# Edit .env with your API keys

docker-compose up -d

3. Access Dashboard
Frontend: http://localhost
Backend API: http://localhost:8000
API Docs: http://localhost:8000/docs
ksqlDB: http://localhost:8088
4. Login
Username: admin
Password: admin123

cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload

cd frontend
# Use any static server
python -m http.server 8080
# Or use VS Code Live Server


docker-compose up -d"# smart-city-ai" 
