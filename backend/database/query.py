# ======================== backend/database/queries.py ========================
# Module chứa các hàm query dữ liệu từ database
# Không cần API, frontend sẽ import và gọi trực tiếp

import sqlite3
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import pandas as pd
from datetime import datetime
# ======================================================
# 🧭 XÁC ĐỊNH ĐƯỜNG DẪN DATABASE
# ======================================================
BASE_DIR = Path(__file__).parent.parent.parent
DB_PATH = BASE_DIR / "backend" / "database" / "database.db"

def get_db_connection():
    """Tạo kết nối SQLite"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

# ======================================================
# 📋 GET ALL EQUIPMENT
# ======================================================
def get_all_equipment() -> List[Dict]:
    """
    Lấy danh sách tất cả Equipment
    
    Returns:
        [
            {"id": 1, "name": "Blower H-1781"},
            {"id": 2, "name": "Compressor C-2024"},
            ...
        ]
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT equipment_id, equipment_name FROM equipment ORDER BY equipment_name')
        rows = cursor.fetchall()
        
        equipments = [
            {"id": row['equipment_id'], "name": row['equipment_name']}
            for row in rows
        ]
        
        conn.close()
        return equipments
    
    except Exception as e:
        print(f"❌ Error getting equipment: {e}")
        return []

# ======================================================
# 📦 GET COMPONENTS BY EQUIPMENT
# ======================================================
def get_components_by_equipment(equipment_id: int) -> List[Dict]:
    """
    Lấy danh sách Component theo Equipment ID
    
    Args:
        equipment_id: ID của equipment
    
    Returns:
        [
            {"id": 1, "name": "Motor DE"},
            {"id": 2, "name": "Motor NDE"},
            {"id": 3, "name": "Bearing"},
            ...
        ]
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            '''SELECT component_id, component_name FROM component 
               WHERE equipment_id = ? ORDER BY component_name''',
            (equipment_id,)
        )
        rows = cursor.fetchall()
        
        components = [
            {"id": row['component_id'], "name": row['component_name']}
            for row in rows
        ]
        
        conn.close()
        return components
    
    except Exception as e:
        print(f"❌ Error getting components: {e}")
        return []

# ======================================================
# 🔍 GET FIRST EQUIPMENT & COMPONENT (Default)
# ======================================================
def get_default_selection() -> Dict:
    """
    Lấy Equipment và Component mặc định (cái đầu tiên)
    Dùng khi trang load lần đầu
    
    Returns:
        {
            "equipment": {"id": 1, "name": "Blower H-1781"},
            "component": {"id": 1, "name": "Motor DE"}
        }
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get first equipment
        cursor.execute('SELECT equipment_id, equipment_name FROM equipment ORDER BY equipment_name LIMIT 1')
        equipment_row = cursor.fetchone()
        
        if not equipment_row:
            conn.close()
            return {"equipment": None, "component": None}
        
        equipment_id = equipment_row['equipment_id']
        
        # Get first component of this equipment
        cursor.execute(
            '''SELECT component_id, component_name FROM component 
               WHERE equipment_id = ? ORDER BY component_name LIMIT 1''',
            (equipment_id,)
        )
        component_row = cursor.fetchone()
        
        conn.close()
        
        return {
            "equipment": {
                "id": equipment_row['equipment_id'],
                "name": equipment_row['equipment_name']
            },
            "component": {
                "id": component_row['component_id'],
                "name": component_row['component_name']
            } if component_row else None
        }
    
    except Exception as e:
        print(f"❌ Error getting default selection: {e}")
        return {"equipment": None, "component": None}

# ======================================================
# 📊 GET EQUIPMENT & COMPONENT INFO
# ======================================================
def get_equipment_info(equipment_id: int) -> Optional[Dict]:
    """Lấy thông tin chi tiết Equipment"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT equipment_id, equipment_name FROM equipment WHERE equipment_id = ?',
                      (equipment_id,))
        row = cursor.fetchone()
        conn.close()
        
        return {"id": row['equipment_id'], "name": row['equipment_name']} if row else None
    except Exception as e:
        print(f"❌ Error getting equipment info: {e}")
        return None

def get_component_info(component_id: int) -> Optional[Dict]:
    """Lấy thông tin chi tiết Component"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT component_id, component_name, equipment_id FROM component WHERE component_id = ?',
                      (component_id,))
        row = cursor.fetchone()
        conn.close()
        
        return {
            "id": row['component_id'],
            "name": row['component_name'],
            "equipment_id": row['equipment_id']
        } if row else None
    except Exception as e:
        print(f"❌ Error getting component info: {e}")
        return None

