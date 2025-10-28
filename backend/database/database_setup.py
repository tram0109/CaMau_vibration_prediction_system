import sqlite3
import csv
import os
from sqlalchemy import create_engine

# ======================================================
# 🧭 XÁC ĐỊNH ĐƯỜNG DẪN DATABASE
# ======================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
DB_PATH = os.path.join(BASE_DIR, "backend", "database", "database.db")
DB_DIR = os.path.dirname(DB_PATH)

# Tạo thư mục database nếu chưa tồn tại
if not os.path.exists(DB_DIR):
    os.makedirs(DB_DIR)
    print(f"📁 Đã tạo thư mục: {DB_DIR}")

# ======================================================
# ⚙️ TẠO ENGINE SQLALCHEMY (dùng cho pandas / SQLAlchemy)
# ======================================================
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

# ======================================================
# 🧱 KẾT NỐI SQLITE (dùng cho tạo bảng thủ công)
# ======================================================
print(f"🔌 Đang cố gắng kết nối đến {DB_PATH}...")
try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    print("✅ Kết nối SQLite thành công!")
except sqlite3.OperationalError as e:
    print(f"❌ Lỗi kết nối SQLite: {e}")
    exit(1)

# ======================================================
# 🏗️ TẠO CÁC BẢNG CƠ BẢN
# ======================================================
print("🚧 Bắt đầu tạo bảng...")

# 1️⃣ Bảng user
print("→ Tạo bảng user...")
cursor.execute('''CREATE TABLE IF NOT EXISTS user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT DEFAULT 'user'
)''')
cursor.execute("INSERT OR IGNORE INTO user (username, password, role) VALUES (?, ?, ?)",
               ('admin', 'admin123', 'admin'))
print("✅ Bảng user đã sẵn sàng.\n")

# 2️⃣ Bảng RMS (nếu có dữ liệu rung động truyền thống)
print("→ Tạo bảng rms_data...")
cursor.execute('''CREATE TABLE IF NOT EXISTS rms_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    equipment_name TEXT,
    vib_x_rms REAL,
    vib_y_rms REAL,
    vib_z_rms REAL,
    timestamp TEXT
)''')
print("✅ Bảng rms_data đã sẵn sàng.\n")

# 3️⃣ Bảng Waveforms
print("→ Tạo bảng waveforms...")
cursor.execute('''CREATE TABLE IF NOT EXISTS waveforms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    equipment_name TEXT,
    component_name TEXT,
    timestamp TEXT,
    domain TEXT,
    vib_x_accel REAL,
    vib_y_accel REAL,
    vib_z_accel REAL,
    time_sec REAL
)''')
print("✅ Bảng waveforms đã sẵn sàng.\n")

# 4️⃣ Bảng linh hoạt cho tất cả cảm biến (temperature, humidity, vibration, pressure, v.v.)
print("→ Tạo bảng sensor_data (linh hoạt)...")
cursor.execute('''CREATE TABLE IF NOT EXISTS sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    equipment_name TEXT,
    position TEXT,
    sensor_type TEXT,
    timestamp TEXT,
    key TEXT,
    value REAL,
    unit TEXT
)''')
print("✅ Bảng sensor_data đã sẵn sàng.\n")

# ======================================================
# 💾 COMMIT & ĐÓNG KẾT NỐI
# ======================================================
conn.commit()
conn.close()

print("🎉 Cơ sở dữ liệu và các bảng đã được tạo hoàn tất.")
