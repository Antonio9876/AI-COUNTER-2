import json
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Set, Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import engine, get_db, Base
from models import User, Device, Statistics, Event, AIReport
from schemas import (
    UserCreate, UserLogin, UserResponse, Token,
    DeviceResponse, ChartDataPoint, ChartDataResponse,
    AIReportRequest, EventResponse
)
from auth import (
    get_password_hash, create_access_token, 
    get_current_user, authenticate_user, decode_token
)
from mqtt_client import mqtt_client

# --- SCHEMA ---
class DeviceConnectRequest(BaseModel):
    device_id: str
    broker_ip: Optional[str] = None
    name: Optional[str] = None

Base.metadata.create_all(bind=engine)

# --- WEBSOCKET ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, device_id: str):
        await websocket.accept()
        if device_id not in self.active_connections:
            self.active_connections[device_id] = set()
        self.active_connections[device_id].add(websocket)
        print(f"[WebSocket] Client connected for device {device_id}")
    
    def disconnect(self, websocket: WebSocket, device_id: str):
        if device_id in self.active_connections:
            self.active_connections[device_id].discard(websocket)
    
    async def broadcast_to_device(self, device_id: str, message: dict):
        if device_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[device_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.add(connection)
            for conn in disconnected:
                self.active_connections[device_id].discard(conn)

manager = ConnectionManager()
app_loop = None

# --- MQTT HANDLER ---
def handle_mqtt_message(device_id: str, message_type: str, payload: dict):
    global app_loop
    if app_loop and app_loop.is_running():
        asyncio.run_coroutine_threadsafe(
            process_mqtt_message(device_id, message_type, payload), 
            app_loop
        )

async def process_mqtt_message(device_id: str, message_type: str, payload: dict):
    db = next(get_db())
    try:
        device = db.query(Device).filter(Device.device_id == device_id).first()
        if not device:
            device = Device(device_id=device_id, name=f"Jetson {device_id}")
            db.add(device)
            db.commit()
            db.refresh(device)
        
        if message_type == "status":
            device.is_online = payload.get("status") == "online"
            device.camera_resolution = payload.get("camera_resolution", "1280x720")
            device.last_seen = datetime.utcnow()
            db.commit()
        
        elif message_type == "events" or message_type == "person_detected":
            bbox = payload.get("bbox", {})
            if "x1" in bbox:
                x, y, w, h = bbox["x1"], bbox["y1"], bbox["x2"]-bbox["x1"], bbox["y2"]-bbox["y1"]
            else:
                x, y, w, h = bbox.get("x"), bbox.get("y"), bbox.get("w"), bbox.get("h")

            event = Event(
                device_id=device.id,
                person_id=payload.get("person_id", 0),
                gender=payload.get("gender", "Unknown"),
                bbox_x=x, bbox_y=y, bbox_w=w, bbox_h=h
            )
            db.add(event)
            db.commit()
            message_type = "events" # Normalize for frontend
        
        elif message_type == "statistics":
            stat = Statistics(
                device_id=device.id,
                total_males=payload.get("total_males", 0),
                total_females=payload.get("total_females", 0),
                active_people=payload.get("active_people", 0),
                fps=payload.get("fps", 0.0)
            )
            db.add(stat)
            db.commit()
        
        await manager.broadcast_to_device(device_id, {
            "type": message_type,
            "data": payload,
            "timestamp": datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        print(f"[MQTT] Processing Error: {e}")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    global app_loop
    app_loop = asyncio.get_running_loop()
    print("[App] Starting EdgeSight Analytics Backend")
    mqtt_client.set_callback(handle_mqtt_message)
    mqtt_client.connect()
    yield
    print("[App] Shutting down")
    mqtt_client.disconnect()

app = FastAPI(title="EdgeSight Analytics API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============== API ROUTES ==============

@app.post("/api/auth/register", response_model=Token)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username already registered")
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        preferred_language=user_data.preferred_language
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return Token(access_token=create_access_token(data={"sub": user.username}), token_type="bearer", user=UserResponse.model_validate(user))

@app.post("/api/auth/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return Token(access_token=create_access_token(data={"sub": user.username}), token_type="bearer", user=UserResponse.model_validate(user))

@app.get("/api/auth/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@app.post("/api/devices/connect", response_model=DeviceResponse)
async def connect_device(
    device_data: DeviceConnectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if device_data.broker_ip:
        mqtt_client.change_broker(device_data.broker_ip)
    
    device = db.query(Device).filter(Device.device_id == device_data.device_id).first()
    if device:
        if device.owner_id is None or device.owner_id == current_user.id:
            device.owner_id = current_user.id
            if device_data.name: device.name = device_data.name
            db.commit()
    else:
        device = Device(device_id=device_data.device_id, owner_id=current_user.id, name=device_data.name or f"Jetson {device_data.device_id}")
        db.add(device)
        db.commit()
        db.refresh(device)
    
    mqtt_client.subscribe(device_data.device_id)
    return device

@app.get("/api/devices", response_model=List[DeviceResponse])
async def get_devices(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Device).filter(Device.owner_id == current_user.id).all()

@app.get("/api/statistics/{device_id}/current")
async def get_current_statistics(device_id: str, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device: raise HTTPException(status_code=404)
    stat = db.query(Statistics).filter(Statistics.device_id == device.id).order_by(Statistics.timestamp.desc()).first()
    return {
        "total_males": stat.total_males if stat else 0,
        "total_females": stat.total_females if stat else 0,
        "active_people": stat.active_people if stat else 0,
        "fps": stat.fps if stat else 0.0,
        "is_online": device.is_online,
        "camera_resolution": device.camera_resolution
    }

# --- REAL CHART LOGIC ---
@app.get("/api/statistics/{device_id}/chart", response_model=ChartDataResponse)
async def get_chart_data(
    device_id: str,
    time_range: str = Query("minute", regex="^(minute|hour|day|month|year)$"),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        return ChartDataResponse(data=[], time_range=time_range)
    
    now = datetime.utcnow()
    
    # Define aggregation logic
    if time_range == "minute":
        # Last hour, grouped by minute
        start_time = now - timedelta(hours=1)
        interval = timedelta(minutes=1)
        fmt = "%H:%M"
    elif time_range == "hour":
        # Last 24 hours, grouped by hour
        start_time = now - timedelta(hours=24)
        interval = timedelta(hours=1)
        fmt = "%H:00"
    elif time_range == "day":
        start_time = now - timedelta(days=7)
        interval = timedelta(days=1)
        fmt = "%m/%d"
    else:
        start_time = now - timedelta(days=30)
        interval = timedelta(days=1)
        fmt = "%Y-%m-%d"
    
    events = db.query(Event).filter(
        Event.device_id == device.id,
        Event.timestamp >= start_time
    ).order_by(Event.timestamp).all()
    
    # Bucket data in Python
    buckets = {}
    curr = start_time
    # Initialize empty buckets
    while curr <= now:
        buckets[curr.strftime(fmt)] = {"males": 0, "females": 0}
        curr += interval

    # Fill buckets
    for e in events:
        label = e.timestamp.strftime(fmt)
        if label in buckets:
            if e.gender.lower() == "male":
                buckets[label]["males"] += 1
            else:
                buckets[label]["females"] += 1
    
    # Convert to list
    data_points = []
    for label, counts in buckets.items():
        data_points.append(ChartDataPoint(
            timestamp=now.isoformat(), # Placeholder
            label=label,
            males=counts["males"],
            females=counts["females"],
            total=counts["males"] + counts["females"]
        ))
        
    return ChartDataResponse(data=data_points, time_range=time_range)

@app.get("/api/events/{device_id}/recent", response_model=List[EventResponse])
async def get_recent_events(device_id: str, limit: int = 20, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device: return []
    return db.query(Event).filter(Event.device_id == device.id).order_by(Event.timestamp.desc()).limit(limit).all()

@app.post("/api/reports/{device_id}/generate")
async def generate_ai_report(device_id: str, report_request: AIReportRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Placeholder report logic preserved
    report_content = "AI Analysis: Traffic flow is optimal."
    report = AIReport(device_id=1, user_id=current_user.id, report_content=report_content, time_range_start=datetime.utcnow(), time_range_end=datetime.utcnow())
    return {"id": 1, "report_content": report_content, "created_at": datetime.utcnow().isoformat()}

@app.websocket("/ws/{device_id}")
async def websocket_endpoint(websocket: WebSocket, device_id: str):
    await manager.connect(websocket, device_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, device_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)