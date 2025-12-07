
# ============================================
# FILE 2: backend/database/database_setup.py
# Nạp dữ liệu CSV vào database
# ============================================

"""
Database Data Import Script
Nạp dữ liệu CSV vào SQLite

Usage:
    python backend/database/database_setup.py
"""

import sys
import csv
import sqlite3
from pathlib import Path
from datetime import datetime
import os
from fnmatch import fnmatch

# Import database initialization
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from database_setup import DB_PATH, init_db

# ======================================================
# 🧭 ĐƯỜNG DẪN DỮ LIỆU
# ======================================================
BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / "backend" / "data"

print("=" * 70)
print("DATABASE DATA IMPORT - CSV to SQLite")
print("=" * 70)

# ======================================================
# 1️⃣ TẠO DATABASE VÀ BẢNG
# ======================================================
print("\n[1/7] Initialize database tables...")
init_db()

# ======================================================
# 2️⃣ KẾT NỐI DATABASE
# ======================================================
print("[2/7] Connecting to database...")
try:
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    print(f"✅ Connected: {DB_PATH}\n")
except sqlite3.OperationalError as e:
    print(f"❌ Connection error: {e}")
    exit(1)

# ======================================================
# 3️⃣ HELPER FUNCTION: Get or Create Equipment/Component
# ======================================================
def find_files_recursive(root_dir, pattern):
    """
    Tìm tất cả file khớp pattern ở mọi subdir (recursive).
    Ví dụ: pattern = "temperature_*.csv" → Tìm file như "temperature_Blower...csv" trong Outboard/Inboard.
    """
    matches = []
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            if fnmatch(file, pattern):
                matches.append(Path(root) / file)
    return matches


def find_csv_files_in_subdirs(root_dir, subdir_prefix):
    """
    Tìm tất cả file CSV trong các thư mục con bắt đầu bằng subdir_prefix.
    Ví dụ: subdir_prefix = "sound_waveform_" → Tìm thư mục như "sound_waveform_out", rồi *.csv bên trong.
    """
    matches = []
    for root, dirs, files in os.walk(root_dir):
        for dir_name in dirs:
            if dir_name.startswith(subdir_prefix):
                subdir_path = Path(root) / dir_name
                try:
                    for file in os.listdir(subdir_path):
                        if file.endswith('.csv'):
                            matches.append(subdir_path / file)
                except OSError as e:
                    print(f"   ⚠ Error accessing subdir {subdir_path}: {e}")
    return matches

def get_or_create_equipment_component(cursor, equipment_name, component_name):
    """
    Lấy hoặc tạo equipment_id và component_id
    
    Returns:
        (equipment_id, component_id)
    """
    # Get/Create equipment
    cursor.execute('SELECT equipment_id FROM equipment WHERE equipment_name = ?',
                  (equipment_name,))
    result = cursor.fetchone()
    
    if result:
        equipment_id = result[0]
    else:
        cursor.execute('INSERT INTO equipment (equipment_name) VALUES (?)',
                      (equipment_name,))
        equipment_id = cursor.lastrowid
    
    # Get/Create component
    cursor.execute(
        'SELECT component_id FROM component WHERE equipment_id = ? AND component_name = ?',
        (equipment_id, component_name)
    )
    result = cursor.fetchone()
    
    if result:
        component_id = result[0]
    else:
        cursor.execute(
            'INSERT INTO component (equipment_id, component_name) VALUES (?, ?)',
            (equipment_id, component_name)
        )
        component_id = cursor.lastrowid
    
    return equipment_id, component_id

# ======================================================
# 4️⃣ IMPORT TEMPERATURE
# ======================================================
def import_temperature(csv_path: Path):
    """Import Temperature data"""
    if not csv_path.exists():
        print(f"   ⚠ File not found: {csv_path.name}")
        return 0

    count = 0
    last_equipment = ""
    last_component = ""

    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            for row in reader:
                if len(row) >= 4:
                    equipment = row[0].strip()
                    component = row[1].strip()
                    temp_str = row[2].strip()
                    timestamp = row[3].strip()
                    
                    # Handle empty rows
                    if equipment == "":
                        equipment = last_equipment
                    else:
                        last_equipment = equipment
                    
                    if component == "":
                        component = last_component
                    else:
                        last_component = component
                    
                    try:
                        temperature = float(temp_str) if temp_str else None
                    except ValueError:
                        continue
                    
                    if equipment and component and temperature is not None and timestamp:
                        equipment_id, component_id = get_or_create_equipment_component(
                            cursor, equipment, component
                        )
                        
                        cursor.execute(
                            '''INSERT INTO temperature_data 
                               (component_id, temperature_celsius, timestamp)
                               VALUES (?, ?, ?)''',
                            (component_id, temperature, timestamp)
                        )
                        count += 1
        
        if count > 0:
            print(f"   ✓ {csv_path.name:<50} {count:>6} rows")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    return count