# ======================================================
# 🔗 GET EQUIPMENT & COMPONENTS TOGETHER
# ======================================================
def get_equipment_with_components(equipment_id: int) -> Optional[Dict]:
    """
    Lấy Equipment cùng danh sách Component của nó
    
    Returns:
        {
            "id": 1,
            "name": "Blower H-1781",
            "components": [
                {"id": 1, "name": "Motor DE"},
                {"id": 2, "name": "Motor NDE"},
                ...
            ]
        }
    """
    equipment = get_equipment_info(equipment_id)
    if not equipment:
        return None
    
    components = get_components_by_equipment(equipment_id)
    equipment["components"] = components
    
    return equipment

def get_temperature_data(equipment_name: str, component_name: str, start_time: datetime = None, end_time: datetime = None) -> pd.DataFrame:
    """
    Load dữ liệu nhiệt độ (Temperature) theo Equipment và Component từ database.
    
    Args:
        equipment_name: Tên thiết bị (VD: "Blower H-1781")
        component_name: Tên component (VD: "Inboard (Coupling Side)")
        start_time: Thời gian bắt đầu (optional)
        end_time: Thời gian kết thúc (optional)
    
    Returns:
        pandas.DataFrame: Dataframe chứa dữ liệu nhiệt độ
    """
    try:
        conn = get_db_connection()
        
        # Query lấy component_id từ tên equipment và component
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.component_id 
            FROM component c
            JOIN equipment e ON c.equipment_id = e.equipment_id
            WHERE e.equipment_name = ? AND c.component_name = ?
        ''', (equipment_name, component_name))
        
        component_row = cursor.fetchone()
        if not component_row:
            conn.close()
            print(f"⚠️ Không tìm thấy component: {component_name} của equipment: {equipment_name}")
            return pd.DataFrame()
            
        component_id = component_row['component_id']
        
        # Query dữ liệu nhiệt độ từ temperature_data
        sql = '''
            SELECT timestamp, temperature_celsius as Temperature
            FROM temperature_data
            WHERE component_id = ?
        '''
        params = [component_id]
        
        # Thêm điều kiện thời gian nếu có
        if start_time:
            sql += " AND timestamp >= ?"
            params.append(start_time)
        if end_time:
            sql += " AND timestamp <= ?"
            params.append(end_time)
            
        sql += " ORDER BY timestamp"
        
        # Thực thi query
        df = pd.read_sql_query(sql, conn, params=params)
        conn.close()
        
        print(f"✅ Đã load {len(df)} dòng dữ liệu Temperature từ database")
        return df
        
    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Temperature: {e}")
        return pd.DataFrame()
    

def get_speed_data(equipment_name: str, component_name: str, start_time = None, end_time = None) -> pd.DataFrame:
    """
    Load dữ liệu tốc độ quay (Speed) theo Equipment và Component từ database.
    
    Args:
        equipment_name: Tên thiết bị (VD: "Blower H-1781")
        component_name: Tên component (VD: "Inboard (Coupling Side)")
        start_time: Thời gian bắt đầu (optional, datetime/string)
        end_time: Thời gian kết thúc (optional, datetime/string)
    
    Returns:
        pandas.DataFrame: Dataframe chứa dữ liệu tốc độ (timestamp, speed_rpm)
    """
    try:
        conn = get_db_connection()
        
        # Query lấy component_id từ tên equipment và component
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.component_id 
            FROM component c
            JOIN equipment e ON c.equipment_id = e.equipment_id
            WHERE e.equipment_name = ? AND c.component_name = ?
        ''', (equipment_name, component_name))
        
        component_row = cursor.fetchone()
        if not component_row:
            conn.close()
            print(f"⚠️ Không tìm thấy component: {component_name} của equipment: {equipment_name}")
            return pd.DataFrame()
            
        component_id = component_row['component_id']
        
        # Query dữ liệu tốc độ từ speed_data
        sql = '''
            SELECT timestamp, speed_rpm
            FROM speed_data
            WHERE component_id = ?
        '''
        params = [component_id]
        
        # Thêm điều kiện thời gian nếu có - Chuyển đổi sang string
        if start_time:
            start_str = str(pd.to_datetime(start_time).date()) if start_time else None
            if start_str:
                sql += " AND DATE(timestamp) >= ?"
                params.append(start_str)
        
        if end_time:
            end_str = str(pd.to_datetime(end_time).date()) if end_time else None
            if end_str:
                sql += " AND DATE(timestamp) <= ?"
                params.append(end_str)
            
        sql += " ORDER BY timestamp"
        
        # Thực thi query
        df = pd.read_sql_query(sql, conn, params=params)
        conn.close()
        
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        print(f"✅ Đã load {len(df)} dòng dữ liệu Speed từ database")
        return df
        
    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Speed: {e}")
        return pd.DataFrame()


