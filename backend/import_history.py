import sqlite3
import os
from datetime import datetime

# --- CONFIGURATION ---
OLD_DB = "analytics.db"
NEW_DB = "edgesight.db"

def migrate():
    if not os.path.exists(OLD_DB):
        print(f"❌ Error: Could not find {OLD_DB}. Please put it in the backend folder.")
        return
    
    if not os.path.exists(NEW_DB):
        print(f"❌ Error: Could not find {NEW_DB}. Please run the backend at least once to create it.")
        return

    print(f"🔄 Opening databases...")
    old_conn = sqlite3.connect(OLD_DB)
    new_conn = sqlite3.connect(NEW_DB)
    
    old_cursor = old_conn.cursor()
    new_cursor = new_conn.cursor()

    # 1. MIGRATE DEVICES
    # Find all unique device IDs in the old data
    print("🔍 Scanning for devices in old database...")
    old_cursor.execute("SELECT DISTINCT device_id FROM stats UNION SELECT DISTINCT device_id FROM detections")
    devices = old_cursor.fetchall()
    
    # We need a user to own these devices. We'll pick the first user found.
    new_cursor.execute("SELECT id FROM users LIMIT 1")
    user_res = new_cursor.fetchone()
    if not user_res:
        print("❌ No users found in new DB. Please Register a user on the website first!")
        return
    owner_id = user_res[0]

    device_map = {} # Maps string 'jetson-01' -> integer ID 1

    for row in devices:
        dev_str = row[0]
        if not dev_str: continue
        
        # Check if device exists in new DB, if not create it
        new_cursor.execute("SELECT id FROM devices WHERE device_id = ?", (dev_str,))
        existing = new_cursor.fetchone()
        
        if existing:
            device_map[dev_str] = existing[0]
            print(f"   ✓ Device '{dev_str}' already exists (ID: {existing[0]})")
        else:
            print(f"   ➕ Importing device: {dev_str}")
            new_cursor.execute(
                "INSERT INTO devices (device_id, name, owner_id, is_online, camera_resolution, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (dev_str, f"Imported {dev_str}", owner_id, False, "1280x720", datetime.utcnow())
            )
            device_map[dev_str] = new_cursor.lastrowid
            
    # 2. MIGRATE STATISTICS
    print("\n📊 Migrating Statistics...")
    old_cursor.execute("SELECT timestamp, device_id, total_males, total_females, active_people, fps FROM stats")
    stats_rows = old_cursor.fetchall()
    
    count = 0
    for row in stats_rows:
        ts, dev_str, males, females, active, fps = row
        if dev_str in device_map:
            # Check for duplicates based on timestamp/device to avoid double importing
            new_cursor.execute(
                "SELECT id FROM statistics WHERE device_id=? AND timestamp=?", 
                (device_map[dev_str], ts)
            )
            if not new_cursor.fetchone():
                new_cursor.execute(
                    "INSERT INTO statistics (device_id, timestamp, total_males, total_females, active_people, fps) VALUES (?, ?, ?, ?, ?, ?)",
                    (device_map[dev_str], ts, males, females, active, fps)
                )
                count += 1
    print(f"   ✅ Imported {count} statistic records.")

    # 3. MIGRATE EVENTS (Detections)
    print("\n📸 Migrating Detection Events...")
    old_cursor.execute("SELECT timestamp, device_id, person_id, gender, age_group FROM detections")
    det_rows = old_cursor.fetchall()
    
    count = 0
    for row in det_rows:
        ts, dev_str, pid, gender, age = row
        if dev_str in device_map:
             # Check duplicates
            new_cursor.execute(
                "SELECT id FROM events WHERE device_id=? AND timestamp=? AND person_id=?", 
                (device_map[dev_str], ts, pid)
            )
            if not new_cursor.fetchone():
                # Note: Old DB didn't have bbox, so we set 0s
                new_cursor.execute(
                    "INSERT INTO events (device_id, person_id, gender, timestamp, bbox_x, bbox_y, bbox_w, bbox_h) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (device_map[dev_str], pid, gender, ts, 0, 0, 0, 0)
                )
                count += 1
    print(f"   ✅ Imported {count} events.")

    new_conn.commit()
    old_conn.close()
    new_conn.close()
    print("\n✨ Migration Complete! Restart the backend to see historical data.")

if __name__ == "__main__":
    migrate()