# ======================================================
# 5️⃣ IMPORT HUMIDITY
# ======================================================
def import_humidity(csv_path: Path):
    """Import Humidity data"""
    if not csv_path.exists():
        print(f"   ⚠ File not found: {csv_path.name}")
        return 0

    count = 0
    last_equipment = ""
    last_component = ""

    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            for row in reader:
                if len(row) >= 4:
                    equipment = row[0].strip()
                    component = row[1].strip()
                    humidity_str = row[2].strip()
                    timestamp = row[3].strip()
                    
                    if equipment == "":
                        equipment = last_equipment
                    else:
                        last_equipment = equipment
                    
                    if component == "":
                        component = last_component
                    else:
                        last_component = component
                    
                    try:
                        humidity = float(humidity_str) if humidity_str else None
                    except ValueError:
                        continue
                    
                    if equipment and component and humidity is not None and timestamp:
                        equipment_id, component_id = get_or_create_equipment_component(
                            cursor, equipment, component
                        )
                        
                        cursor.execute(
                            '''INSERT INTO humidity_data 
                               (component_id, humidity_percent, timestamp)
                               VALUES (?, ?, ?)''',
                            (component_id, humidity, timestamp)
                        )
                        count += 1
        
        if count > 0:
            print(f"   ✓ {csv_path.name:<50} {count:>6} rows")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    return count

# ======================================================
# 6️⃣ IMPORT SPEED
# ======================================================
def import_speed(csv_path: Path):
    """Import Speed data"""
    if not csv_path.exists():
        print(f"   ⚠ File not found: {csv_path.name}")
        return 0

    count = 0
    last_equipment = ""
    last_component = ""

    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            for row in reader:
                if len(row) >= 4:
                    equipment = row[0].strip()
                    component = row[1].strip()
                    speed_str = row[2].strip()
                    timestamp = row[3].strip()
                    
                    if equipment == "":
                        equipment = last_equipment
                    else:
                        last_equipment = equipment
                    
                    if component == "":
                        component = last_component
                    else:
                        last_component = component
                    
                    try:
                        speed = int(float(speed_str)) if speed_str else None
                    except ValueError:
                        continue
                    
                    if equipment and component and speed is not None and timestamp:
                        equipment_id, component_id = get_or_create_equipment_component(
                            cursor, equipment, component
                        )
                        
                        cursor.execute(
                            '''INSERT INTO speed_data 
                               (component_id, speed_rpm, timestamp)
                               VALUES (?, ?, ?)''',
                            (component_id, speed, timestamp)
                        )
                        count += 1
        
        if count > 0:
            print(f"   ✓ {csv_path.name:<50} {count:>6} rows")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    return count

# ======================================================
# 7️⃣ IMPORT SOUND RMS
# ======================================================
def import_sound_rms(csv_path: Path):
    """Import Sound RMS data"""
    if not csv_path.exists():
        print(f"   ⚠ File not found: {csv_path.name}")
        return 0

    count = 0
    last_equipment = ""
    last_component = ""

    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            for row in reader:
                if len(row) >= 4:
                    equipment = row[0].strip()
                    component = row[1].strip()
                    sound_str = row[2].strip()
                    timestamp = row[3].strip()
                    
                    if equipment == "":
                        equipment = last_equipment
                    else:
                        last_equipment = equipment
                    
                    if component == "":
                        component = last_component
                    else:
                        last_component = component
                    
                    try:
                        sound_db = float(sound_str) if sound_str else None
                    except ValueError:
                        continue
                    
                    if equipment and component and sound_db is not None and timestamp:
                        equipment_id, component_id = get_or_create_equipment_component(
                            cursor, equipment, component
                        )
                        
                        cursor.execute(
                            '''INSERT INTO sound_rms_data 
                               (component_id, sound_db, timestamp)
                               VALUES (?, ?, ?)''',
                            (component_id, sound_db, timestamp)
                        )
                        count += 1
        
        if count > 0:
            print(f"   ✓ {csv_path.name:<50} {count:>6} rows")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    return count

