import json
import threading
from datetime import datetime
from typing import Callable, Optional
import paho.mqtt.client as mqtt
from config import MQTT_BROKER, MQTT_PORT

class MQTTClient:
    """
    MQTT Client for receiving real-time data from Jetson Orin device.
    """
    
    def __init__(self):
        self.client = mqtt.Client(client_id="edgesight-backend", clean_session=True)
        self.connected = False
        self.on_message_callback: Optional[Callable] = None
        self.subscribed_topics = set()
        self.current_broker = MQTT_BROKER
        self.current_port = MQTT_PORT
        
        # Set callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        
        print(f"[MQTT] Initialized client for default broker {self.current_broker}:{self.current_port}")
    
    def _on_connect(self, client, userdata, flags, rc):
        """Callback when connection is established"""
        if rc == 0:
            self.connected = True
            print(f"[MQTT] ✓ Connected to broker at {self.current_broker}:{self.current_port}")
            
            # Resubscribe to all topics on reconnect
            for topic in self.subscribed_topics:
                self.client.subscribe(topic)
                print(f"[MQTT] ✓ Resubscribed to {topic}")
        else:
            self.connected = False
            print(f"[MQTT] ✗ Connection failed with code {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        """Callback when disconnection occurs"""
        self.connected = False
        if rc != 0:
            print(f"[MQTT] ✗ Unexpected disconnection (rc={rc}). Attempting to reconnect...")
    
    def _on_message(self, client, userdata, msg):
        try:
            topic = msg.topic
            payload = json.loads(msg.payload.decode())
            
            parts = topic.split("/")
            
            if len(parts) < 3 or parts[0] != "people-counter":
                return
            
            device_id = parts[1]
            message_type = parts[2]
            
            if len(parts) == 4 and parts[3] == "final":
                message_type = "statistics_final"
            
            if self.on_message_callback:
                self.on_message_callback(device_id, message_type, payload)
                
        except Exception as e:
            print(f"[MQTT] ✗ Error processing message: {e}")
    
    def connect(self):
        """Connect to MQTT broker"""
        try:
            self.client.connect(self.current_broker, self.current_port, keepalive=60)
            self.client.loop_start()
            print(f"[MQTT] Connecting to {self.current_broker}:{self.current_port}...")
            return True
        except Exception as e:
            print(f"[MQTT] ✗ Connection error: {e}")
            return False
            
    def change_broker(self, new_ip: str, new_port: int = 1883):
        """
        Disconnects from current broker and connects to a new one.
        """
        print(f"[MQTT] 🔄 Switching broker from {self.current_broker} to {new_ip}...")
        
        self.client.loop_stop()
        self.client.disconnect()
        
        self.current_broker = new_ip
        self.current_port = new_port
        
        return self.connect()
    
    def disconnect(self):
        """Disconnect from MQTT broker"""
        self.client.loop_stop()
        self.client.disconnect()
        print("[MQTT] Disconnected from broker")
    
    def subscribe(self, device_id: str):
        topic = f"people-counter/{device_id}/#"
        self.subscribed_topics.add(topic)
        
        if self.connected:
            self.client.subscribe(topic)
            print(f"[MQTT] ✓ Subscribed to {topic}")
    
    def unsubscribe(self, device_id: str):
        topic = f"people-counter/{device_id}/#"
        self.subscribed_topics.discard(topic)
        
        if self.connected:
            self.client.unsubscribe(topic)
    
    def set_callback(self, callback: Callable):
        self.on_message_callback = callback

# Global MQTT client instance
mqtt_client = MQTTClient()