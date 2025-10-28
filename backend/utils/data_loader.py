import os
import pandas as pd

# ===============================
# 📁 ĐƯỜNG DẪN GỐC CHỨA DỮ LIỆU
# ===============================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))


# ===============================
# ⚙️ HÀM LOAD DỮ LIỆU SPEED
# ===============================
def load_speed_data(position: str):
    """
    Load dữ liệu tốc độ (Speed) tương ứng với vị trí Inboard / Outboard.
    File sẽ được tìm trong backend/data/<position>/
    Ví dụ:
        - backend/data/Inboard/speed_Blower H-1781_Inboard (Coupling Side).csv
        - backend/data/Outboard/speed_Blower H-1781_Outboard (Fan side).csv
    """
    folder = os.path.join(BASE_DIR, position)
    if not os.path.exists(folder):
        print(f"⚠️ Thư mục {folder} không tồn tại.")
        return pd.DataFrame()

    # Tìm file chứa từ khóa "speed"
    file_name = next((f for f in os.listdir(folder) if "speed" in f.lower()), None)
    if not file_name:
        print(f"⚠️ Không tìm thấy file speed trong {folder}")
        return pd.DataFrame()

    file_path = os.path.join(folder, file_name)
    print(f"📂 Đang đọc file: {file_path}")

    try:
        df = pd.read_csv(file_path)
        df.columns = [c.strip().replace(" ", "_") for c in df.columns]

        # Chuyển Timestamp sang datetime
        if "Timestamp" in df.columns:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")

        # Chuẩn hóa cột tốc độ
        for col in df.columns:
            if "Speed" in col:
                df.rename(columns={col: "Speed"}, inplace=True)
                break

        df = df.dropna(subset=["Timestamp"])
        print(f"✅ Đã load {len(df)} dòng dữ liệu Speed từ {position}")
        return df

    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Speed: {e}")
        return pd.DataFrame()

# ===============================
# ⚙️ HÀM LOAD DỮ LIỆU RMS (X, Y, Z)
# ===============================
def load_rms_data(position: str):
    """
    Load dữ liệu RMS 3 trục (X, Y, Z) từ file tương ứng vị trí Inboard / Outboard.
    File sẽ được tìm trong backend/data/<position>/ với từ khóa "RMS"
    """
    folder = os.path.join(BASE_DIR, position)
    if not os.path.exists(folder):
        print(f"⚠️ Thư mục {folder} không tồn tại.")
        return pd.DataFrame()

    # Tìm file chứa từ khóa "RMS"
    file_name = next((f for f in os.listdir(folder) if "rms" in f.lower()), None)
    if not file_name:
        print(f"⚠️ Không tìm thấy file RMS trong {folder}")
        return pd.DataFrame()

    file_path = os.path.join(folder, file_name)
    print(f"📂 Đang đọc file: {file_path}")

    try:
        df = pd.read_csv(file_path)
        df.columns = [c.strip() for c in df.columns]

        # Chuyển Timestamp sang datetime nếu có
        if "Timestamp" in df.columns:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")

        # Chuẩn hóa tên cột RMS
        rms_cols_map = {}
        for col in df.columns:
            if "Vib RMS Data(Vib-X)" in col:
                rms_cols_map[col] = "RMS_X"
            elif "Vib RMS Data(Vib-Y)" in col:
                rms_cols_map[col] = "RMS_Y"
            elif "Vib RMS Data(Vib-Z)" in col:
                rms_cols_map[col] = "RMS_Z"

        df.rename(columns=rms_cols_map, inplace=True)

        df = df.dropna(subset=["Timestamp"])
        print(f"✅ Đã load {len(df)} dòng dữ liệu RMS từ {position}")
        return df

    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu RMS: {e}")
        return pd.DataFrame()

