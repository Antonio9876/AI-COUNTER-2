import os
from dotenv import load_dotenv

load_dotenv()

# Security - Use environment variables in production
SECRET_KEY = os.getenv("SECRET_KEY", "edgesight-super-secret-key-change-in-production-2024")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./edgesight.db")

# MQTT Configuration
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_WS_PORT = int(os.getenv("MQTT_WS_PORT", "9001"))

# AI Analysis API (optional - for AI report generation)
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_API_URL = os.getenv("AI_API_URL", "")
