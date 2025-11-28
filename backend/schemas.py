from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# User schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    preferred_language: Optional[str] = "en"

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    preferred_language: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Device schemas
class DeviceCreate(BaseModel):
    device_id: str
    name: Optional[str] = None

class DeviceConnect(BaseModel):
    device_id: str

class DeviceResponse(BaseModel):
    id: int
    device_id: str
    name: Optional[str]
    is_online: bool
    camera_resolution: str
    last_seen: Optional[datetime]
    
    class Config:
        from_attributes = True

# Statistics schemas
class StatisticsData(BaseModel):
    total_males: int
    total_females: int
    active_people: int
    fps: float
    timestamp: Optional[datetime] = None

class StatisticsResponse(BaseModel):
    id: int
    device_id: int
    timestamp: datetime
    total_males: int
    total_females: int
    active_people: int
    fps: float
    minute_males: int
    minute_females: int
    
    class Config:
        from_attributes = True

# Event schemas
class EventData(BaseModel):
    person_id: int
    gender: str
    bbox: Optional[dict] = None

class EventResponse(BaseModel):
    id: int
    person_id: int
    gender: str
    timestamp: datetime
    
    class Config:
        from_attributes = True

# Chart data schemas
class ChartDataPoint(BaseModel):
    timestamp: str
    label: str
    males: int
    females: int
    total: int

class ChartDataResponse(BaseModel):
    data: List[ChartDataPoint]
    time_range: str

# AI Report schemas
class AIReportRequest(BaseModel):
    time_range: str  # "hour", "day", "week", "month"
    
class AIReportResponse(BaseModel):
    id: int
    report_content: str
    time_range_start: datetime
    time_range_end: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

# WebSocket message schemas
class WSMessage(BaseModel):
    type: str
    data: dict
