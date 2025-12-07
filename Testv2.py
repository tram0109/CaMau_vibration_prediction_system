import os, json, csv, argparse, requests
from datetime import datetime, timedelta, timezone

# ===================== CONFIG =====================
BASE_URL    = "https://nanoprecisedataservices.com/data-sharing/api"
AUTH_URL    = f"{BASE_URL}/v2/auth"
AMP_URL     = f"{BASE_URL}/v2/amplitude"          # POST {"tagIdList":[...]}
GRAPHID_URL = f"{BASE_URL}/v2/graphId"           # GET  (?tagId=<id>) -> catalog (rms/speed/...)
GRAPH_POST  = f"{BASE_URL}/v2/analytics/graph"   # POST body -> fetch data (probe & fetch)

# Tag mặc định (Blower H-1781 – Outboard). Có thể truyền qua --tag hoặc ENV NANO_TAG
TAG_ID = os.getenv("NANO_TAG", "PGASdde8d2bf57124ea4b16b51b231633d0e")

# # Auth: ưu tiên token. Nếu không có/401 -> login bằng USER/PASS/ORG (ENV)

# ORG   = os.getenv("NANO_ORG", "PVGas Vietnam")
# USER  = os.getenv("NANO_USER", "")
# PASS  = os.getenv("NANO_PASS", "")
# TOKEN = os.getenv("NANO_TOKEN", "")

# HARDCODE credentials (sửa sau)
ORG   = "PVGas Vietnam"
USER  = "PVGasVietnam"  # ← THAY your_username
PASS  = "x5ana>n>n.t6p<"  # ← THAY your_password
TOKEN = ""

# Probe time-range mặc định (ngày)
PROBE_DAYS = int(os.getenv("NANO_PROBE_DAYS", "14"))

# Metric cần mapping (và alias để dò)
ALIASES = {
    "speed": ["vibration-speed", "speed", "rpm"],
    "vibration-rms": [
        "vibration-rms", "overall-rms", "overall", "overall_vibration",
        "acceleration-rms", "accel-rms", "vibration-overall"
    ],
    "vibration-waveform": [
        "vibration-waveform", "vibration-time-waveform", "vibration-raw-waveform",
        "vibration-signal", "accel-time-waveform", "acceleration-waveform"
    ],
    "sound-rms": ["sound-rms", "acoustic-rms", "ultrasound-rms", "ultrasound-overall"],
    "sound-time-waveform": [
        "sound-waveform", "sound-time-waveform", "acoustic-waveform",
        "ultrasound-waveform", "acoustic-time-series", "ultrasound-signal"
    ],
    "temperature": ["temperature", "temp"],
    "humidity": ["humidity", "relative-humidity", "rh"],
}


# ===================== HELPERS =====================
def headers(tok: str):
    h = {"accept": "application/json", "Authorization": f"Bearer {tok}"}
    if ORG: h["X-Organization"] = ORG
    return h

def login() -> str:
    if not (USER and PASS and ORG):
        raise RuntimeError("Thiếu NANO_USER/NANO_PASS/NANO_ORG để đăng nhập.")
    r = requests.post(
        AUTH_URL,
        json={"username": USER, "password": PASS, "org_name": ORG},
        headers={"Accept":"application/json","Content-Type":"application/json"},
        timeout=60
    )
    r.raise_for_status()
    tok = r.json().get("token")
    if not tok: raise RuntimeError("Auth OK nhưng phản hồi không có token.")
    print("🔑 Đăng nhập thành công, lấy token mới.")
    return tok

def ensure_token(tok: str) -> str:
    return tok or login()

def save_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print(f"💾 Saved: {path}")

def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default
    

# NEW: ghi raw text (đáp ứng mục A)
def save_text(path, text: str):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"💾 Saved: {path}")


