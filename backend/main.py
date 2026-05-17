import asyncio
import json
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
import bcrypt
from datetime import datetime, timedelta

from kafka import KafkaProducer, KafkaConsumer
import threading
import json

from services.weather_service import WeatherService
from services.traffic_service import TrafficService
from services.pollution_service import PollutionService
from ai.prediction_engine import PredictionEngine
from ai.anomaly_detector import AnomalyDetector

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "default_secret_key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Security
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Fake user database
fake_users_db = {
    "admin": {
        "username": "admin",
        "full_name": "Admin User",
        "email": "admin@smartcity.ai",
        "hashed_password": bcrypt.hashpw("admin123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8"),
        "disabled": False,
    }
}

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

# Global state
connected_clients = []
producer = None
prediction_engine = PredictionEngine()
anomaly_detector = AnomalyDetector()

def get_password_hash(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password, hashed_password):
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def authenticate_user(username: str, password: str):
    user = fake_users_db.get(username)
    if not user:
        return False
    if not verify_password(password, user["hashed_password"]):
        return False
    return user

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = fake_users_db.get(username)
    if user is None:
        raise credentials_exception
    return user

# Kafka Producer
def get_kafka_producer():
    global producer
    if producer is None:
        try:
            producer = KafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None
            )
        except Exception as e:
            print(f"Kafka Producer connection failed: {e}")
    return producer

# Kafka Consumer for broadcasting to WebSockets
def kafka_consumer_thread(loop):
    try:
        consumer = KafkaConsumer(
            'alerts_topic',
            'prediction_topic',
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            group_id='websocket_broadcasters',
            auto_offset_reset='latest'
        )
        
        for message in consumer:
            topic = message.topic
            data = message.value
            
            # Broadcast to all connected WebSocket clients
            asyncio.run_coroutine_threadsafe(broadcast_message({
                "type": topic,
                "data": data,
                "timestamp": datetime.utcnow().isoformat()
            }), loop)
    except Exception as e:
        print(f"Kafka Consumer connection failed: {e}")

async def broadcast_message(message: dict):
    disconnected = []
    for client in connected_clients:
        try:
            await client.send_json(message)
        except:
            disconnected.append(client)
    
    for client in disconnected:
        if client in connected_clients:
            connected_clients.remove(client)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    get_kafka_producer()
    
    loop = asyncio.get_running_loop()
    # Start Kafka consumer in background thread
    consumer_thread = threading.Thread(target=kafka_consumer_thread, args=(loop,), daemon=True)
    consumer_thread.start()
    
    # Start data producers
    asyncio.create_task(data_production_loop())
    
    yield
    
    # Shutdown
    if producer:
        producer.close()

app = FastAPI(
    title="Smart City AI API",
    description="AI-powered Smart City Monitoring & Real-Time Analytics Platform",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from routers import auth, data, analytics, predictions
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(data.router, prefix="/api/data", tags=["Data"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            # Keep connection alive and handle client messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "subscribe":
                await websocket.send_json({
                    "type": "subscription_confirmed",
                    "channels": message.get("channels", [])
                })
            elif message.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
                
    except WebSocketDisconnect:
        if websocket in connected_clients:
            connected_clients.remove(websocket)
    except Exception as e:
        if websocket in connected_clients:
            connected_clients.remove(websocket)

async def data_production_loop():
    """Main loop to fetch data and send to Kafka"""
    weather_service = WeatherService()
    traffic_service = TrafficService()
    pollution_service = PollutionService()
    
    while True:
        try:
            if producer is None:
                get_kafka_producer()
                
            # Fetch and produce weather data
            weather_data = await weather_service.get_current_weather()
            if weather_data:
                if producer:
                    producer.send('weather_topic', value=weather_data)
                
                # Check for weather anomalies
                anomaly = anomaly_detector.check_weather_anomaly(weather_data)
                if anomaly and producer:
                    producer.send('alerts_topic', value=anomaly)
            
            # Fetch and produce traffic data
            traffic_data = await traffic_service.get_traffic_data()
            if traffic_data:
                if producer:
                    producer.send('traffic_topic', value=traffic_data)
                
                # Check for traffic anomalies
                anomaly = anomaly_detector.check_traffic_anomaly(traffic_data)
                if anomaly and producer:
                    producer.send('alerts_topic', value=anomaly)
            
            # Fetch and produce pollution data
            pollution_data = await pollution_service.get_pollution_data()
            if pollution_data:
                if producer:
                    producer.send('pollution_topic', value=pollution_data)
                
                # Check for pollution anomalies
                anomaly = anomaly_detector.check_pollution_anomaly(pollution_data)
                if anomaly and producer:
                    producer.send('alerts_topic', value=anomaly)
            
            # Generate predictions
            traffic_prediction = prediction_engine.predict_traffic(traffic_data)
            pollution_prediction = prediction_engine.predict_pollution(pollution_data)
            
            if producer:
                producer.send('prediction_topic', value={
                    "traffic_prediction": traffic_prediction,
                    "pollution_prediction": pollution_prediction,
                    "timestamp": datetime.utcnow().isoformat()
                })
            
            # Broadcast to WebSocket clients
            await broadcast_message({
                "type": "update",
                "data": {
                    "weather": weather_data,
                    "traffic": traffic_data,
                    "pollution": pollution_data,
                    "predictions": {
                        "traffic": traffic_prediction,
                        "pollution": pollution_prediction
                    }
                },
                "timestamp": datetime.utcnow().isoformat()
            })
            
        except Exception as e:
            print(f"Error in data production loop: {e}")
        
        await asyncio.sleep(30)  # Update every 30 seconds

@app.get("/")
async def root():
    return {
        "message": "Smart City AI API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)