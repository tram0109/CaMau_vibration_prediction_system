# Test.py  (robust probe + scope + generic parser + Streamlit UI)

import os, json, csv, time, io
from datetime import datetime, timezone
import requests

API_ROOT  = "https://nanoprecisedataservices.com/data-sharing/api"
AUTH_URL  = f"{API_ROOT}/v2/auth"
GRAPH_URL = f"{API_ROOT}/v2/analytics/graph"
AMP_URL   = f"{API_ROOT}/v2/amplitude"

# ====== YOUR INPUTS (defaults) ======
TAG_IDS = [
    "PGASdde8d2bf57124ea4b16b51b231633d0e",  # Outboard (Fan side)
    # "PGASc38656fcb104465cad8e5c8c1aa754ed",  # Inboard (Coupling Side) nếu cần
]

# Khung giờ (local có TZ) -> server cần epoch giây
FROM_TS = "2025-10-01 00:00+07:00"
TO_TS   = "2025-10-15 03:00+07:00"

# Scope (bạn đưa từ asset JSON)
SCOPE = {
    "companyCode": "PGAS",
    "plantId": 100000000450,
    "machineId": 200000003529,
    "equipmentId": 300000001728,
    "componentId": 400000006118,
}

ORG  = os.getenv("NANO_ORG", "PVGas Vietnam")
USER = os.getenv("NANO_USER")
PASS = os.getenv("NANO_PASS")

OUTPUT_CSV = "H-1781_RMS.csv"


# ====== helpers ======
def to_seconds(ts: str) -> int:
    s = ts.strip().rstrip("Z")
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp())

def epoch_to_str(ts: int) -> str:
    if ts > 10**12: ts = ts/1000.0
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