# ======================================================
# 8️⃣ IMPORT VIBRATION RMS
# ======================================================
def import_vibration_rms(csv_path: Path):
    """Import Vibration RMS data (3 axes)"""
    if not csv_path.exists():
        print(f"   ⚠ File not found: {csv_path.name}")
        return 0

    count = 0
    last_equipment = ""
    last_component = ""

    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            for row in reader:
                if len(row) >= 6:
                    equipment = row[0].strip()
                    component = row[1].strip()
                    vib_x_str = row[2].strip()
                    vib_y_str = row[3].strip()
                    vib_z_str = row[4].strip()
                    timestamp = row[5].strip()
                    
                    if equipment == "":
                        equipment = last_equipment
                    else:
                        last_equipment = equipment
                    
                    if component == "":
                        component = last_component
                    else:
                        last_component = component
                    
                    try:
                        vib_x = float(vib_x_str) if vib_x_str else None
                        vib_y = float(vib_y_str) if vib_y_str else None
                        vib_z = float(vib_z_str) if vib_z_str else None
                    except ValueError:
                        continue
                    
                    if equipment and component and all(v is not None for v in [vib_x, vib_y, vib_z]) and timestamp:
                        equipment_id, component_id = get_or_create_equipment_component(
                            cursor, equipment, component
                        )
                        
                        cursor.execute(
                            '''INSERT INTO vibration_rms_data 
                               (component_id, vib_x_g, vib_y_g, vib_z_g, timestamp)
                               VALUES (?, ?, ?, ?, ?)''',
                            (component_id, vib_x, vib_y, vib_z, timestamp)
                        )
                        count += 1
        
        if count > 0:
            print(f"   ✓ {csv_path.name:<50} {count:>6} rows")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    return count

# ======================================================
# 9️⃣ CHẠY IMPORT CÁC FILE
# ======================================================

# ======================================================
# 3️⃣ IMPORT TEMPERATURE (RECURSIVE)
# ======================================================
print("\n[3/7] Importing Temperature data...")
temp_files = find_files_recursive(DATA_DIR, "temperature_*.csv")
print(f"   Found {len(temp_files)} files: {[f.name for f in temp_files]}")
for csv_file in temp_files:
    import_temperature(csv_file)

# ======================================================
# 4️⃣ IMPORT HUMIDITY (RECURSIVE)
# ======================================================
print("\n[4/7] Importing Humidity data...")
hum_files = find_files_recursive(DATA_DIR, "humidity_*.csv")
print(f"   Found {len(hum_files)} files: {[f.name for f in hum_files]}")
for csv_file in hum_files:
    import_humidity(csv_file)

# ======================================================
# 5️⃣ IMPORT SPEED (RECURSIVE)
# ======================================================
print("\n[5/7] Importing Speed data...")
speed_files = find_files_recursive(DATA_DIR, "speed_*.csv")
print(f"   Found {len(speed_files)} files: {[f.name for f in speed_files]}")
for csv_file in speed_files:
    import_speed(csv_file)

# ======================================================
# 6️⃣ IMPORT SOUND RMS (RECURSIVE)
# ======================================================
print("\n[6/7] Importing Sound RMS data...")
sound_rms_files = find_files_recursive(DATA_DIR, "sound_rms_*.csv")  # Hoặc "sound_rms_ult_*" nếu pattern cụ thể
print(f"   Found {len(sound_rms_files)} files: {[f.name for f in sound_rms_files]}")
for csv_file in sound_rms_files:
    import_sound_rms(csv_file)

# ======================================================
# 7️⃣ IMPORT VIBRATION RMS (RECURSIVE)
# ======================================================
print("\n[7/7] Importing Vibration RMS data...")
vib_rms_files = find_files_recursive(DATA_DIR, "vibration_RMS_*.csv")  # Chú ý "RMS" uppercase như code gốc
print(f"   Found {len(vib_rms_files)} files: {[f.name for f in vib_rms_files]}")
for csv_file in vib_rms_files:
    import_vibration_rms(csv_file)

