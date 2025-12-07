# import dash
# from dash import html, dcc, Input, Output, State, no_update
# import plotly.graph_objects as go
# import pandas as pd
# import dash_bootstrap_components as dbc
# from components.sound_interface import get_sound_layout
# from backend.utils.data_loader import load_sound_waveform_list, load_sound_waveform_file


# dash.register_page(__name__, path="/sound/waveform")

# PAGE_NAME = "Sound Waveform"

# # ==============================================================
# # 🎨 GIAO DIỆN
# # ==============================================================
# layout = html.Div(
#     [
#         get_sound_layout(),  # sidebar + dropdown position

#         # Store để lưu dữ liệu waveform
#         dcc.Store(id="sound-waveform-data", storage_type="memory"),

#         # ===== Header (Dropdown thời gian + Title + Download) =====
#         dbc.Row(
#             [
#                 dbc.Col(
#                     html.Div(
#                         [
#                             html.Label(
#                                 "THỜI GIAN ĐO",
#                                 style={
#                                     "fontWeight": "600",
#                                     "color": "white",
#                                     "fontSize": "14px",
#                                     "marginBottom": "6px",
#                                     "textAlign": "center",
#                                     "letterSpacing": "0.6px",
#                                 },
#                             ),
#                             dcc.Dropdown(
#                                 id="sound-waveform-date-dropdown",
#                                 placeholder="Chọn thời gian đo...",
#                                 clearable=False,
#                                 style={
#                                     "borderRadius": "10px",
#                                     "padding": "0px 10px",
#                                     "fontSize": "15px",
#                                     "fontWeight": "500",
#                                     "outline": "none",
#                                     "height": "44px",
#                                     "width": "240px",
#                                     "textAlign": "center",
#                                 },
#                                 className="shadow-sm",
#                             ),
#                         ],
#                         style={
#                             "display": "flex",
#                             "flexDirection": "column",
#                             "alignItems": "center",
#                             "justifyContent": "center",
#                             "height": "100%"
#                         },
#                     ),
#                     width="auto",
#                 ),

#                 dbc.Col(
#                     html.H4(
#                         id="sound-waveform-chart-title",
#                         children="🔊 Sound Waveform",
#                         style={
#                             "textAlign": "center",
#                             "fontWeight": "600",
#                             "color": "white",
#                             "margin": "0",
#                             "fontSize": "20px",
#                         },
#                     ),
#                     width=6,
#                     style={"display": "flex", "alignItems": "center", "justifyContent": "center"},
#                 ),

#                 dbc.Col(
#                     html.Button(
#                         "⬇️",
#                         id="sound-waveform-download-btn",
#                         n_clicks=0,
#                         style={
#                             "backgroundColor": "#0074D9",
#                             "color": "white",
#                             "border": "none",
#                             "borderRadius": "8px",
#                             "padding": "6px 14px",
#                             "cursor": "pointer",
#                             "fontWeight": "500",
#                             "height": "38px",
#                         },
#                     ),
#                     width=3,
#                     style={"textAlign": "right"},
#                 ),
#             ],
#             align="center",
#             style={
#                 "padding": "10px 20px",
#                 "backgroundColor": "#4682B4",
#                 "borderRadius": "8px",
#                 "marginBottom": "15px",
#                 "display": "flex",
#                 "alignItems": "center",
#             },
#         ),

#         # ===== Biểu đồ =====
#         dbc.Row(
#             [
#                 dbc.Col(
#                     dcc.Graph(id="sound-waveform-plot", style={"height": "600px"}),
#                     width=12,
#                 ),
#             ],
#             style={
#                 "backgroundColor": "#F8FAFD",
#                 "padding": "15px",
#                 "borderRadius": "10px",
#                 "boxShadow": "0 1px 4px rgba(0,0,0,0.05)",
#             },
#         ),

#         dcc.Download(id="sound-waveform-download-data"),
#     ],
#     style={
#         "marginLeft": "40px",
#         "marginTop": "40px",
#         "paddingRight": "20px",
#         "paddingBottom": "20px",
#         "backgroundColor": "#F8FAFD",
#         "minHeight": "100vh",
#     },
# )

# # ==============================================================
# # 🔁 CALLBACKS
# # ==============================================================