def get_non_running_periods(equipment_name: str, component_name: str, start_time = None, end_time = None) -> pd.DataFrame:
    """
    Xác định các khoảng thời gian khi thiết bị NOT RUNNING (speed = 0).
    
    Args:
        equipment_name: Tên thiết bị
        component_name: Tên component
        start_time: Thời gian bắt đầu
        end_time: Thời gian kết thúc
    
    Returns:
        pandas.DataFrame: Dataframe chứa các khoảng non-running
        {
            'start_time': datetime,
            'end_time': datetime,
            'duration_minutes': float
        }
    """
    try:
        # Lấy speed data
        speed_df = get_speed_data(equipment_name, component_name, start_time, end_time)
        
        if speed_df.empty:
            print("⚠️ Không có dữ liệu speed")
            return pd.DataFrame()
        
        # Chuyển timestamp sang datetime
        speed_df['timestamp'] = pd.to_datetime(speed_df['timestamp'])
        speed_df = speed_df.sort_values('timestamp').reset_index(drop=True)
        
        # Xác định khi nào speed = 0
        speed_df['is_non_running'] = speed_df['speed_rpm'] == 0
        
        # Tìm các khoảng liên tục của non-running
        speed_df['group'] = (speed_df['is_non_running'] != speed_df['is_non_running'].shift()).cumsum()
        
        # Lọc chỉ các khoảng non-running
        non_running_groups = speed_df[speed_df['is_non_running']].groupby('group')
        
        non_running_periods = []
        for group_id, group_data in non_running_groups:
            start = group_data['timestamp'].min()
            end = group_data['timestamp'].max()
            duration = (end - start).total_seconds() / 60
            
            # Chỉ thêm nếu duration > 0
            if duration > 0:
                period = {
                    'start_time': start,
                    'end_time': end,
                    'duration_minutes': duration
                }
                non_running_periods.append(period)
        
        result_df = pd.DataFrame(non_running_periods) if non_running_periods else pd.DataFrame()
        print(f"✅ Tìm thấy {len(result_df)} khoảng non-running")
        
        return result_df
        
    except Exception as e:
        print(f"❌ Lỗi khi tính non-running periods: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()
    
# 💧 GET HUMIDITY DATA
# ======================================================
def get_humidity_data(equipment_name: str, component_name: str, start_time: datetime = None, end_time: datetime = None) -> pd.DataFrame:
    """
    Load dữ liệu độ ẩm (Humidity) theo Equipment và Component từ database.
    
    Args:
        equipment_name: Tên thiết bị (VD: "Blower H-1781")
        component_name: Tên component (VD: "Inboard (Coupling Side)")
        start_time: Thời gian bắt đầu (optional)
        end_time: Thời gian kết thúc (optional)
    
    Returns:
        pandas.DataFrame: Dataframe chứa dữ liệu độ ẩm (timestamp, Humidity)
    """
    try:
        conn = get_db_connection()
        
        # Query lấy component_id từ tên equipment và component
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.component_id 
            FROM component c
            JOIN equipment e ON c.equipment_id = e.equipment_id
            WHERE e.equipment_name = ? AND c.component_name = ?
        ''', (equipment_name, component_name))
        
        component_row = cursor.fetchone()
        if not component_row:
            conn.close()
            print(f"⚠️ Không tìm thấy component: {component_name} của equipment: {equipment_name}")
            return pd.DataFrame()
            
        component_id = component_row['component_id']
        
        # ✅ SỬA: Sử dụng read_sql_query với tham số đúng cách
        sql = '''
            SELECT timestamp, humidity_percent as Humidity
            FROM humidity_data
            WHERE component_id = ?
        '''
        params = [component_id]
        
        if start_time:
            sql += " AND timestamp >= ?"
            params.append(start_time)
        if end_time:
            sql += " AND timestamp <= ?"
            params.append(end_time)
        
        sql += " ORDER BY timestamp ASC"  # ✅ Thêm: sắp xếp theo thời gian
        
        # ✅ SỬA: params phải là tuple hoặc list, và phải pass đúng
        df = pd.read_sql_query(sql, conn, params=tuple(params))
        conn.close()
        
        # ✅ SỬA: Đảm bảo timestamp là datetime64
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            print(f"✅ Đã load {len(df)} dòng dữ liệu Humidity từ database")
            print(f"   Min: {df['timestamp'].min()}, Max: {df['timestamp'].max()}")
            print(f"   Columns: {df.columns.tolist()}")
        else:
            print(f"⚠️ Không có dữ liệu Humidity cho component_id={component_id}")
        
        return df
        
    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Humidity: {e}")
        import traceback
        traceback.print_exc()  # ✅ In stack trace để debug
        return pd.DataFrame()
    

def get_sound_rms_data(equipment_name: str, component_name: str, start_time: datetime = None, end_time: datetime = None) -> pd.DataFrame:
    """
    Load dữ liệu Sound RMS (dB) theo Equipment và Component từ database.
    
    Args:
        equipment_name: Tên thiết bị (VD: "Blower H-1781")
        component_name: Tên component (VD: "Inboard (Coupling Side)")
        start_time: Thời gian bắt đầu (optional)
        end_time: Thời gian kết thúc (optional)
    
    Returns:
        pandas.DataFrame: Dataframe chứa dữ liệu Sound RMS (timestamp, Sound_dB)
    """
    try:
        conn = get_db_connection()
        
        # Query lấy component_id từ tên equipment và component
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.component_id 
            FROM component c
            JOIN equipment e ON c.equipment_id = e.equipment_id
            WHERE e.equipment_name = ? AND c.component_name = ?
        ''', (equipment_name, component_name))
        
        component_row = cursor.fetchone()
        if not component_row:
            conn.close()
            print(f"⚠️ Không tìm thấy component: {component_name} của equipment: {equipment_name}")
            return pd.DataFrame()
            
        component_id = component_row['component_id']
        
        # Query dữ liệu Sound RMS từ sound_rms_data
        sql = '''
            SELECT timestamp, sound_db as Sound_dB
            FROM sound_rms_data
            WHERE component_id = ?
        '''
        params = [component_id]
        
        if start_time:
            sql += " AND timestamp >= ?"
            params.append(start_time)
        if end_time:
            sql += " AND timestamp <= ?"
            params.append(end_time)
        
        sql += " ORDER BY timestamp ASC"
        
        # Thực thi query
        df = pd.read_sql_query(sql, conn, params=tuple(params))
        conn.close()
        
        # Đảm bảo timestamp là datetime64
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            print(f"✅ Đã load {len(df)} dòng dữ liệu Sound RMS từ database")
            print(f"   Min: {df['timestamp'].min()}, Max: {df['timestamp'].max()}")
            print(f"   Columns: {df.columns.tolist()}")
        else:
            print(f"⚠️ Không có dữ liệu Sound RMS cho component_id={component_id}")
        
        return df
        
    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Sound RMS: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()