def norm_graph_list(raw):
    """list[str|dict] -> list[{graphId,name}]"""
    out = []
    if not isinstance(raw, list): return out
    for it in raw:
        if isinstance(it, dict):
            gid  = it.get("graphId") or it.get("id") or it.get("name")
            name = it.get("name") or gid
        else:
            gid = str(it); name = gid
        if gid: out.append({"graphId": gid, "name": name})
    return out


def parse_amp_json(js, tag_id: str):
    raw = None
    if isinstance(js, dict):
        if tag_id in js: raw = js.get(tag_id)
        elif isinstance(js.get("data"), dict): raw = js["data"].get(tag_id)
        elif isinstance(js.get("data"), list): raw = js["data"]
    elif isinstance(js, list):
        raw = js
    return norm_graph_list(raw)


def parse_catalog_json(js):
    if isinstance(js, dict):
        if isinstance(js.get("data"), list): return norm_graph_list(js["data"])
        if isinstance(js.get("graphs"), list): return norm_graph_list(js["graphs"])
    if isinstance(js, list): return norm_graph_list(js)
    return []


def merge_graphs(*lists):
    merged = {}
    for lst in lists:
        for it in lst or []:
            gid = it["graphId"]; name = it.get("name") or gid
            if gid not in merged: merged[gid] = {"graphId": gid, "name": name}
            else:
                if merged[gid]["name"] in ("", gid) and name not in ("", None):
                    merged[gid]["name"] = name
    def prio(gid: str):
        if "rms" in gid: return (0, gid)
        if "speed" in gid: return (1, gid)
        return (2, gid)
    return sorted(merged.values(), key=lambda x: prio(x["graphId"]))


def now_range(days=14):
    to_dt = datetime.now(timezone.utc) - timedelta(seconds=60)
    fr_dt = to_dt - timedelta(days=days)
    return int(fr_dt.timestamp()), int(to_dt.timestamp())


def extract_points(node, out):
    """
    Kéo (timestamp, value) từ mọi layout thường gặp:
    - Dict có mảng song song: timestamps/timestamp/t/x  ~  values/value/data/y/v
    - List các điểm: [{"timestamp":..,"value":..}, ...]
    - List cặp: [[ts,val], [ts,val], ...]
    - Điểm đơn lẻ trong dict
    """

    def to_sec(ts):
        # chấp nhận int/float/str/list
        if isinstance(ts, list) and ts:
            return to_sec(ts[0])
        if isinstance(ts, (int, float)):
            ts = int(ts)
            return ts if ts < 10**12 else ts // 1000
        if isinstance(ts, str):
            try:
                x = float(ts)
                x = int(x)
                return x if x < 10**12 else x // 1000
            except Exception:
                return None
        return None

    def add(ts, val):
        s = to_sec(ts)
        if s is not None and val is not None:
            out.append((s, val))

    if isinstance(node, dict):
        # 1) Mảng song song
        ts_key = next((k for k in ("timestamps","timestamp","times","t","x") if k in node and isinstance(node[k], list)), None)
        v_key  = next((k for k in ("values","value","data","y","v") if k in node and isinstance(node[k], list)), None)
        if ts_key and v_key:
            ts_arr, v_arr = node[ts_key], node[v_key]
            if len(ts_arr) == len(v_arr):
                for t, v in zip(ts_arr, v_arr):
                    add(t, v)

        # 2) List điểm nằm trong các key phổ biến
        for pk in ("points","series","data","values"):
            if pk in node and isinstance(node[pk], list):
                for it in node[pk]:
                    extract_points(it, out)

        # 3) Điểm đơn lẻ (scalar)
        ts = node.get("timestamp") or node.get("time") or node.get("t") or node.get("x")
        val = node.get("value") or node.get("v") or node.get("y") or node.get("data")
        if ts is not None and not isinstance(ts, list) and val is not None and not isinstance(val, list):
            add(ts, val)

        # 4) Đệ quy các nhánh con
        for v in node.values():
            if isinstance(v, (dict, list)):
                extract_points(v, out)

    elif isinstance(node, list):
        for it in node:
            # 5) List-cặp [ts,val]
            if isinstance(it, (list, tuple)) and len(it) >= 2:
                add(it[0], it[1])
            else:
                extract_points(it, out)