# # 1️⃣ Lấy danh sách thời gian đo từ các file (mặc định chọn mới nhất)
# @dash.callback(
#     Output("sound-waveform-date-dropdown", "options"),
#     Output("sound-waveform-date-dropdown", "value"),
#     Input("url", "pathname"),
#     Input("position-dropdown", "value"),
# )
# def update_time_dropdown(pathname, position):
#     """
#     Load danh sách các file waveform có sẵn
#     Mặc định chọn file mới nhất
#     """
#     if pathname != "/sound/waveform":
#         return [], None

#     if not position:
#         position = "Inboard"

#     try:
#         # Load danh sách file: [{"label": "timestamp", "value": "filename"}, ...]
#         file_list = load_sound_waveform_list(position)

#         if not file_list or len(file_list) == 0:
#             print(f"⚠️ Không có file waveform cho {position}")
#             return [], None

#         # Chọn file mới nhất (dựa trên label timestamp)
#         try:
#             latest_file = max(
#                 file_list,
#                 key=lambda x: pd.to_datetime(x.get("label", "1900-01-01"))
#             )["value"]
#         except Exception:
#             # Nếu không parse được timestamp, chọn file đầu tiên
#             latest_file = file_list[0]["value"]

#         print(f"✅ Load {len(file_list)} file waveform - {position}")
#         print(f"   Latest: {latest_file}")

#         return file_list, latest_file

#     except Exception as e:
#         print(f"❌ Lỗi load danh sách file waveform: {e}")
#         return [], None


# # 2️⃣ Load dữ liệu waveform khi chọn file
# @dash.callback(
#     Output("sound-waveform-data", "data"),
#     Input("sound-waveform-date-dropdown", "value"),
#     State("position-dropdown", "value"),
# )
# def load_waveform_data(selected_file, position):
#     """
#     Load dữ liệu waveform từ file được chọn
#     Lưu vào Store để tái sử dụng trong callback plot
#     """
#     if not selected_file:
#         return dash.no_update

#     if not position:
#         position = "Inboard"

#     try:
#         df = load_sound_waveform_file(position, selected_file)

#         if df is None or df.empty:
#             print(f"⚠️ Không có dữ liệu waveform cho file: {selected_file}")
#             return []

#         print(f"✅ Load waveform {len(df)} samples - {selected_file}")
#         return df.to_dict("records")

#     except Exception as e:
#         print(f"❌ Lỗi load file waveform: {e}")
#         return []


# # 3️⃣ Vẽ biểu đồ Sound Waveform (Giới hạn 30k mẫu cho performance)
# @dash.callback(
#     Output("sound-waveform-plot", "figure"),
#     Output("sound-waveform-chart-title", "children"),
#     Input("sound-waveform-data", "data"),
#     State("sound-waveform-date-dropdown", "value"),
#     State("position-dropdown", "value"),
# )
# def update_sound_waveform_plot(data, selected_file, position):
#     """
#     Vẽ biểu đồ Sound Waveform
#     - X-axis: Time_sec (giây)
#     - Y-axis: Amplitude (Volts)
#     - Giới hạn 30k mẫu cho performance (file có ~90k mẫu)
#     """
#     if not data or not selected_file:
#         return go.Figure(), "🔊 Sound Waveform"

#     try:
#         df = pd.DataFrame(data)

#         if df.empty:
#             return go.Figure(), "⚠️ Không có dữ liệu"

#         # Kiểm tra các cột cần thiết
#         if "Time_sec" not in df.columns or "Amplitude" not in df.columns:
#             print("⚠️ Missing columns: Time_sec or Amplitude")
#             return go.Figure(), "⚠️ Cột dữ liệu không đầy đủ"

#         # Giới hạn số mẫu để tối ưu performance
#         max_samples = 30000
#         df_plot = df.head(max_samples).copy()

#         # Fill NaN
#         df_plot["Amplitude"] = pd.to_numeric(df_plot["Amplitude"], errors="coerce").ffill()

#         # Lấy timestamp
#         if "Timestamp" in df_plot.columns:
#             try:
#                 timestamp = pd.to_datetime(df_plot["Timestamp"].iloc[0]).strftime("%Y-%m-%d %H:%M:%S")
#             except:
#                 timestamp = str(df_plot["Timestamp"].iloc[0])
#         else:
#             timestamp = "N/A"

#         # ===== VẼ BIỂU ĐỒ =====
#         fig = go.Figure()
        