# ======================================================
# 1️⃣0️⃣ IMPORT SOUND WAVEFORM
# ======================================================
def import_sound_waveform(csv_path: Path):
    """
    Import Sound Waveform data
    
    CSV Structure:
    "Equipment Name","Component Name","Timestamp","Volts","Time Delta (sec)"
    """
    if not csv_path.exists():
        print(f"   ⚠ File not found: {csv_path.name}")
        return 0

    count = 0
    last_equipment = ""
    last_component = ""
    last_timestamp = ""

    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            measurement_index = 0
            for row in reader:
                if len(row) >= 5:
                    equipment = row[0].strip()
                    component = row[1].strip()
                    timestamp = row[2].strip()
                    volts_str = row[3].strip()
                    time_delta_str = row[4].strip()
                    
                    # Handle empty rows
                    if equipment == "":
                        equipment = last_equipment
                    else:
                        last_equipment = equipment
                        measurement_index = 0  # Reset index for new measurement
                    
                    if component == "":
                        component = last_component
                    else:
                        last_component = component
                    
                    if timestamp == "":
                        timestamp = last_timestamp
                    else:
                        last_timestamp = timestamp
                    
                    try:
                        volts = float(volts_str) if volts_str else None
                        time_delta = float(time_delta_str) if time_delta_str else None
                    except ValueError:
                        continue
                    
                    if equipment and component and volts is not None and time_delta is not None and timestamp:
                        equipment_id, component_id = get_or_create_equipment_component(
                            cursor, equipment, component
                        )
                        
                        # Create unique session ID from equipment + component + timestamp
                        session_id = f"{equipment}_{component}_{timestamp.replace(' ', '_').replace(':', '-')}"
                        
                        cursor.execute(
                            '''INSERT INTO sound_waveform_data 
                               (component_id, measurement_session_id, timestamp, measurement_index, volts, time_delta_seconds)
                               VALUES (?, ?, ?, ?, ?, ?)''',
                            (component_id, session_id, timestamp, measurement_index, volts, time_delta)
                        )
                        measurement_index += 1
                        count += 1
        
        if count > 0:
            print(f"   ✓ {csv_path.name:<50} {count:>6} rows")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    return count

