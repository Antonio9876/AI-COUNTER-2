# File: backend_api.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import json

app = FastAPI()

# ---------------------------------------------------------
# 🔑 THE KEY: ABSOLUTE PATH TO YOUR WORKING DATABASE
# ---------------------------------------------------------
# We point directly to the file inside your JETSON-test-server folder
DB_PATH = "/Users/antoniolevanic/Desktop/JETSON-test-server/analytics.db"

# Allow your frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db_connection():
    # Connect to the file on your Desktop
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row # Allows accessing columns by name
    return conn

@app.get("/api/status")
def get_status():
    """Returns the latest statistics (Males, Females, FPS)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get the single most recent stats entry
    cursor.execute("SELECT * FROM stats ORDER BY id DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return {"error": "No data found"}

@app.get("/api/history")
def get_history():
    """Returns the last 10 people detected"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT timestamp, gender, age_group, device_id FROM detections ORDER BY id DESC LIMIT 10")
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

# TO RUN THIS:
# 1. pip install fastapi uvicorn
# 2. uvicorn backend_api:app --reload