# ===================== PROBE (NEW, mục A) =====================
def probe_graph(tag_id: str, token: str, graph_id: str, t_from: int, t_to: int, out_prefix: str):
    body = {
        "tagIdList": [tag_id],
        "graphId": graph_id,
        "timestampFrom": t_from,
        "timestampTo": t_to,
        "domain": "time",
    }
    r = requests.post(GRAPH_POST, headers=headers(token), json=body, timeout=120)
    if r.status_code == 401:
        token = login()
        r = requests.post(GRAPH_POST, headers=headers(token), json=body, timeout=120)

    raw_path = f"{out_prefix}__probe_{graph_id}.json"
    try:
        save_text(raw_path, r.text)
    except Exception:
        pass

    reason = None
    pts = []
    if 200 <= r.status_code < 300:
        try:
            js = r.json()
            extract_points(js, pts)
            if not pts:
                reason = "no_points_extracted"
        except Exception:
            reason = "json_parse_error"
    elif 400 <= r.status_code < 500:
        reason = f"http_{r.status_code}"
    else:
        reason = f"http_{r.status_code}"

    return {"status": r.status_code, "points": len(pts), "reason": reason, "token": token}


# ===================== DISCOVER =====================
def discover_all_graphs(tag_id: str, out_prefix: str, token: str) -> dict:
    """Trả về {'amplitude': [...], 'catalog': [...], 'all': [...]}"""
    token = ensure_token(token)

    # 1) amplitude
    r = requests.post(AMP_URL, headers=headers(token), json={"tagIdList":[tag_id]}, timeout=60)
    if r.status_code == 401:
        token = login()
        r = requests.post(AMP_URL, headers=headers(token), json={"tagIdList":[tag_id]}, timeout=60)
    r.raise_for_status()
    amp_list = parse_amp_json(r.json(), tag_id)
    save_json(f"{out_prefix}_graphs_amplitude.json", {"tagId": tag_id, "graphs": amp_list})
    print(f"✅ AMPLITUDE graphs: {len(amp_list)}")

    # 2) catalog qua /v2/graphId
    r2 = requests.get(f"{GRAPHID_URL}?tagId={tag_id}", headers=headers(token), timeout=60)
    if r2.status_code in (400,404,405):
        r2 = requests.get(GRAPHID_URL, headers=headers(token), timeout=60)
    cat_list = []
    if r2.status_code == 200:
        cat_list = parse_catalog_json(r2.json())
        save_json(f"{out_prefix}_graphs_catalog.json", {"tagId": tag_id, "graphs": cat_list, "source": "/v2/graphId"})
        print(f"✅ CATALOG graphs: {len(cat_list)} (/v2/graphId)")
    else:
        print(f"ℹ️ Catalog /v2/graphId không khả dụng ({r2.status_code}). Sẽ dùng probe alias.")

    # 3) fallback probe alias (chỉ thêm nếu catalog thiếu)
    have_ids = {g["graphId"] for g in cat_list}
    need_probe = not ({"vibration-rms","vibration-speed"} & have_ids)
    probed = []
    if need_probe:
        t_from, t_to = now_range(PROBE_DAYS)
        for metric, names in ALIASES.items():
            if any(n in have_ids for n in names):
                continue
            for name in names:
                body = {
                    "tagIdList": [tag_id],
                    "graphId": name,
                    "timestampFrom": t_from,
                    "timestampTo": t_to,
                    "domain": "time",
                }
                r3 = requests.post(GRAPH_POST, headers=headers(token), json=body, timeout=60)
                if r3.status_code == 401:
                    token = login()
                    r3 = requests.post(GRAPH_POST, headers=headers(token), json=body, timeout=60)
                if r3.status_code == 200:
                    probed.append({"graphId": name, "name": name})
                    print(f"🟢 Probe OK: {name}")
                    break
        if probed:
            save_json(f"{out_prefix}_graphs_probe.json", {"tagId": tag_id, "graphs": probed})

    all_graphs = merge_graphs(amp_list, cat_list, probed)
    save_json(f"{out_prefix}_graphs_all.json", {"tagId": tag_id, "graphs": all_graphs})
    print(f"🎯 TỔNG HỢP: {len(all_graphs)} graph (amplitude + catalog + probe).")

    # NEW (mục D): kiểm tra nhanh graph có data thật sự (24h)
    t_from_chk, t_to_chk = now_range(1)
    has_data = []
    for g in all_graphs:
        pr = probe_graph(tag_id, token, g["graphId"], t_from_chk, t_to_chk, out_prefix)
        if 200 <= pr["status"] < 300 and pr["points"] > 0:
            has_data.append(g["graphId"])
    save_json(f"{out_prefix}_graphs_with_data_24h.json", {"tagId": tag_id, "graphs": has_data})
    print(f"🧪 Có dữ liệu (24h gần nhất): {len(has_data)} / {len(all_graphs)}")

    return {"amplitude": amp_list, "catalog": cat_list, "all": all_graphs, "token": token}


