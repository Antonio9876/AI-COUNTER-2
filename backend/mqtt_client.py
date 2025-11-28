import json
import threading
from datetime import datetime
from typing import Callable, Optional
import paho.mqtt.client as mqtt
from config import MQTT_BROKER, MQTT_PORT

class MQTTClient:
    def __init__(self):
        self.client = mqtt.Client()
        self.connected = False
        self.on_message_callback: Optional[Callable] = None
        self.subscribed_topics = set()
        
        # Set callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
    
    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.connected = True
            print(f"[MQTT] Connected to broker at {MQTT_BROKER}:{MQTT_PORT}")
            # Resubscribe to all topics on reconnect
            for topic in self.subscribed_topics:
                self.client.subscribe(topic)
        else:
            print(f"[MQTT] Connection failed with code {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        self.connected = False
        print(f"[MQTT] Disconnected from broker (rc={rc})")
    
    def _on_message(self, client, userdata, msg):
        try:
            topic = msg.topic
            payload = json.loads(msg.payload.decode())
            
            # Extract device_id from topic
            # Topic format: people-counter/{device_id}/...
            parts = topic.split("/")
            if len(parts) >= 2:
                device_id = parts[1]
                message_type = parts[2] if len(parts) > 2 else "unknown"
                
                if self.on_message_callback:
                    self.on_message_callback(device_id, message_type, payload)
        except json.JSONDecodeError as e:
            print(f"[MQTT] JSON decode error: {e}")
        except Exception as e:
            print(f"[MQTT] Error processing message: {e}")
    
    def connect(self):
        try:
            self.client.connect(MQTT_BROKER, MQTT_PORT, 60)
            self.client.loop_start()
            return True
        except Exception as e:
            print(f"[MQTT] Connection error: {e}")
            return False
    
    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()
    
    def subscribe(self, device_id: str):
        topic = f"people-counter/{device_id}/#"
        self.subscribed_topics.add(topic)
        if self.connected:
            self.client.subscribe(topic)
            print(f"[MQTT] Subscribed to {topic}")
    
    def unsubscribe(self, device_id: str):
        topic = f"people-counter/{device_id}/#"
        self.subscribed_topics.discard(topic)
        if self.connected:
            self.client.unsubscribe(topic)
    
    def set_callback(self, callback: Callable):
        self.on_message_callback = callback

# Global MQTT client instance
mqtt_client = MQTTClient()