# ===============================
# ⚙️ HÀM LOAD DANH SÁCH FILE WAVEFORM
# ===============================
def load_waveform_list(position: str):
    """
    Trả về danh sách timestamp + tên file trong thư mục waveform tương ứng.
    Mỗi file chỉ đọc 1 dòng đầu tiên để lấy timestamp.
    """
    if position.lower() == "inboard":
        waveform_dir = os.path.join(BASE_DIR, "Inboard", "vibration_waveform_in")
    elif position.lower() == "outboard":
        waveform_dir = os.path.join(BASE_DIR, "Outboard", "vibration_waveform_out")
    else:
        raise ValueError("Position must be 'Inboard' or 'Outboard'")

    if not os.path.exists(waveform_dir):
        print(f"⚠️ Không tìm thấy thư mục waveform tại {waveform_dir}")
        return []

    options = []
    for file in sorted(os.listdir(waveform_dir)):
        if file.endswith(".csv"):
            path = os.path.join(waveform_dir, file)
            try:
                df = pd.read_csv(path, nrows=1)
                if "Timestamp" in df.columns:
                    timestamp = str(df["Timestamp"].iloc[0])
                    if pd.notna(timestamp) and timestamp.strip() != "":
                        options.append({"label": timestamp, "value": file})
            except Exception as e:
                print(f"⚠️ Lỗi khi đọc file {file}: {e}")
                continue

    options = sorted(options, key=lambda x: x["label"])
    return options


# ===============================
# ⚙️ HÀM LOAD 1 FILE WAVEFORM
# ===============================
def load_waveform_file(position: str, filename: str):
    """
    Load dữ liệu waveform từ 1 file cụ thể.
    Trả về DataFrame đã xử lý Timestamp.
    """
    if position.lower() == "inboard":
        waveform_dir = os.path.join(BASE_DIR, "Inboard", "vibration_waveform_in")
    elif position.lower() == "outboard":
        waveform_dir = os.path.join(BASE_DIR, "Outboard", "vibration_waveform_out")
    else:
        raise ValueError("Position must be 'Inboard' or 'Outboard'")

    file_path = os.path.join(waveform_dir, filename)
    if not os.path.exists(file_path):
        print(f"⚠️ Không tìm thấy file: {file_path}")
        return pd.DataFrame()

    try:
        df = pd.read_csv(file_path)
        if "Timestamp" in df.columns:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"].fillna(method="ffill"), errors="coerce")
        else:
            print(f"⚠️ File {filename} không có cột Timestamp.")
            return pd.DataFrame()
        return df
    except Exception as e:
        print(f"❌ Lỗi khi đọc {file_path}: {e}")
        return pd.DataFrame()
    

# ===============================
# ⚙️ HÀM LOAD DỮ LIỆU HUMIDITY
# ===============================
def load_humidity_data(position: str):
    """
    Load dữ liệu độ ẩm (Humidity) tương ứng với vị trí Inboard / Outboard.
    File sẽ được tìm trong backend/data/<position>/
    Ví dụ:
        - backend/data/Inboard/humidity_Blower H-1781_Inboard (Coupling Side).csv
        - backend/data/Outboard/humidity_Blower H-1781_Outboard (Fan side).csv
    """
    folder = os.path.join(BASE_DIR, position)
    if not os.path.exists(folder):
        print(f"⚠️ Thư mục {folder} không tồn tại.")
        return pd.DataFrame()

    # Tìm file chứa từ khóa "humidity"
    file_name = next((f for f in os.listdir(folder) if "humidity" in f.lower()), None)
    if not file_name:
        print(f"⚠️ Không tìm thấy file humidity trong {folder}")
        return pd.DataFrame()

    file_path = os.path.join(folder, file_name)
    print(f"📂 Đang đọc file: {file_path}")

    try:
        df = pd.read_csv(file_path)
        df.columns = [c.strip().replace(" ", "_") for c in df.columns]

        # Chuyển Timestamp sang datetime
        if "Timestamp" in df.columns:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")

        # Chuẩn hóa cột độ ẩm
        for col in df.columns:
            if "Humidity" in col or "humidity" in col:
                df.rename(columns={col: "Humidity"}, inplace=True)
                break

        df = df.dropna(subset=["Timestamp"])
        print(f"✅ Đã load {len(df)} dòng dữ liệu Humidity từ {position}")
        return df

    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Humidity: {e}")
        return pd.DataFrame()
    