def save_json(name: str, data):
    with open(name, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# generic extractor: tìm (timestamp,value) theo mọi layout thường gặp
def extract_points(node):
    out = []

    def to_ms_or_s(x):
        try:
            t = int(x)
        except Exception:
            return None
        # server hay trả giây; nếu là ms thì normalize
        return int(t if t < 10**12 else t // 1000)

    def rec(n):
        # case 1: mảng song song
        if isinstance(n, dict):
            # timestamps / values
            ts_arr = None
            val_arr = None
            for tk in ("timestamps","timestamp","times","t","x"):
                if tk in n and isinstance(n[tk], list):
                    ts_arr = n[tk]; break
            for vk in ("values","value","data","y","v"):
                if vk in n and isinstance(n[vk], list):
                    val_arr = n[vk]; break
            if isinstance(ts_arr, list) and isinstance(val_arr, list):
                if len(ts_arr) == len(val_arr) and len(ts_arr) > 0:
                    for t,v in zip(ts_arr, val_arr):
                        tt = to_ms_or_s(t)
                        if tt is not None:
                            out.append((tt, v))

            # case 2: list các object points
            for pk in ("points","data","values","series"):
                if pk in n and isinstance(n[pk], list):
                    for it in n[pk]:
                        if isinstance(it, dict):
                            t = it.get("timestamp") or it.get("time") or it.get("t") or it.get("x")
                            v = it.get("value") or it.get("v") or it.get("y") or it.get("data")
                            tt = to_ms_or_s(t)
                            if tt is not None and v is not None:
                                out.append((tt, v))

            # đệ quy xuống
            for v in n.values():
                rec(v)

        elif isinstance(n, list):
            # case 3: list cặp [ts, val]
            for it in n:
                if isinstance(it, (list,tuple)) and len(it) >= 2:
                    tt = to_ms_or_s(it[0])
                    if tt is not None:
                        out.append((tt, it[1]))
                else:
                    rec(it)

    rec(node)
    return out


# ====== client ======
class NP:
    def __init__(self, u, p, org):
        self.u, self.p, self.org = u, p, org
        self.s = requests.Session()
        self.token = None

    def login(self):
        r = self.s.post(
            AUTH_URL,
            json={"username": self.u, "password": self.p, "org_name": self.org},
            headers={"Accept":"application/json","Content-Type":"application/json"},
            timeout=60
        )
        print("[LOGIN]", r.status_code)
        r.raise_for_status()
        self.token = r.json().get("token")
        if not self.token:
            raise RuntimeError("Auth OK nhưng không có token")

    def h(self):
        return {"Authorization": f"Bearer {self.token}",
                "Accept": "application/json",
                "X-Organization": self.org}

    def amplitude_graphs(self, tag_ids):
        r = self.s.post(AMP_URL, headers=self.h(), json={"tagIdList": tag_ids}, timeout=60)
        print("[AMP] ->", r.status_code)
        r.raise_for_status()
        data = r.json()
        save_json("probe_amplitude_list.json", data)
        return data

    def post_graph(self, body):
        r = self.s.post(GRAPH_URL, headers=self.h(), json=body, timeout=120)
        return r


# ====== core fetch (tách riêng để dùng cho cả CLI & UI) ======
def fetch_points(user, pwd, org, tag_ids, t_from_s, t_to_s, scope_dict, save_probe_json=True, console_log=True):
    logs = []
    def log(*args):
        msg = " ".join(str(a) for a in args)
        logs.append(msg)
        if console_log:
            print(msg)

    now_s = int(time.time())
    if t_to_s > now_s:
        t_to_s = now_s - 60
    log(f"[TIME] seconds: {t_from_s} → {t_to_s}")

    c = NP(user, pwd, org)
    c.login()
    log("[AUTH] token:", "OK" if c.token else "NONE")

    gid_map = c.amplitude_graphs(tag_ids)
    if save_probe_json:
        save_json("probe_amplitude_list.json", gid_map)

    all_rows = []
    total_graphs = 0

    for tag in tag_ids:
        graphs = gid_map.get(tag, [])
        total_graphs += len(graphs)
        log(f"\n=== TAG {tag} ({len(graphs)} amplitude graphs) ===")
        for gid in graphs:
            # ----- thử 1: body tối giản -----
            body_min = {
                "tagIdList":[tag],
                "graphId": gid,
                "timestampFrom": t_from_s,
                "timestampTo": t_to_s
            }
            r1 = c.post_graph(body_min)
            log(f"[GRAPH:min] {gid} -> {r1.status_code}")
            data1 = None
            if r1.status_code == 200:
                try:
                    data1 = r1.json()
                    if save_probe_json:
                        save_json(f"probe_{tag}_{gid}_min.json".replace("/","_"), data1)
                except Exception:
                    data1 = None

            # ----- thử 2: body kèm scope + domain -----
            body_sc = {
                "tagIdList":[tag],
                "graphId": gid,
                "timestampFrom": t_from_s,
                "timestampTo": t_to_s,
                "domain": "time",
                **scope_dict
            }
            r2 = c.post_graph(body_sc)
            log(f"[GRAPH:sc ] {gid} -> {r2.status_code}")
            data2 = None
            if r2.status_code == 200:
                try:
                    data2 = r2.json()
                    if save_probe_json:
                        save_json(f"probe_{tag}_{gid}_scope.json".replace("/","_"), data2)
                except Exception:
                    data2 = None

            # ---- trích điểm từ cả hai phản hồi ----
            picked = 0
            for label, data in (("min", data1), ("scope", data2)):
                if data is None:
                    continue
                pts = extract_points(data)
                if pts:
                    for ts, val in pts:
                        all_rows.append({
                            "TagId": tag,
                            "GraphId": gid,
                            "Variant": label,
                            "Timestamp": epoch_to_str(ts),
                            "Value": val
                        })
                    log(f"  → {gid} ({label}): {len(pts)} điểm")
                    picked = len(pts)
                    break  # đã có dữ liệu, khỏi thử thêm
            if picked == 0:
                log(f"  → {gid}: không trích được điểm")

    return all_rows, logs, total_graphs


# ====== CLI main (giữ nguyên hành vi) ======
def main():
    if not USER or not PASS:
        raise SystemExit("Thiếu NANO_USER/NANO_PASS. Dùng setx rồi mở terminal mới.")

    t_from = to_seconds(FROM_TS)
    t_to   = to_seconds(TO_TS)

    all_rows, logs, total_graphs = fetch_points(
        USER, PASS, ORG, TAG_IDS, t_from, t_to, SCOPE, save_probe_json=True, console_log=True
    )

    if not all_rows:
        print("\n❌ Không thu được điểm nào. Mở các file probe_*_min.json / probe_*_scope.json để xem layout.")
        return

    # ghi CSV
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["TagId","GraphId","Variant","Timestamp","Value"])
        w.writeheader()
        w.writerows(all_rows)

    print(f"\n✅ Xuất {OUTPUT_CSV} với {len(all_rows)} dòng.")
    print(f"🧮 Tổng số graph duyệt: {total_graphs}")


# ====== Streamlit UI ======
def main_ui():
    import pandas as pd
    import streamlit as st

    st.set_page_config(page_title="NanoPrecise Probe Viewer", layout="wide")
    st.title("🔌 NanoPrecise • Probe & Graph Viewer")

    with st.sidebar:
        st.markdown("### 🧩 Cấu hình kết nối")
        org = st.text_input("Organization", value=ORG or "", placeholder="VD: PVGas Vietnam")
        # Cho phép dùng ENV hoặc nhập tay
        use_env = st.toggle("Dùng biến môi trường cho USER/PASS", value=True)
        if use_env:
            user = os.getenv("NANO_USER") or ""
            pwd  = os.getenv("NANO_PASS") or ""
            st.text_input("Username (ENV NANO_USER)", value="(đang lấy từ ENV)", disabled=True)
            st.text_input("Password (ENV NANO_PASS)", value="(ẩn)", type="password", disabled=True)
        else:
            user = st.text_input("Username", value=USER or "")
            pwd  = st.text_input("Password", value=PASS or "", type="password")

        st.markdown("---")
        st.markdown("### ⏱️ Khung thời gian")
        from_ts = st.text_input("FROM_TS (ISO)", value=FROM_TS)
        to_ts   = st.text_input("TO_TS (ISO)",   value=TO_TS)

        st.markdown("---")
        st.markdown("### 🏷️ Tag IDs")
        tags_raw = st.text_area("Danh sách TagId (mỗi dòng một TagId)", value="\n".join(TAG_IDS))
        tag_ids = [t.strip() for t in tags_raw.splitlines() if t.strip()]

        st.markdown("---")
        st.markdown("### 🧭 Scope")
        colA, colB = st.columns(2)
        with colA:
            companyCode = st.text_input("companyCode", value=str(SCOPE.get("companyCode","")))
            plantId     = st.text_input("plantId",     value=str(SCOPE.get("plantId","")))
            machineId   = st.text_input("machineId",   value=str(SCOPE.get("machineId","")))
        with colB:
            equipmentId = st.text_input("equipmentId", value=str(SCOPE.get("equipmentId","")))
            componentId = st.text_input("componentId", value=str(SCOPE.get("componentId","")))
            output_csv  = st.text_input("Tên file CSV xuất", value=OUTPUT_CSV)

        scope_dict = {
            "companyCode": companyCode if companyCode else None,
            "plantId": int(plantId) if str(plantId).isdigit() else plantId,
            "machineId": int(machineId) if str(machineId).isdigit() else machineId,
            "equipmentId": int(equipmentId) if str(equipmentId).isdigit() else equipmentId,
            "componentId": int(componentId) if str(componentId).isdigit() else componentId,
        }
        # loại None
        scope_dict = {k:v for k,v in scope_dict.items() if v not in (None, "")}

        st.markdown("---")
        run_btn = st.button("🚀 Kết nối & Lấy dữ liệu", use_container_width=True)

    st.markdown("### 📡 Trạng thái kết nối & cấu hình")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Org", org or "—")
    c2.metric("User", "(ENV)" if use_env else (user or "—"))
    c3.metric("FROM", from_ts)
    c4.metric("TO", to_ts)

    if run_btn:
        try:
            t_from = to_seconds(from_ts)
            t_to   = to_seconds(to_ts)
        except Exception as e:
            st.error(f"❌ Lỗi định dạng thời gian: {e}")
            st.stop()

        if not (user and pwd and org):
            st.error("❌ Thiếu thông tin đăng nhập hoặc tổ chức.")
            st.stop()

        with st.status("Đang gọi API, trích xuất và tổng hợp dữ liệu…", expanded=True) as status:
            try:
                all_rows, logs, total_graphs = fetch_points(
                    user, pwd, org, tag_ids, t_from, t_to, scope_dict,
                    save_probe_json=True, console_log=False
                )
                status.update(label="Hoàn tất gọi API.", state="complete")
            except Exception as e:
                st.error(f"❌ Lỗi khi lấy dữ liệu: {e}")
                st.stop()

        st.markdown("#### 📝 Log")
        st.code("\n".join(logs[-500:]), language="bash")

        if not all_rows:
            st.warning("Không thu được điểm nào. Hãy kiểm tra lại TAG/Scope/Khung thời gian, hoặc mở các file probe_* để xem layout.")
            return

        # Hiển thị bảng
        df = pd.DataFrame(all_rows)
        st.markdown("### 📊 Bảng dữ liệu trích xuất")
        st.dataframe(df, use_container_width=True, height=480)

        # KPI nhanh
        st.markdown("### 📈 Thống kê nhanh")
        k1, k2, k3 = st.columns(3)
        k1.metric("Số dòng", f"{len(df):,}")
        k2.metric("Số graph duyệt", f"{total_graphs:,}")
        k3.metric("Số Tag", f"{len(tag_ids):,}")

        # Tải CSV
        csv_buf = io.StringIO()
        df.to_csv(csv_buf, index=False, encoding="utf-8")
        st.download_button(
            "💾 Tải CSV",
            data=csv_buf.getvalue().encode("utf-8"),
            file_name=output_csv,
            mime="text/csv",
            use_container_width=True
        )

        # Nhóm theo Tag/Graph để người dùng duyệt nhanh
        st.markdown("### 🔎 Duyệt theo Tag/Graph")
        with st.expander("Mở danh sách"):
            for tag in sorted(df["TagId"].unique()):
                sub = df[df["TagId"] == tag]
                st.markdown(f"**Tag:** `{tag}` — {len(sub)} điểm")
                graphs = sorted(sub["GraphId"].unique())
                for gid in graphs:
                    sub2 = sub[sub["GraphId"] == gid]
                    st.markdown(f"- Graph **{gid}** ({len(sub2)} điểm), Variant: {', '.join(sorted(sub2['Variant'].unique()))}")

    else:
        st.info("Nhấn **Kết nối & Lấy dữ liệu** ở sidebar để bắt đầu.")

def csv_ui(csv_path="H-1781_RMS.csv"):
    import os, io
    import pandas as pd
    import streamlit as st

    # ===== UI tối giản, không sidebar =====
    st.set_page_config(page_title="Dữ liệu kết nối từ API", layout="wide")
    st.title("🔌 Dữ liệu kết nối từ API")

    # (tuỳ chọn) hiện tên file nguồn dạng nhỏ ở góc
    st.caption(f"Nguồn hiện tại: `{csv_path}`")

    # ===== Load CSV cố định =====
    if not os.path.exists(csv_path):
        st.error(f"Không tìm thấy file: {csv_path}")
        st.stop()

    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        st.error(f"Không đọc được {csv_path}: {e}")
        st.stop()

    # Chuẩn hoá Timestamp nếu có
    if "Timestamp" in df.columns:
        try:
            df["Timestamp"] = pd.to_datetime(df["Timestamp"])
        except Exception:
            pass

    st.success(f"Đã nạp {len(df):,} dòng.")
    st.dataframe(df, use_container_width=True, height=480)

    # Biểu đồ theo thời gian (nếu có cột)
    st.subheader("📈 Biểu đồ")
    if {"Timestamp", "Value"}.issubset(df.columns):
        f2 = df.sort_values("Timestamp")
        st.line_chart(f2.set_index("Timestamp")["Value"])
    else:
        st.info("Cần có cột Timestamp và Value để vẽ line chart.")

    # Nút tải CSV sau lọc (hiện đang không lọc, giữ cho tiện)
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False, encoding="utf-8")
    st.download_button(
        "💾 Tải toàn bộ dữ liệu",
        data=csv_buf.getvalue().encode("utf-8"),
        file_name=os.path.basename(csv_path),
        mime="text/csv",
        use_container_width=True
    )



if __name__ == "__main__":
    import sys

    # Chọn chế độ bằng cờ dòng lệnh, tuyệt đối không bootstrap Streamlit lồng nhau
    args = [a.lower() for a in sys.argv[1:]]

    if "--cli" in args:
        # Chạy: python Test.py --cli  -> chế độ CLI xuất CSV (gọi API)
        main()
    elif "--ui" in args:
        # Chạy: streamlit run Test.py -- --ui  -> giao diện gọi API
        # (hoặc: python Test.py --ui  rồi in hướng dẫn)
        try:
            # Nếu gọi bằng streamlit run, khối này sẽ render bình thường
            main_ui()
        except Exception as e:
            print("Hãy chạy giao diện bằng:  streamlit run Test.py -- --ui")
            print("Lỗi:", e)
    else:
        # Mặc định: giao diện đọc CSV (ổn định, không cần API)
        # Chạy: streamlit run Test.py
        csv_ui()
