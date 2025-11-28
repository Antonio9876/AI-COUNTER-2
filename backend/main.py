import json
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Set
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from database import engine, get_db, Base
from models import User, Device, Statistics, Event, AIReport
from schemas import (
    UserCreate, UserLogin, UserResponse, Token,
    DeviceCreate, DeviceConnect, DeviceResponse,
    StatisticsData, StatisticsResponse,
    EventData, EventResponse,
    ChartDataPoint, ChartDataResponse,
    AIReportRequest, AIReportResponse
)
from auth import (
    get_password_hash, create_access_token, 
    get_current_user, authenticate_user, decode_token
)
from mqtt_client import mqtt_client

# Create database tables
Base.metadata.create_all(bind=engine)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, device_id: str):
        await websocket.accept()
        if device_id not in self.active_connections:
            self.active_connections[device_id] = set()
        self.active_connections[device_id].add(websocket)
    
    def disconnect(self, websocket: WebSocket, device_id: str):
        if device_id in self.active_connections:
            self.active_connections[device_id].discard(websocket)
    
    async def broadcast_to_device(self, device_id: str, message: dict):
        if device_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[device_id]:
                try:
                    await connection.send_json(message)
                except:
                    disconnected.add(connection)
            for conn in disconnected:
                self.active_connections[device_id].discard(conn)

manager = ConnectionManager()

# MQTT message handler
def handle_mqtt_message(device_id: str, message_type: str, payload: dict):
    asyncio.create_task(process_mqtt_message(device_id, message_type, payload))

async def process_mqtt_message(device_id: str, message_type: str, payload: dict):
    db = next(get_db())
    try:
        device = db.query(Device).filter(Device.device_id == device_id).first()
        if not device:
            return
        
        if message_type == "status":
            device.is_online = payload.get("status") == "online"
            device.camera_resolution = payload.get("camera_resolution", "1280x720")
            device.last_seen = datetime.utcnow()
            db.commit()
        
        elif message_type == "statistics":
            stat = Statistics(
                device_id=device.id,
                total_males=payload.get("total_males", 0),
                total_females=payload.get("total_females", 0),
                active_people=payload.get("active_people", 0),
                fps=payload.get("fps", 0.0),
                minute_males=payload.get("minute_males", 0),
                minute_females=payload.get("minute_females", 0)
            )
            db.add(stat)
            db.commit()
        
        elif message_type == "events":
            event = Event(
                device_id=device.id,
                person_id=payload.get("person_id", 0),
                gender=payload.get("gender", "Unknown"),
                bbox_x=payload.get("bbox", {}).get("x"),
                bbox_y=payload.get("bbox", {}).get("y"),
                bbox_w=payload.get("bbox", {}).get("w"),
                bbox_h=payload.get("bbox", {}).get("h")
            )
            db.add(event)
            db.commit()
        
        # Broadcast to WebSocket clients
        await manager.broadcast_to_device(device_id, {
            "type": message_type,
            "data": payload,
            "timestamp": datetime.utcnow().isoformat()
        })
    except Exception as e:
        print(f"Error processing MQTT message: {e}")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    mqtt_client.set_callback(handle_mqtt_message)
    mqtt_client.connect()
    yield
    # Shutdown
    mqtt_client.disconnect()

app = FastAPI(
    title="EdgeSight Analytics API",
    description="Backend API for EdgeSight pedestrian analytics system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============== AUTH ROUTES ==============

@app.post("/api/auth/register", response_model=Token)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if username exists
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Check if email exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password,
        preferred_language=user_data.preferred_language
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create token
    access_token = create_access_token(data={"sub": user.username})
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )

@app.post("/api/auth/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token = create_access_token(data={"sub": user.username})
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )

