import sqlite3
import os
from pathlib import Path
from sqlalchemy import create_engine

# ======================================================
# 🧭 XÁC ĐỊNH ĐƯỜNG DẪN DATABASE
# ======================================================
BASE_DIR = Path(__file__).parent.parent.parent
DB_DIR = BASE_DIR / "backend" / "database"
DB_PATH = DB_DIR / "database.db"

# Tạo thư mục database nếu chưa tồn tại
DB_DIR.mkdir(parents=True, exist_ok=True)
print(f"📁 Database directory: {DB_DIR}")

# ======================================================
# ⚙️ TẠO ENGINE SQLALCHEMY (dùng cho pandas / SQLAlchemy)
# ======================================================
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

# ======================================================
# 🧱 HÀM TẠO DATABASE + BẢNG
# ======================================================
def init_db():
    """
    Tạo database và tất cả bảng cần thiết
    - Bảng user (xác thực)
    - Bảng equipment (thiết bị)
    - Bảng component (linh kiện: Inboard, Outboard)
    - Bảng sensor data (temperature, humidity, speed, sound, vibration)
    """
    
    print(f"\n{'='*70}")
    print("🚧 INITIALIZING DATABASE")
    print(f"{'='*70}")
    
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        print(f"✅ Connected to {DB_PATH}\n")
    except sqlite3.OperationalError as e:
        print(f"❌ Connection error: {e}")
        exit(1)
    
    # ======================================================
    # 1️⃣ BẢNG USER (xác thực)
    # ======================================================
    print("→ Creating 'user' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    ''')
    
    # Insert admin user
    cursor.execute(
        "INSERT OR IGNORE INTO user (username, password, role) VALUES (?, ?, ?)",
        ('admin', 'admin123', 'admin')
    )
    print("   ✅ user table created + admin user added\n")
    
    # ======================================================
    # 2️⃣ BẢNG EQUIPMENT (thiết bị)
    # ======================================================
    print("→ Creating 'equipment' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS equipment (
            equipment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_name TEXT NOT NULL UNIQUE
        )
    ''')
    print("   ✅ equipment table created\n")
    
    # ======================================================
    # 3️⃣ BẢNG COMPONENT (Inboard, Outboard, etc.)
    # ======================================================
    print("→ Creating 'component' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS component (
            component_id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id INTEGER NOT NULL,
            component_name TEXT NOT NULL,
            FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id),
            UNIQUE(equipment_id, component_name)
        )
    ''')
    print("   ✅ component table created\n")

    # ======================================================
    # 4️⃣ BẢNG TEMPERATURE
    # ======================================================
    print("→ Creating 'temperature_data' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS temperature_data (
            temp_id INTEGER PRIMARY KEY AUTOINCREMENT,
            component_id INTEGER NOT NULL,
            temperature_celsius REAL NOT NULL,
            timestamp DATETIME NOT NULL,
            FOREIGN KEY (component_id) REFERENCES component(component_id)
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_temp_component_timestamp 
        ON temperature_data(component_id, timestamp)
    ''')
    print("   ✅ temperature_data table created\n")
    
    # ======================================================
    # 5️⃣ BẢNG HUMIDITY
    # ======================================================
    print("→ Creating 'humidity_data' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS humidity_data (
            humidity_id INTEGER PRIMARY KEY AUTOINCREMENT,
            component_id INTEGER NOT NULL,
            humidity_percent REAL NOT NULL,
            timestamp DATETIME NOT NULL,
            FOREIGN KEY (component_id) REFERENCES component(component_id)
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_humidity_component_timestamp 
        ON humidity_data(component_id, timestamp)
    ''')
    print("   ✅ humidity_data table created\n")
    
    # ======================================================
    # 6️⃣ BẢNG SPEED
    # ======================================================
    print("→ Creating 'speed_data' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS speed_data (
            speed_id INTEGER PRIMARY KEY AUTOINCREMENT,
            component_id INTEGER NOT NULL,
            speed_rpm INTEGER NOT NULL,
            timestamp DATETIME NOT NULL,
            FOREIGN KEY (component_id) REFERENCES component(component_id)
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_speed_component_timestamp 
        ON speed_data(component_id, timestamp)
    ''')
    print("   ✅ speed_data table created\n")
    
    # ======================================================
    # 7️⃣ BẢNG SOUND RMS
    # ======================================================
    print("→ Creating 'sound_rms_data' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sound_rms_data (
            sound_rms_id INTEGER PRIMARY KEY AUTOINCREMENT,
            component_id INTEGER NOT NULL,
            sound_db REAL NOT NULL,
            timestamp DATETIME NOT NULL,
            FOREIGN KEY (component_id) REFERENCES component(component_id)
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_sound_component_timestamp 
        ON sound_rms_data(component_id, timestamp)
    ''')
    print("   ✅ sound_rms_data table created\n")
    
    # ======================================================
    # 8️⃣ BẢNG VIBRATION RMS (3 axes)
    # ======================================================
    print("→ Creating 'vibration_rms_data' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vibration_rms_data (
            vib_rms_id INTEGER PRIMARY KEY AUTOINCREMENT,
            component_id INTEGER NOT NULL,
            vib_x_g REAL NOT NULL,
            vib_y_g REAL NOT NULL,
            vib_z_g REAL NOT NULL,
            timestamp DATETIME NOT NULL,
            FOREIGN KEY (component_id) REFERENCES component(component_id)
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_vib_component_timestamp 
        ON vibration_rms_data(component_id, timestamp)
    ''')
    print("   ✅ vibration_rms_data table created\n")
    
    # ======================================================
    # 9️⃣ BẢNG SOUND WAVEFORM
    # ======================================================
    print("→ Creating 'sound_waveform_data' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sound_waveform_data (
            sound_wave_id INTEGER PRIMARY KEY AUTOINCREMENT,
            component_id INTEGER NOT NULL,
            measurement_session_id TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            measurement_index INTEGER,
            volts REAL NOT NULL,
            time_delta_seconds REAL NOT NULL,
            FOREIGN KEY (component_id) REFERENCES component(component_id)
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_sound_wave_component_session 
        ON sound_waveform_data(component_id, measurement_session_id)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_sound_wave_component_timestamp 
        ON sound_waveform_data(component_id, timestamp)
    ''')
    print("   ✅ sound_waveform_data table created\n")
    
    # ======================================================
    # 🔟 BẢNG VIBRATION WAVEFORM
    # ======================================================
    print("→ Creating 'vibration_waveform_data' table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vibration_waveform_data (
            vib_wave_id INTEGER PRIMARY KEY AUTOINCREMENT,
            component_id INTEGER NOT NULL,
            measurement_session_id TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            domain TEXT DEFAULT 'Time Domain',
            measurement_index INTEGER,
            vib_x_acceleration_g REAL NOT NULL,
            vib_y_acceleration_g REAL NOT NULL,
            vib_z_acceleration_g REAL NOT NULL,
            time_seconds REAL NOT NULL,
            FOREIGN KEY (component_id) REFERENCES component(component_id)
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_vib_wave_component_session 
        ON vibration_waveform_data(component_id, measurement_session_id)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_vib_wave_component_timestamp 
        ON vibration_waveform_data(component_id, timestamp)
    ''')
    print("   ✅ vibration_waveform_data table created\n")
    
    # ======================================================
    # ✅ COMMIT
    # ======================================================
    conn.commit()
    conn.close()
    
    print(f"{'='*70}")
    print("✅ DATABASE INITIALIZATION COMPLETED")
    print(f"{'='*70}\n")


# Chạy init_db khi import module này
if __name__ == "__main__":
    init_db()