def get_sound_waveform_data(equipment_name: str, component_name: str, start_time: datetime = None, end_time: datetime = None) -> pd.DataFrame:
    """
    Load dữ liệu Sound Waveform (Volts) theo Equipment và Component từ database.
    
    Args:
        equipment_name: Tên thiết bị (VD: "Blower H-1781")
        component_name: Tên component (VD: "Inboard (Coupling Side)")
        start_time: Thời gian bắt đầu (optional)
        end_time: Thời gian kết thúc (optional)
    
    Returns:
        pandas.DataFrame: Dataframe chứa dữ liệu Sound Waveform 
                        Columns: timestamp, measurement_session_id, measurement_index, volts, time_delta_seconds
    """
    try:
        conn = get_db_connection()
        
        # Query lấy component_id từ tên equipment và component
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.component_id 
            FROM component c
            JOIN equipment e ON c.equipment_id = e.equipment_id
            WHERE e.equipment_name = ? AND c.component_name = ?
        ''', (equipment_name, component_name))
        
        component_row = cursor.fetchone()
        if not component_row:
            conn.close()
            print(f"⚠️ Không tìm thấy component: {component_name} của equipment: {equipment_name}")
            return pd.DataFrame()
            
        component_id = component_row['component_id']
        
        # Query dữ liệu Sound Waveform từ sound_waveform_data
        sql = '''
            SELECT 
                timestamp,
                measurement_session_id,
                measurement_index,
                volts,
                time_delta_seconds
            FROM sound_waveform_data
            WHERE component_id = ?
        '''
        params = [component_id]
        
        if start_time:
            sql += " AND timestamp >= ?"
            params.append(start_time)
        if end_time:
            sql += " AND timestamp <= ?"
            params.append(end_time)
        
        sql += " ORDER BY timestamp ASC, measurement_index ASC"
        
        # Thực thi query
        df = pd.read_sql_query(sql, conn, params=tuple(params))
        conn.close()
        
        # Đảm bảo timestamp là datetime64
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            print(f"✅ Đã load {len(df)} dòng dữ liệu Sound Waveform từ database")
            print(f"   Min: {df['timestamp'].min()}, Max: {df['timestamp'].max()}")
            print(f"   Sessions: {df['measurement_session_id'].nunique()} unique sessions")
            print(f"   Columns: {df.columns.tolist()}")
        else:
            print(f"⚠️ Không có dữ liệu Sound Waveform cho component_id={component_id}")
        
        return df
        
    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Sound Waveform: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()


def get_sound_waveform_sessions(equipment_name: str, component_name: str) -> list:
    """
    Lấy danh sách unique measurement_session_id từ database.
    
    Args:
        equipment_name: Tên thiết bị
        component_name: Tên component
    
    Returns:
        list: Danh sách dict {"label": session_id, "value": session_id}
    """
    try:
        conn = get_db_connection()
        
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.component_id 
            FROM component c
            JOIN equipment e ON c.equipment_id = e.equipment_id
            WHERE e.equipment_name = ? AND c.component_name = ?
        ''', (equipment_name, component_name))
        
        component_row = cursor.fetchone()
        if not component_row:
            conn.close()
            return []
        
        component_id = component_row['component_id']
        
        # Lấy danh sách unique sessions
        cursor.execute('''
            SELECT DISTINCT measurement_session_id, timestamp
            FROM sound_waveform_data
            WHERE component_id = ?
            ORDER BY timestamp DESC
        ''', (component_id,))
        
        sessions = cursor.fetchall()
        conn.close()
        
        if not sessions:
            print(f"⚠️ Không có measurement sessions cho component_id={component_id}")
            return []
        
        # Format options: hiển thị chỉ timestamp (ngắn gọn)
        options = []
        for session in sessions:
            session_id = session['measurement_session_id']
            timestamp = pd.to_datetime(session['timestamp']).strftime("%b %d %Y %H:%M:%S")
            # Label: chỉ hiển thị timestamp
            label = timestamp
            options.append({"label": label, "value": session_id})
        
        print(f"✅ Lấy {len(options)} measurement sessions")
        return options
        
    except Exception as e:
        print(f"❌ Lỗi khi lấy sessions: {e}")
        import traceback
        traceback.print_exc()
        return []