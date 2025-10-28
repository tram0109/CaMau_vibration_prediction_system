import os
import pandas as pd
from backend.database.database_setup import engine

# ======================================================
# 🧩 HÀM XÁC ĐỊNH LOẠI FILE / CẢM BIẾN
# ======================================================
def detect_sensor_type(filename: str):
    name = filename.lower()
    if any(x in name for x in ["rms", "vib", "waveform", "spectrum", "fft"]):
        return "vibration"
    elif any(x in name for x in ["temp", "temperature"]):
        return "temperature"
    elif any(x in name for x in ["humi", "humidity"]):
        return "humidity"
    elif any(x in name for x in ["sound", "ult"]):
        return "sound"
    elif any(x in name for x in ["flow", "speed", "rpm"]):
        return "speed"
    else:
        return "unknown"


# ======================================================
# 🧠 HÀM CHUẨN HÓA DATAFRAME
# ======================================================
def normalize_dataframe(df: pd.DataFrame):
    # Chuẩn hóa tên cột
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Tìm cột thời gian
    ts_col = next(
        (c for c in df.columns if "time" in c or "timestamp" in c or "date" in c),
        None,
    )
    if ts_col is None:
        print("⚠️  Không tìm thấy cột thời gian trong file, bỏ qua.")
        return None, None

    # Bỏ qua cột thời gian khi melt
    id_vars = [ts_col]
    df_melted = df.melt(id_vars=id_vars, var_name="key", value_name="value")

    # Chuẩn hóa cột timestamp
    df_melted["timestamp"] = pd.to_datetime(df_melted[ts_col], errors="coerce")
    df_melted.drop(columns=[ts_col], inplace=True, errors="ignore")

    return df_melted, ts_col


# ======================================================
# 💾 LƯU DATAFRAME VÀO DATABASE
# ======================================================
def save_to_db(df: pd.DataFrame):
    try:
        with engine.begin() as conn:
            df.to_sql("sensor_data", con=conn, if_exists="append", index=False)
        print(f"✅  Đã lưu {len(df)} dòng vào bảng sensor_data")
    except Exception as e:
        print(f"❌  Lỗi khi lưu dữ liệu: {e}")


# ======================================================
# 📦 XỬ LÝ TỪNG FILE CẢM BIẾN
# ======================================================
def import_flexible_data(file_path: str):
    filename = os.path.basename(file_path)
    print(f"\n📄  Đang đọc file: {filename}")

    # Đọc file CSV linh hoạt
    try:
        df = pd.read_csv(file_path, encoding="utf-8", on_bad_lines="skip")
    except Exception:
        try:
            df = pd.read_csv(file_path, encoding="latin1", on_bad_lines="skip")
        except Exception as e:
            print(f"❌  Không đọc được file {filename}: {e}")
            return

    # Chuẩn hóa cột và dữ liệu
    df_melted, ts_col = normalize_dataframe(df)
    if df_melted is None:
        return

    # Xác định metadata từ tên file
    name_parts = filename.replace(".csv", "").split("_")
    equipment = next((p for p in name_parts if "blower" in p.lower()), "Unknown")
    position = next(
        (p for p in name_parts if "inboard" in p.lower() or "outboard" in p.lower()),
        "Unknown",
    )
    sensor_type = detect_sensor_type(filename)

    # Gắn thêm metadata
    df_melted["equipment_name"] = equipment
    df_melted["position"] = position
    df_melted["sensor_type"] = sensor_type
    df_melted["unit"] = None  # Có thể tách thêm đơn vị sau này

    # Lưu vào database
    save_to_db(df_melted)


# ======================================================
# 🔁 QUÉT TOÀN BỘ THƯ MỤC DATA
# ======================================================
def import_all_flexible(data_dir="backend/data"):
    abs_dir = os.path.abspath(data_dir)
    print(f"🔍  Đang quét thư mục: {abs_dir}")

    if not os.path.exists(abs_dir):
        print("⚠️  Thư mục dữ liệu không tồn tại!")
        return

    csv_files = [f for f in os.listdir(abs_dir) if f.lower().endswith(".csv")]
    print(f"📦  Số file CSV tìm thấy: {len(csv_files)}")

    for root, _, files in os.walk(data_dir):
        for f in files:
            if f.lower().endswith(".csv"):
                file_path = os.path.join(root, f)
                import_flexible_data(file_path)
    print("\n🎉  Hoàn tất import toàn bộ dữ liệu!")



# ======================================================
# ▶️  CHẠY TRỰC TIẾP
# ======================================================
if __name__ == "__main__":
    import_all_flexible()