#         fig.add_trace(go.Scattergl(  # Scattergl: tối ưu cho dữ liệu lớn
#             x=df_plot["Time_sec"],
#             y=df_plot["Amplitude"],
#             mode="lines",
#             line=dict(
#                 color="#2E8B57",
#                 width=1.5,
#             ),
#             name="Waveform",
#             hovertemplate='<b>Thời gian mẫu:</b> %{x:.6f}s<br>'
#                           '<b>Giá trị:</b> %{y:.6f} Volts<extra></extra>'
#         ))

#         # Tính Y-axis range
#         max_amp = df_plot["Amplitude"].max()
#         min_amp = df_plot["Amplitude"].min()
#         buffer = (max_amp - min_amp) * 0.1 if (max_amp - min_amp) > 0 else abs(max_amp) * 0.1

#         fig.update_yaxes(
#             range=[min_amp - buffer, max_amp + buffer],
#             tickformat=".6f",
#             gridcolor="#E0E0E0",
#         )

#         fig.update_xaxes(
#             gridcolor="#E0E0E0",
#             showline=True,
#             linecolor="black",
#         )

#         fig.update_layout(
#             title=f"Sound Waveform - {timestamp} ({position})",
#             xaxis_title="Thời gian mẫu (giây)",
#             yaxis_title="Giá trị (Volts)",
#             plot_bgcolor="#FFFFFF",
#             paper_bgcolor="#FFFFFF",
#             font=dict(color="#003366"),
#             hovermode="x unified",
#             margin=dict(l=40, r=20, t=50, b=40),
#         )

#         chart_title = f"Sound Waveform ({position}) | {len(df_plot)} samples"
#         return fig, chart_title

#     except Exception as e:
#         print(f"❌ Lỗi vẽ biểu đồ: {e}")
#         return go.Figure(), "⚠️ Lỗi vẽ biểu đồ"


# # 4️⃣ Tải CSV cho file được chọn
# @dash.callback(
#     Output("sound-waveform-download-data", "data", allow_duplicate=True),
#     Input("sound-waveform-download-btn", "n_clicks"),
#     State("sound-waveform-data", "data"),
#     State("sound-waveform-date-dropdown", "value"),
#     State("position-dropdown", "value"),
#     prevent_initial_call=True,
# )
# def download_sound_waveform_data(n_clicks, data, selected_file, position):
#     """
#     Download dữ liệu Sound Waveform thành CSV
#     """
#     if not data or not selected_file:
#         return None

#     try:
#         df = pd.DataFrame(data)

#         if df.empty:
#             return None

#         # Tạo filename từ timestamp trong dữ liệu
#         if "Timestamp" in df.columns:
#             try:
#                 timestamp_str = pd.to_datetime(df["Timestamp"].iloc[0]).strftime("%Y-%m-%d_%H-%M-%S")
#             except:
#                 timestamp_str = "unknown"
#         else:
#             timestamp_str = "unknown"

#         filename = f"Sound_Waveform_{position}_{timestamp_str}.csv"
#         print(f"⬇️ Downloading: {filename}")

#         return dcc.send_data_frame(df.to_csv, filename, index=False)

#     except Exception as e:
#         print(f"❌ Lỗi download: {e}")
#         return None

import dash
from dash import html, dcc, Input, Output, State, no_update, callback_context
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
from datetime import datetime, date, timedelta
import sys
from pathlib import Path

# --- Thêm đường dẫn Backend ---
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

# --- 1. IMPORT HÀM QUERY TỪ DATABASE ---
try:
    from backend.database.query import (
        get_sound_waveform_data,
        get_sound_waveform_sessions,
        get_equipment_info, 
        get_component_info,
    )
except ImportError:
    print("WARNING: Không thể import các hàm query. Sử dụng dữ liệu/hàm giả.")
    def get_sound_waveform_data(eq_name, comp_name, start, end):
        return pd.DataFrame()
    def get_sound_waveform_sessions(eq_name, comp_name):
        return []
    def get_equipment_info(id):
        return {"name": "Demo Equipment"}
    def get_component_info(id):
        return {"name": "Demo Component"}

dash.register_page(__name__, path="/sound/waveform")