@app.get("/api/auth/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@app.put("/api/auth/language")
async def update_language(
    language: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if language not in ["en", "hr", "de"]:
        raise HTTPException(status_code=400, detail="Invalid language")
    current_user.preferred_language = language
    db.commit()
    return {"message": "Language updated", "language": language}

# ============== DEVICE ROUTES ==============

@app.post("/api/devices/connect", response_model=DeviceResponse)
async def connect_device(
    device_data: DeviceConnect,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if device exists
    device = db.query(Device).filter(Device.device_id == device_data.device_id).first()
    
    if device:
        # Update owner if not set or same user
        if device.owner_id is None or device.owner_id == current_user.id:
            device.owner_id = current_user.id
            db.commit()
        elif device.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Device belongs to another user")
    else:
        # Create new device
        device = Device(
            device_id=device_data.device_id,
            owner_id=current_user.id
        )
        db.add(device)
        db.commit()
        db.refresh(device)
    
    # Subscribe to MQTT topic for this device
    mqtt_client.subscribe(device_data.device_id)
    
    return device

@app.get("/api/devices", response_model=List[DeviceResponse])
async def get_devices(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    devices = db.query(Device).filter(Device.owner_id == current_user.id).all()
    return devices

@app.get("/api/devices/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == device_id,
        Device.owner_id == current_user.id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    return device

# ============== STATISTICS ROUTES ==============

@app.get("/api/statistics/{device_id}/current")
async def get_current_statistics(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == device_id,
        Device.owner_id == current_user.id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Get latest statistics
    stat = db.query(Statistics).filter(
        Statistics.device_id == device.id
    ).order_by(Statistics.timestamp.desc()).first()
    
    if not stat:
        return {
            "total_males": 0,
            "total_females": 0,
            "active_people": 0,
            "fps": 0.0,
            "is_online": device.is_online,
            "camera_resolution": device.camera_resolution
        }
    
    return {
        "total_males": stat.total_males,
        "total_females": stat.total_females,
        "active_people": stat.active_people,
        "fps": stat.fps,
        "is_online": device.is_online,
        "camera_resolution": device.camera_resolution
    }

@app.get("/api/statistics/{device_id}/chart", response_model=ChartDataResponse)
async def get_chart_data(
    device_id: str,
    time_range: str = Query("minute", regex="^(minute|hour|day|month|year)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == device_id,
        Device.owner_id == current_user.id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    now = datetime.utcnow()
    
    # Determine time range and grouping
    if time_range == "minute":
        start_time = now - timedelta(minutes=60)
        interval = timedelta(minutes=1)
        label_format = "%H:%M"
    elif time_range == "hour":
        start_time = now - timedelta(hours=24)
        interval = timedelta(hours=1)
        label_format = "%H:00"
    elif time_range == "day":
        start_time = now - timedelta(days=30)
        interval = timedelta(days=1)
        label_format = "%m/%d"
    elif time_range == "month":
        start_time = now - timedelta(days=365)
        interval = timedelta(days=30)
        label_format = "%b"
    else:  # year
        start_time = now - timedelta(days=365*5)
        interval = timedelta(days=365)
        label_format = "%Y"
    
    # Get events within time range grouped by interval
    events = db.query(Event).filter(
        Event.device_id == device.id,
        Event.timestamp >= start_time
    ).order_by(Event.timestamp).all()
    
    # Group events by time bucket
    data_points = []
    current_time = start_time
    
    while current_time < now:
        bucket_end = current_time + interval
        bucket_events = [e for e in events if current_time <= e.timestamp < bucket_end]
        
        males = sum(1 for e in bucket_events if e.gender.lower() == "male")
        females = sum(1 for e in bucket_events if e.gender.lower() == "female")
        
        data_points.append(ChartDataPoint(
            timestamp=current_time.isoformat(),
            label=current_time.strftime(label_format),
            males=males,
            females=females,
            total=males + females
        ))
        
        current_time = bucket_end
    
    return ChartDataResponse(data=data_points, time_range=time_range)

# ============== EVENTS ROUTES ==============

@app.get("/api/events/{device_id}/recent", response_model=List[EventResponse])
async def get_recent_events(
    device_id: str,
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == device_id,
        Device.owner_id == current_user.id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    events = db.query(Event).filter(
        Event.device_id == device.id
    ).order_by(Event.timestamp.desc()).limit(limit).all()
    
    return events

# ============== AI REPORT ROUTES ==============

@app.post("/api/reports/{device_id}/generate")
async def generate_ai_report(
    device_id: str,
    report_request: AIReportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == device_id,
        Device.owner_id == current_user.id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    now = datetime.utcnow()
    
    # Determine time range
    if report_request.time_range == "hour":
        start_time = now - timedelta(hours=1)
    elif report_request.time_range == "day":
        start_time = now - timedelta(days=1)
    elif report_request.time_range == "week":
        start_time = now - timedelta(weeks=1)
    else:  # month
        start_time = now - timedelta(days=30)
    
    # Get statistics for the period
    events = db.query(Event).filter(
        Event.device_id == device.id,
        Event.timestamp >= start_time
    ).all()
    
    stats = db.query(Statistics).filter(
        Statistics.device_id == device.id,
        Statistics.timestamp >= start_time
    ).order_by(Statistics.timestamp.desc()).all()
    
    # Calculate metrics
    total_males = sum(1 for e in events if e.gender.lower() == "male")
    total_females = sum(1 for e in events if e.gender.lower() == "female")
    total_people = len(events)
    avg_fps = sum(s.fps for s in stats) / len(stats) if stats else 0
    
    # Find peak times
    hourly_counts = {}
    for event in events:
        hour = event.timestamp.strftime("%H:00")
        hourly_counts[hour] = hourly_counts.get(hour, 0) + 1
    
    peak_hour = max(hourly_counts, key=hourly_counts.get) if hourly_counts else "N/A"
    peak_count = hourly_counts.get(peak_hour, 0)
    
    # Generate AI-style analysis report
    male_pct = (total_males / total_people * 100) if total_people > 0 else 0
    female_pct = (total_females / total_people * 100) if total_people > 0 else 0
    
    report_content = f"""Pedestrian Traffic Analysis Summary ({start_time.strftime('%m/%d %H:%M')} - {now.strftime('%m/%d %H:%M')})

This analysis covers pedestrian traffic monitored by an NVIDIA Jetson Edge AI device over the selected time period.

**Peak Traffic Times:**
The peak pedestrian activity was observed at {peak_hour}, recording a total of {peak_count} individuals. The periods outside peak hours show varying levels of activity.

**Gender Distribution Trends:**
The overall gender distribution shows {male_pct:.1f}% male ({total_males} individuals) and {female_pct:.1f}% female ({total_females} individuals). The gender split remains relatively {"balanced" if abs(male_pct - 50) < 15 else "skewed"} across the observed data points.

**Key Metrics:**
- Total unique individuals detected: {total_people}
- Average system FPS: {avg_fps:.1f}
- Peak hour traffic: {peak_count} people at {peak_hour}

**Anomalies:**
{"A significant variation in pedestrian traffic was detected, suggesting possible events or irregular patterns." if peak_count > total_people * 0.3 else "Traffic patterns appear consistent with normal distribution across the time period."}

**Strategic Recommendation:**
{"Consider flexible staffing or resource allocation during peak times to optimize operations." if peak_count > 20 else "Traffic levels are moderate. Standard resource allocation should be sufficient."} {"The balanced gender distribution suggests universal appeal and accessibility." if abs(male_pct - 50) < 15 else f"The {'male' if male_pct > 50 else 'female'}-skewed distribution may warrant targeted engagement strategies."}"""
    
    # Save report
    report = AIReport(
        device_id=device.id,
        user_id=current_user.id,
        report_content=report_content,
        time_range_start=start_time,
        time_range_end=now
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    
    return {
        "id": report.id,
        "report_content": report_content,
        "time_range_start": start_time.isoformat(),
        "time_range_end": now.isoformat(),
        "created_at": report.created_at.isoformat()
    }

# ============== SIMULATION ROUTES ==============

@app.post("/api/simulation/{device_id}/start")
async def start_simulation(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == device_id,
        Device.owner_id == current_user.id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    device.is_online = True
    db.commit()
    
    return {"message": "Simulation started", "device_id": device_id}

@app.post("/api/simulation/{device_id}/stop")
async def stop_simulation(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == device_id,
        Device.owner_id == current_user.id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    device.is_online = False
    db.commit()
    
    return {"message": "Simulation stopped", "device_id": device_id}

@app.post("/api/simulation/{device_id}/event")
async def simulate_event(
    device_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    import random
    
    device = db.query(Device).filter(
        Device.device_id == device_id,
        Device.owner_id == current_user.id
    ).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Generate random event
    gender = random.choice(["Male", "Female"])
    person_id = random.randint(1000, 9999)
    
    event = Event(
        device_id=device.id,
        person_id=person_id,
        gender=gender,
        bbox_x=random.randint(100, 1000),
        bbox_y=random.randint(100, 600),
        bbox_w=random.randint(50, 150),
        bbox_h=random.randint(100, 300)
    )
    db.add(event)
    
    # Update statistics
    total_events = db.query(Event).filter(Event.device_id == device.id).count()
    males = db.query(Event).filter(Event.device_id == device.id, Event.gender == "Male").count()
    females = db.query(Event).filter(Event.device_id == device.id, Event.gender == "Female").count()
    
    stat = Statistics(
        device_id=device.id,
        total_males=males,
        total_females=females,
        active_people=random.randint(0, 5),
        fps=random.uniform(12.0, 20.0)
    )
    db.add(stat)
    db.commit()
    
    # Broadcast via WebSocket
    await manager.broadcast_to_device(device_id, {
        "type": "event",
        "data": {
            "person_id": person_id,
            "gender": gender,
            "timestamp": datetime.utcnow().isoformat()
        }
    })
    
    await manager.broadcast_to_device(device_id, {
        "type": "statistics",
        "data": {
            "total_males": males,
            "total_females": females,
            "active_people": stat.active_people,
            "fps": round(stat.fps, 1)
        }
    })
    
    return {
        "event": {"person_id": person_id, "gender": gender},
        "statistics": {
            "total_males": males,
            "total_females": females,
            "total": total_events
        }
    }

# ============== WEBSOCKET ROUTE ==============

@app.websocket("/ws/{device_id}")
async def websocket_endpoint(websocket: WebSocket, device_id: str):
    # Verify token from query params
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001)
        return
    
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=4001)
        return
    
    await manager.connect(websocket, device_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            # Handle ping/pong or other messages
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(websocket, device_id)

# Health check
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