# ===================== BUILD MAPPING (UPDATED, mục B) =====================
def build_mapping_from_alias(tag_id: str, token: str) -> dict:
    """Dò đúng 7 metric trực tiếp từ sensor: 
       speed, vibration-rms, vibration-waveform, sound-rms, sound-time-waveform, temperature, humidity.
       Chỉ nhận alias có >=1 điểm; kèm diagnostics.
    """
    token = ensure_token(token)
    t_from, t_to = now_range(PROBE_DAYS)
    out_prefix = f"tag_{tag_id}"

    # Bảo đảm thứ tự & chỉ 7 metric mong muốn
    desired_order = [
        "speed",
        "vibration-rms",
        "vibration-waveform",
        "sound-rms",
        "sound-time-waveform",
        "temperature",
        "humidity",
    ]

    found = {}
    diag = {}

    for metric in desired_order:
        names = ALIASES.get(metric, [])
        print(f"\n🔎 Dò metric: {metric}")
        chosen = None
        for name in names:
            pr = probe_graph(tag_id, token, name, t_from, t_to, out_prefix)
            token = pr["token"]
            stat = f"{pr['status']}"
            info = {"status": pr["status"], "points": pr["points"], "reason": pr["reason"]}
            diag.setdefault(metric, {})[name] = info

            if 200 <= pr["status"] < 300 and pr["points"] > 0:
                print(f"  🟢 OK (points={pr['points']}): {name}")
                chosen = name
                break
            else:
                rsn = pr["reason"] or "no_reason"
                print(f"  🔸 Skip {name} -> {stat} ({rsn})")
        if chosen:
            found[metric] = chosen
        else:
            print(f"  ❌ Không tìm thấy data cho '{metric}' trong khoảng probe. Xem {out_prefix}_mapping_diagnostics.json để biết lý do.")

    save_json(f"{out_prefix}_mapping_diagnostics.json", {"tagId": tag_id, "diagnostics": diag})
    return {"found": found, "token": token}