def load_temperature_data(position: str):
    """
    Load dữ liệu nhiệt độ (Temperature) tương ứng với vị trí Inboard / Outboard.
    File sẽ được tìm trong backend/data/<position>/
    Ví dụ:
        - backend/data/Inboard/temperature_Blower H-1781_Inboard (Coupling Side).csv
        - backend/data/Outboard/temperature_Blower H-1781_Outboard (Fan side).csv
    """
    folder = os.path.join(BASE_DIR, position)
    if not os.path.exists(folder):
        print(f"⚠️ Thư mục {folder} không tồn tại.")
        return pd.DataFrame()

    # Tìm file chứa từ khóa "temperature"
    file_name = next((f for f in os.listdir(folder) if "temperature" in f.lower()), None)
    if not file_name:
        print(f"⚠️ Không tìm thấy file temperature trong {folder}")
        return pd.DataFrame()

    file_path = os.path.join(folder, file_name)
    print(f"📂 Đang đọc file: {file_path}")

    try:
        df = pd.read_csv(file_path)
        df.columns = [c.strip().replace(" ", "_") for c in df.columns]

        # Chuyển Timestamp sang datetime
        if "Timestamp" in df.columns:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")

        # Chuẩn hóa cột nhiệt độ
        for col in df.columns:
            if "Temperature" in col or "temperature" in col:
                df.rename(columns={col: "Temperature"}, inplace=True)
                break

        df = df.dropna(subset=["Timestamp"])
        print(f"✅ Đã load {len(df)} dòng dữ liệu Temperature từ {position}")
        return df

    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Temperature: {e}")
        return pd.DataFrame()
    
# ===============================
# ⚙️ HÀM LOAD DỮ LIỆU SOUND RMS
# ===============================
def load_sound_rms(position: str):
    """
    Load dữ liệu RMS âm thanh (Sound RMS) tương ứng với vị trí Inboard / Outboard.
    File sẽ được tìm trong backend/data/<position>/ với từ khóa 'ult_stats'
    Ví dụ:
        - backend/data/Inboard/ult_stats_Blower H-1781_Inboard (Coupling Side).csv
        - backend/data/Outboard/ult_stats_Blower H-1781_Outboard (Fan side).csv
    """
    folder = os.path.join(BASE_DIR, position)
    if not os.path.exists(folder):
        print(f"⚠️ Thư mục {folder} không tồn tại.")
        return pd.DataFrame()

    # 🔍 Tìm file chứa từ khóa "ult_stats"
    file_name = next((f for f in os.listdir(folder) if "ult_stats" in f.lower()), None)
    if not file_name:
        print(f"⚠️ Không tìm thấy file ult_stats trong {folder}")
        return pd.DataFrame()

    file_path = os.path.join(folder, file_name)
    print(f"📂 Đang đọc file: {file_path}")

    try:
        df = pd.read_csv(file_path)
        df.columns = [c.strip() for c in df.columns]

        # 🕒 Chuyển Timestamp sang datetime
        if "Timestamp" in df.columns:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")

        # 🔤 Chuẩn hóa cột Sound RMS (fix: thêm match cho "Sound(dB)")
        rms_cols_map = {}
        for col in df.columns:
            if any(keyword in col for keyword in ["Sound RMS", "Sound_RMS", "RMS", "Sound(dB)"]):
                rms_cols_map[col] = "Sound_RMS"
            elif "Sound Peak" in col:
                rms_cols_map[col] = "Sound_Peak"

        if rms_cols_map:
            df.rename(columns=rms_cols_map, inplace=True)

        # 🧹 Drop cột không cần thiết (giữ Timestamp và Sound_RMS)
        keep_cols = ["Timestamp", "Sound_RMS", "Sound_Peak"]
        available_cols = [col for col in keep_cols if col in df.columns]
        df = df[available_cols]

        # 🧹 Loại bỏ dòng thiếu Timestamp hoặc Sound_RMS
        df = df.dropna(subset=["Timestamp", "Sound_RMS"])

        print(f"✅ Đã load {len(df)} dòng dữ liệu Sound RMS từ {position}")
        return df

    except Exception as e:
        print(f"❌ Lỗi khi load dữ liệu Sound RMS: {e}")
        return pd.DataFrame()

