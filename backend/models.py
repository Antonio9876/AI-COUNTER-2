from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    preferred_language = Column(String(5), default="en")
    
    devices = relationship("Device", back_populates="owner")

class Device(Base):
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    is_online = Column(Boolean, default=False)
    camera_resolution = Column(String(20), default="1280x720")
    last_seen = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", back_populates="devices")
    statistics = relationship("Statistics", back_populates="device")
    events = relationship("Event", back_populates="device")

class Statistics(Base):
    __tablename__ = "statistics"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    total_males = Column(Integer, default=0)
    total_females = Column(Integer, default=0)
    active_people = Column(Integer, default=0)
    fps = Column(Float, default=0.0)
    
    # Granular counts for different time periods
    minute_males = Column(Integer, default=0)
    minute_females = Column(Integer, default=0)
    
    device = relationship("Device", back_populates="statistics")

class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"))
    person_id = Column(Integer)
    gender = Column(String(10))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    bbox_x = Column(Integer, nullable=True)
    bbox_y = Column(Integer, nullable=True)
    bbox_w = Column(Integer, nullable=True)
    bbox_h = Column(Integer, nullable=True)
    
    device = relationship("Device", back_populates="events")

class AIReport(Base):
    __tablename__ = "ai_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    report_content = Column(Text)
    time_range_start = Column(DateTime)
    time_range_end = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