# ======================================================
# 📋 LAYOUT CỦA TRANG
# ======================================================
layout = html.Div(
    [
        # Stores
        dcc.Store(id="sound-waveform-full-data-store", storage_type="memory"),
        dcc.Store(id="sound-waveform-filtered-data-store", storage_type="memory"),
        dcc.Store(id="sound-waveform-sessions-store", storage_type="memory", data=[]),

        # 1. CARD FILTER (Equipment, Component từ global)
        dbc.Card(
            dbc.CardBody(
                dbc.Row(
                    [
                        # --- CỘT 1: EQUIPMENT (Global) ---
                        dbc.Col([
                            html.Label("EQUIPMENT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="global-equipment-dropdown",
                                placeholder="Select Equipment...",
                                className="shadow-sm"
                            )
                        ], width=6),
                        
                        # --- CỘT 2: COMPONENT (Global) ---
                        dbc.Col([
                            html.Label("COMPONENT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="global-component-dropdown",
                                placeholder="Select Component...",
                                className="shadow-sm"
                            )
                        ], width=6),
                    ],
                    align="center", 
                    className="g-2"
                )
            ),
            className="card-shadow mb-3"
        ),

        # 2. Biểu đồ (Output)
        dbc.Card([
            dbc.CardHeader(
                dbc.Row(
                    [
                        # --- CỘT 1: SESSION SELECT ---
                        dbc.Col(
                            dcc.Dropdown(
                                id="sound-waveform-session-select",
                                placeholder="Select Waveform Session...",
                                className="shadow-sm",
                                style={"width": "100%"}
                            ),
                            width=3,
                        ),

                        # --- CỘT 2: PLAY BUTTON ---
                        dbc.Col(
                            html.Button(
                                "▶",
                                id="sound-waveform-play-btn",
                                n_clicks=0,
                                style={
                                    "backgroundColor": "#5B8DBE",
                                    "color": "white",
                                    "border": "none",
                                    "borderRadius": "50%",
                                    "width": "50px",
                                    "height": "50px",
                                    "fontSize": "20px",
                                    "cursor": "pointer",
                                }
                            ),
                            width="auto",
                        ),

                        # --- CỘT 3: TITLE (CENTER) ---
                        dbc.Col(
                            html.H4(
                                id="sound-waveform-chart-title",
                                children="SOUND TIME WAVEFORM",
                                style={
                                    "textAlign": "center",
                                    "fontWeight": "600",
                                    "color": "white",
                                    "margin": "0",
                                    "fontSize": "18px",
                                },
                            ),
                            width="auto",
                            style={"display": "flex", "alignItems": "center", "justifyContent": "center", "flex": "1"},
                        ),

                        # --- CỘT 4: DOWNLOAD BUTTON ---
                        dbc.Col([
                            dbc.Button(
                                [html.I(className="fas fa-download me-2"), "CSV"],
                                id="btn-download-sound-waveform-csv",
                                color="primary",
                                className="fw-bold",
                            ),
                            dcc.Download(id="download-sound-waveform-csv"),
                        ], width="auto"),
                    ],
                    align="center",
                    className="g-2"
                ),
                style={"backgroundColor": "#5B8DBE", "borderBottom": "2px solid #4A6BA3"}
            ),
            dbc.CardBody(
                [
                    dcc.Loading(
                        dcc.Graph(
                            id="sound-waveform-chart-output",
                            style={"height": "60vh"},
                            config={"responsive": True, "displayModeBar": True}
                        )
                    ),
                ]
            )]
        )
    ],
    style={"padding": "20px"}
)

# ======================================================
# 🔄 CALLBACKS
# ======================================================

# Callback 1: Tải dữ liệu + danh sách sessions
@dash.callback(
    Output("sound-waveform-full-data-store", "data"),
    Output("sound-waveform-sessions-store", "data"),
    Input("global-equipment-dropdown", "value"),
    Input("global-component-dropdown", "value"),
    prevent_initial_call=True
)
def load_sound_waveform_data(equipment_id, component_id):
    print(f"\n✅ Callback 1: Load Waveform data - Equipment: {equipment_id}, Component: {component_id}")
    
    if not all([equipment_id, component_id]):
        return no_update, []

    try:
        eq_info = get_equipment_info(equipment_id)
        comp_info = get_component_info(component_id)
        
        if not eq_info or not comp_info:
            raise Exception("Không thể tìm thấy thông tin Eq/Comp từ ID")
             
        equipment_name = eq_info['name']
        component_name = comp_info['name']

        # Load dữ liệu
        df = get_sound_waveform_data(equipment_name, component_name, None, None)
        
        if df is None or df.empty:
            print(f"❌ Không có dữ liệu Sound Waveform cho {equipment_name} / {component_name}")
            return None, []
        
        print(f"✅ Đã tải {len(df)} dòng dữ liệu Waveform")
        
        # Load sessions
        sessions = get_sound_waveform_sessions(equipment_name, component_name)
        sessions_str = [s['value'] for s in sessions]
        
        print(f"✅ Lấy {len(sessions)} sessions")
        
        return df.to_dict('records'), sessions

    except Exception as e:
        print(f"❌ Lỗi khi tải data: {e}")
        import traceback
        traceback.print_exc()
        return None, []