# ===============================
# ⚙️ HÀM LOAD DANH SÁCH FILE SOUND WAVEFORM
# ===============================
def load_sound_waveform_list(position: str):
    """
    Trả về danh sách timestamp + tên file trong thư mục sound waveform tương ứng.
    Mỗi file chỉ đọc 1 dòng đầu tiên để lấy timestamp.
    """
    if position.lower() == "inboard":
        waveform_dir = os.path.join(BASE_DIR, "Inboard", "sound_waveform_in")  # Adjust nếu cần
    elif position.lower() == "outboard":
        waveform_dir = os.path.join(BASE_DIR, "Outboard", "sound_waveform_out")
    else:
        raise ValueError("Position must be 'Inboard' or 'Outboard'")

    if not os.path.exists(waveform_dir):
        print(f"⚠️ Không tìm thấy thư mục waveform tại {waveform_dir}")
        return []

    options = []
    for file in sorted(os.listdir(waveform_dir)):
        if file.endswith(".csv"):
            path = os.path.join(waveform_dir, file)
            try:
                df = pd.read_csv(path, nrows=1)
                if "Timestamp" in df.columns:
                    timestamp = str(df["Timestamp"].iloc[0])
                    if pd.notna(timestamp) and timestamp.strip() != "":
                        options.append({"label": timestamp, "value": file})
            except Exception as e:
                print(f"⚠️ Lỗi khi đọc file {file}: {e}")
                continue

    options = sorted(options, key=lambda x: x["label"])
    return options


# ===============================
# ⚙️ HÀM LOAD 1 FILE SOUND WAVEFORM
# ===============================
def load_sound_waveform_file(position: str, filename: str):
    """
    Load dữ liệu sound waveform từ 1 file cụ thể.
    Trả về DataFrame đã xử lý Timestamp, Amplitude, Time_sec.
    """
    if position.lower() == "inboard":
        waveform_dir = os.path.join(BASE_DIR, "Inboard", "sound_waveform_in")
    elif position.lower() == "outboard":
        waveform_dir = os.path.join(BASE_DIR, "Outboard", "sound_waveform_out")
    else:
        raise ValueError("Position must be 'Inboard' or 'Outboard'")

    file_path = os.path.join(waveform_dir, filename)
    if not os.path.exists(file_path):
        print(f"⚠️ Không tìm thấy file: {file_path}")
        return pd.DataFrame()

    try:
        df = pd.read_csv(file_path)
        df.columns = [c.strip() for c in df.columns]

        # Lấy Timestamp từ dòng đầu và gán cho toàn bộ
        if "Timestamp" in df.columns and len(df) > 0:
            timestamp = pd.to_datetime(df.iloc[0]["Timestamp"], errors="coerce")
            df["Timestamp"] = timestamp

        # Rename columns
        cols_map = {}
        for col in df.columns:
            if "Volts" in col:
                cols_map[col] = "Amplitude"
            elif "Time Delta (sec)" in col:
                cols_map[col] = "Time_sec"
        df.rename(columns=cols_map, inplace=True)

        # Bỏ dòng metadata (dòng đầu)
        df = df.iloc[1:].reset_index(drop=True)
        df = df.dropna(subset=["Amplitude"])
        df["Time_sec"] = pd.to_numeric(df["Time_sec"], errors="coerce")

        return df.sort_values("Time_sec").reset_index(drop=True)
    except Exception as e:
        print(f"❌ Lỗi khi đọc {file_path}: {e}")
        return pd.DataFrame()
    