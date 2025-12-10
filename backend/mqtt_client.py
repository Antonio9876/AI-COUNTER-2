import json
import asyncio
from datetime import datetime
from typing import Callable, Optional, Dict
import paho.mqtt.client as mqtt

from config import MQTT_BROKER, MQTT_PORT

class MQTTClientManager:
    """
    Manages multiple MQTT client connections - one per broker.
    Allows connecting to different Jetson devices on different networks.
    """
    def __init__(self):
        self.clients: Dict[str, mqtt.Client] = {}  # broker_key -> client
        self.connected_brokers: Dict[str, bool] = {}
        self.device_to_broker: Dict[str, str] = {}  # device_id -> broker_key
        self.on_message_callback: Optional[Callable] = None
        print("[MQTT Manager] Initialized multi-broker manager")

    def _get_broker_key(self, broker_ip: str, port: int) -> str:
        """Generate unique key for broker"""
        return f"{broker_ip}:{port}"

    def _create_client(self, broker_ip: str, port: int, device_id: str) -> mqtt.Client:
        """Create a new MQTT client for a specific broker"""
        broker_key = self._get_broker_key(broker_ip, port)
        client_id = f"edgesight-{device_id}-{broker_key}"
        
        client = mqtt.Client(client_id=client_id, clean_session=True)
        
        # Set callbacks with closure to capture broker info
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                self.connected_brokers[broker_key] = True
                print(f"[MQTT] ✓ Connected to broker {broker_key}")
                
                # Subscribe to all devices using this broker
                for dev_id, broker in self.device_to_broker.items():
                    if broker == broker_key:
                        topic = f"people-counter/{dev_id}/#"
                        client.subscribe(topic)
                        print(f"[MQTT] ✓ Subscribed to {topic}")
            else:
                self.connected_brokers[broker_key] = False
                print(f"[MQTT] ✗ Connection failed to {broker_key} with code {rc}")

        def on_disconnect(client, userdata, rc):
            self.connected_brokers[broker_key] = False
            if rc != 0:
                print(f"[MQTT] ✗ Unexpected disconnection from {broker_key} (rc={rc})")

        def on_message(client, userdata, msg):
            try:
                topic = msg.topic
                payload = json.loads(msg.payload.decode())
                
                print(f"[MQTT] 📩 [{broker_key}] {topic}")
                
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
                print(f"[MQTT] ✗ Error processing message from {broker_key}: {e}")
                import traceback
                traceback.print_exc()

        client.on_connect = on_connect
        client.on_disconnect = on_disconnect
        client.on_message = on_message
        
        return client

    def connect_device(self, device_id: str, broker_ip: str, port: int = 1883) -> bool:
        """
        Connect to a device's MQTT broker and subscribe to its topics.
        Creates a new client if this broker hasn't been connected before.
        """
        broker_key = self._get_broker_key(broker_ip, port)
        
        # Track which broker this device uses
        self.device_to_broker[device_id] = broker_key
        
        # Check if we already have a client for this broker
        if broker_key in self.clients:
            # Reuse existing connection
            client = self.clients[broker_key]
            if self.connected_brokers.get(broker_key, False):
                # Already connected, just subscribe to new topic
                topic = f"people-counter/{device_id}/#"
                client.subscribe(topic)
                print(f"[MQTT] ✓ Subscribed to {topic} on existing connection {broker_key}")
                return True
            else:
                # Client exists but disconnected, will auto-subscribe on reconnect
                print(f"[MQTT] ⏳ Device {device_id} queued for {broker_key} (reconnecting...)")
                return True
        
        # Create new client for this broker
        print(f"[MQTT] 🔌 Creating new connection to broker {broker_key} for device {device_id}")
        client = self._create_client(broker_ip, port, device_id)
        self.clients[broker_key] = client
        
        try:
            client.connect(broker_ip, port, keepalive=60)
            client.loop_start()
            print(f"[MQTT] Connecting to {broker_key}...")
            return True
        except Exception as e:
            print(f"[MQTT] ✗ Connection error to {broker_key}: {e}")
            import traceback
            traceback.print_exc()
            return False

    def disconnect_device(self, device_id: str):
        """Unsubscribe from a device's topics"""
        if device_id not in self.device_to_broker:
            return
        
        broker_key = self.device_to_broker[device_id]
        if broker_key in self.clients:
            topic = f"people-counter/{device_id}/#"
            self.clients[broker_key].unsubscribe(topic)
            print(f"[MQTT] Unsubscribed from {topic}")
        
        # Remove device tracking
        del self.device_to_broker[device_id]

    def disconnect_all(self):
        """Disconnect all MQTT clients"""
        for broker_key, client in self.clients.items():
            client.loop_stop()
            client.disconnect()
            print(f"[MQTT] Disconnected from {broker_key}")
        
        self.clients.clear()
        self.connected_brokers.clear()
        self.device_to_broker.clear()

    def set_callback(self, callback: Callable):
        """Set the message callback handler"""
        self.on_message_callback = callback
        print("[MQTT Manager] ✓ Callback handler set")

    def get_status(self) -> dict:
        """Get connection status for all brokers"""
        return {
            "brokers": list(self.clients.keys()),
            "connected": {k: v for k, v in self.connected_brokers.items()},
            "devices": {k: v for k, v in self.device_to_broker.items()}
        }

# Global MQTT manager instance
mqtt_manager = MQTTClientManager()