# ======================================================
# 1️⃣1️⃣ IMPORT VIBRATION WAVEFORM
# ======================================================
def import_vibration_waveform(csv_path: Path):
    """
    Import Vibration Waveform data (3 axes)
    
    CSV Structure:
    "Equipment Name","Component Name","Timestamp","Domain","Vib Waveform Data(Vib-X) Acceleration (g)","Vib Waveform Data(Vib-Y) Acceleration (g)","Vib Waveform Data(Vib-Z) Acceleration (g)","Time(sec)"
    """
    if not csv_path.exists():
        print(f"   ⚠ File not found: {csv_path.name}")
        return 0

    count = 0
    last_equipment = ""
    last_component = ""
    last_timestamp = ""
    last_domain = "Time Domain"

    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            measurement_index = 0
            for row in reader:
                if len(row) >= 8:
                    equipment = row[0].strip()
                    component = row[1].strip()
                    timestamp = row[2].strip()
                    domain = row[3].strip() if row[3].strip() else last_domain
                    vib_x_str = row[4].strip()
                    vib_y_str = row[5].strip()
                    vib_z_str = row[6].strip()
                    time_sec_str = row[7].strip()
                    
                    # Handle empty rows
                    if equipment == "":
                        equipment = last_equipment
                    else:
                        last_equipment = equipment
                        measurement_index = 0  # Reset index for new measurement
                    
                    if component == "":
                        component = last_component
                    else:
                        last_component = component
                    
                    if timestamp == "":
                        timestamp = last_timestamp
                    else:
                        last_timestamp = timestamp
                    
                    if domain:
                        last_domain = domain
                    
                    try:
                        vib_x = float(vib_x_str) if vib_x_str else None
                        vib_y = float(vib_y_str) if vib_y_str else None
                        vib_z = float(vib_z_str) if vib_z_str else None
                        time_sec = float(time_sec_str) if time_sec_str else None
                    except ValueError:
                        continue
                    
                    if equipment and component and all(v is not None for v in [vib_x, vib_y, vib_z, time_sec]) and timestamp:
                        equipment_id, component_id = get_or_create_equipment_component(
                            cursor, equipment, component
                        )
                        
                        # Create unique session ID
                        session_id = f"{equipment}_{component}_{timestamp.replace(' ', '_').replace(':', '-')}"
                        
                        cursor.execute(
                            '''INSERT INTO vibration_waveform_data 
                               (component_id, measurement_session_id, timestamp, domain, measurement_index, vib_x_acceleration_g, vib_y_acceleration_g, vib_z_acceleration_g, time_seconds)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                            (component_id, session_id, timestamp, domain, measurement_index, vib_x, vib_y, vib_z, time_sec)
                        )
                        measurement_index += 1
                        count += 1
        
        if count > 0:
            print(f"   ✓ {csv_path.name:<50} {count:>6} rows")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    return count


# ======================================================
# 8️⃣ IMPORT SOUND WAVEFORM (TRONG THƯ MỤC CON)
# ======================================================
print("\n[8/8] Importing Sound Waveform data...")
sound_files = find_csv_files_in_subdirs(DATA_DIR, "sound_waveform_")
if not sound_files:
    print("   ⚠ No sound_waveform_ subdirectories found.")
for csv_file in sound_files:
    print(f"   Processing: {csv_file.name}")
    import_sound_waveform(csv_file)

# ======================================================
# 9️⃣ IMPORT VIBRATION WAVEFORM (TRONG THƯ MỤC CON)
# ======================================================
print("\n[9/9] Importing Vibration Waveform data...")
vib_files = find_csv_files_in_subdirs(DATA_DIR, "vibration_waveform_")
if not vib_files:
    print("   ⚠ No vibration_waveform_ subdirectories found.")
for csv_file in vib_files:
    print(f"   Processing: {csv_file.name}")
    import_vibration_waveform(csv_file)

# ======================================================
# 🔟 COMMIT VÀ VERIFICATION
# ======================================================
print("\n" + "=" * 70)
print("📊 VERIFICATION")
print("=" * 70)

conn.commit()

tables = {
    "equipment": ("Thiết bị", ["equipment_id", "equipment_name", "created_at"]),
    "component": ("Linh kiện", ["component_id", "equipment_id", "component_name", "created_at"]),
    "temperature_data": ("Nhiệt độ", ["temp_id", "component_id", "temperature_celsius", "timestamp"]),
    "humidity_data": ("Độ ẩm", ["humidity_id", "component_id", "humidity_percent", "timestamp"]),
    "speed_data": ("Tốc độ", ["speed_id", "component_id", "speed_rpm", "timestamp"]),
    "sound_rms_data": ("Âm thanh RMS", ["sound_rms_id", "component_id", "sound_db", "timestamp"]),
    "vibration_rms_data": ("Rung động RMS", ["vib_rms_id", "component_id", "vib_x_g", "vib_y_g", "vib_z_g", "timestamp"]),
    "sound_waveform_data": ("Âm thanh Waveform", ["sound_wave_id", "component_id", "measurement_session_id", "timestamp", "volts", "time_delta_seconds"]),  # Giới hạn columns
    "vibration_waveform_data": ("Rung động Waveform", ["vib_wave_id", "component_id", "measurement_session_id", "timestamp", "vib_x_acceleration_g", "time_seconds"])  # Giới hạn columns
}

for table, (label, sample_columns) in tables.items():
    try:
        # Đếm rows
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        status = "✓" if count > 0 else "○"
        print(f"{status} {label:<20} {count:>8} rows")
        
        # Nếu có data, lấy 5 rows đầu và print sample
        if count > 0:
            # Query chỉ lấy columns cần thiết để ngắn gọn
            cols_str = ", ".join(sample_columns)
            query = f"SELECT {cols_str} FROM {table} ORDER BY rowid LIMIT 5"  # ORDER BY rowid để lấy đầu tiên
            cursor.execute(query)
            rows = cursor.fetchall()
            
            print(f"   📋 Sample Data (Top 5 rows):")
            # Print header
            header = " | ".join([col[:20] for col in sample_columns])  # Cắt ngắn tên cột
            print(f"      {header}")
            print(f"      {'-' * (len(header) + 3 * len(sample_columns))}")
            
            # Print rows
            for row in rows:
                row_str = " | ".join([str(val)[:20] if val else 'NULL' for val in row])  # Cắt ngắn giá trị
                print(f"      {row_str}")
            print()  # Dòng trống
        
    except Exception as e:
        print(f"   ✗ Error querying {table}: {e}")

conn.close()
# 🔧 VACUUM: Re-open connection để chạy (vì close rồi)
print("\n🔧 Running VACUUM to optimize DB size...")
import os  # Để kiểm tra size

# Re-connect tạm thời cho VACUUM
temp_conn = sqlite3.connect(str(DB_PATH))
temp_cursor = temp_conn.cursor()
temp_cursor.execute('VACUUM;')
temp_conn.commit()
temp_conn.close()

# Kiểm tra kích thước sau VACUUM
new_size_gb = os.path.getsize(str(DB_PATH)) / (1024 ** 3)
old_size_gb = 4.16  # Hoặc đo trước nếu có
print(f"   📏 New DB size: {new_size_gb:.2f} GB (reduced from ~{old_size_gb} GB)")

print("\n" + "=" * 70)
print("✅ DATABASE IMPORT & OPTIMIZATION COMPLETED")
print(f"📁 Database: {DB_PATH}")
print(f"⏰ Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 70)