# ===================== FETCH (UPDATED, mục C) =====================
def to_epoch(s):
    dt = datetime.fromisoformat(s.strip().rstrip("Z"))
    if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def fetch_with_mapping(tag_id: str, token: str, mapping_path: str, from_ts: str, to_ts: str, out_csv: str):
    token = ensure_token(token)
    with open(mapping_path, "r", encoding="utf-8") as f:
        mp = json.load(f).get("found", {})

    t_from = to_epoch(from_ts)
    t_to   = to_epoch(to_ts)

    rows = []
    skipped = []
    for metric, gid in mp.items():
        body = {
            "tagIdList": [tag_id],
            "graphId": gid,
            "timestampFrom": t_from,
            "timestampTo": t_to,
            "domain": "time",
        }
        r = requests.post(GRAPH_POST, headers=headers(token), json=body, timeout=120)
        if r.status_code == 401:
            token = login()
            r = requests.post(GRAPH_POST, headers=headers(token), json=body, timeout=120)

        print(f"{metric:22s} ({gid}) ->", r.status_code)
        if not (200 <= r.status_code < 300):
            print(f"  ⚠️  Bỏ qua {metric}: HTTP {r.status_code}")
            skipped.append((metric, gid, f"http_{r.status_code}"))
            continue

        js = r.json()
        pts = []
        extract_points(js, pts)
        if not pts:
            print(f"  ⚠️  Bỏ qua {metric}: không trích được điểm trong khoảng thời gian.")
            skipped.append((metric, gid, "no_points_extracted"))
            continue

        for ts, val in pts:
            rows.append({
                "Metric": metric,
                "GraphId": gid,
                "Timestamp": datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                "Value": val
            })

    # Ghi CSV an toàn (né PermissionError)
    try:
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["Metric","GraphId","Timestamp","Value"])
            w.writeheader(); w.writerows(rows)
        print(f"\n✅ Xuất {out_csv} với {len(rows)} dòng. Bỏ qua {len(skipped)} metric.")
    except PermissionError:
        ts_suffix = datetime.now().strftime("%Y%m%d_%H%M%S")
        alt = out_csv.replace(".csv", f"_{ts_suffix}.csv")
        with open(alt, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["Metric","GraphId","Timestamp","Value"])
            w.writeheader(); w.writerows(rows)
        print(f"\n⚠️  File đang bị khóa (PermissionError). Đã lưu tạm: {alt} với {len(rows)} dòng. Bỏ qua {len(skipped)} metric.")


# ===================== CLI =====================
def main():
    parser = argparse.ArgumentParser(description="NanoPrecise Graph Tool (discover + mapping + fetch)")
    parser.add_argument("--tag", default=TAG_ID, help="TagId (mặc định lấy từ ENV NANO_TAG)")
    parser.add_argument("--from", dest="from_ts", default="2025-10-01 00:00+07:00", help="FROM ISO (vd 2025-10-01 00:00+07:00)")
    parser.add_argument("--to",   dest="to_ts",   default="2025-10-15 03:00+07:00", help="TO ISO")
    parser.add_argument("--out-prefix", default=None, help="Prefix file JSON output (mặc định: tag_<TAG>)")
    parser.add_argument("--mapping", default=None, help="Đường dẫn mapping json (mặc định: graph_map_<TAG>.json)")
    parser.add_argument("--out-csv", default=None, help="Tên file CSV xuất (mặc định: <TAG>_metrics.csv)")
    parser.add_argument("--mode", choices=["discover","fetch","both"], default="both", help="Chế độ chạy")
    args = parser.parse_args()

    tag_id = args.tag
    out_prefix = args.out_prefix or f"tag_{tag_id}"
    mapping_path = args.mapping or f"graph_map_{tag_id}.json"
    out_csv = args.out_csv or f"{tag_id}_metrics.csv"

    # DISCOVER
    if args.mode in ("discover","both"):
        res = discover_all_graphs(tag_id, out_prefix, TOKEN)
        # build mapping 7 metric (chỉ nhận alias có data)
        m = build_mapping_from_alias(tag_id, res["token"])
        save_json(mapping_path, {
            "tagId": tag_id,
            "organization": ORG,
            "found": m["found"],
            "tested_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        print(f"🧭 Mapping 7 metric đã lưu: {mapping_path}")

    # FETCH
    if args.mode in ("fetch","both"):
        fetch_with_mapping(tag_id, TOKEN, mapping_path, args.from_ts, args.to_ts, out_csv)


if __name__ == "__main__":
    main()