# Callback 2: Populate session select
@dash.callback(
    Output("sound-waveform-session-select", "options"),
    Output("sound-waveform-session-select", "value"),
    Input("sound-waveform-sessions-store", "data"),
    prevent_initial_call=True
)
def populate_session_select(sessions):
    print(f"\n✅ Callback 2: Populate session select - {len(sessions)} sessions")
    
    if not sessions:
        return [], None
    
    # Format: Session ID + Timestamp
    options = [{"label": s['label'], "value": s['value']} for s in sessions]
    default_value = sessions[0]['value'] if sessions else None
    
    return options, default_value


# Callback 3: Vẽ biểu đồ khi chọn session
@dash.callback(
    Output("sound-waveform-chart-output", "figure"),
    Output("sound-waveform-filtered-data-store", "data"),
    Output("sound-waveform-chart-title", "children"),
    [
        Input("sound-waveform-full-data-store", "data"),
        Input("sound-waveform-session-select", "value"),
    ],
    prevent_initial_call=True
)
def draw_sound_waveform_chart(full_data, selected_session):
    print(f"\n✅ Callback 3: Draw chart - Selected session: {selected_session}")
    
    if not full_data or not selected_session:
        print("❌ No data or session selected")
        return go.Figure(), None, "SOUND TIME WAVEFORM"

    df_full = pd.DataFrame(full_data)
    
    # Lọc theo session
    df_filtered = df_full[df_full['measurement_session_id'] == selected_session].copy()
    
    print(f"🐞 Filtered data: {len(df_filtered)} points for session {selected_session}")
    
    if df_filtered.empty:
        return go.Figure(), None, f"SOUND TIME WAVEFORM"
    
    # ======================================================
    # VẼ BIỂU ĐỒ
    # ======================================================
    fig = go.Figure()
    
    # ✅ Trace: Waveform (Volts vs Time Delta)
    print(f"🐞 Adding Waveform trace with {len(df_filtered)} points")
    fig.add_trace(go.Scatter(
        x=df_filtered["time_delta_seconds"],
        y=df_filtered["volts"],
        mode="lines",
        name="Waveform",
        line=dict(color="#3498DB", width=1.5),
        fill="tozeroy",
        fillcolor="rgba(52, 152, 219, 0.2)",
        hovertemplate='<b>Time Delta:</b> %{x:.6f} sec<br>'
                      '<b>Volts:</b> %{y:.8f}<extra></extra>'
    ))

    # ======================================================
    # UPDATE AXES
    # ======================================================
    max_y = df_filtered["volts"].max() if not df_filtered.empty else 0.1
    min_y = df_filtered["volts"].min() if not df_filtered.empty else -0.1
    buffer = abs(max_y - min_y) * 0.1 if abs(max_y - min_y) > 0 else 0.01

    fig.update_yaxes(
        range=[min_y - buffer, max_y + buffer],
        title_text="Sound(dB)",
        tickformat=".6f",
        gridcolor="#E0E0E0",
        showgrid=True,
        showline=True,
    )

    fig.update_xaxes(
        title_text="Time (seconds)",
        tickformat=".6f",
        showgrid=True,
        showline=True,
        tickfont=dict(size=9, color="black"),
        linecolor="black",
    )

    fig.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#003366", size=11),
        hovermode="x unified",
        margin=dict(l=50, r=20, t=80, b=80),
        height=600
    )
    
    print(f"🐞 Figure created")
    
    return fig, df_filtered.to_dict('records'), f"SOUND TIME WAVEFORM"


# Callback 4: Download CSV
@dash.callback(
    Output("download-sound-waveform-csv", "data"),
    Input("btn-download-sound-waveform-csv", "n_clicks"),
    State("sound-waveform-filtered-data-store", "data"),
    prevent_initial_call=True,
)
def download_sound_waveform_csv(n_clicks, filtered_data):
    if filtered_data is None:
        return no_update
    df = pd.DataFrame(filtered_data)
    return dcc.send_data_frame(df.to_csv, "sound_waveform_data.csv", index=False)