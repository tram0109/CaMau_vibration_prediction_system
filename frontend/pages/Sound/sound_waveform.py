import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_sound_waveform_list, load_sound_waveform_file 

dash.register_page(__name__, path="/sound/waveform")

PAGE_NAME = "Sound Waveform"

# ==============================================================
# 🎨 GIAO DIỆN
# ==============================================================
layout = html.Div(
    [
        get_vib_layout(),
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.Label(
                                "THỜI GIAN ĐO",
                                style={
                                    "fontWeight": "600",
                                    "color": "white",
                                    "fontSize": "14px",
                                    "marginBottom": "6px",
                                    "textAlign": "center",
                                    "letterSpacing": "0.6px",
                                },
                            ),
                            dcc.Dropdown(
                                id="sound-waveform-date-dropdown",
                                placeholder="Chọn thời gian đo...",
                                clearable=False,
                                style={
                                    "borderRadius": "10px",
                                    "padding": "0px 10px",
                                    "fontSize": "15px",
                                    "fontWeight": "500",
                                    "outline": "none",
                                    "height": "44px",
                                    "width": "240px",
                                    "textAlign": "center",
                                },
                                className="shadow-sm",
                            ),
                        ],
                        style={
                            "display": "flex",
                            "flexDirection": "column",
                            "alignItems": "center",
                            "justifyContent": "center",
                            "height": "100%"
                        },
                    ),
                    width="auto",
                ),
                dbc.Col(
                    html.H4(
                        id="sound-waveform-chart-title",
                        children="🔊 Sound Waveform",
                        style={
                            "textAlign": "center",
                            "fontWeight": "600",
                            "color": "white",
                            "margin": "0",
                            "fontSize": "20px",
                        },
                    ),
                    width=6,
                    style={"display": "flex", "alignItems": "center", "justifyContent": "center"},
                ),
                dbc.Col(
                    html.Button(
                        "⬇️",
                        id="sound-waveform-download-btn",
                        n_clicks=0,
                        style={
                            "backgroundColor": "#0074D9",
                            "color": "white",
                            "border": "none",
                            "borderRadius": "8px",
                            "padding": "6px 14px",
                            "cursor": "pointer",
                            "fontWeight": "500",
                        },
                    ),
                    width=3,
                    style={"textAlign": "right"},
                ),
            ],
            align="center",
            style={
                "padding": "10px 20px",
                "backgroundColor": "#4682B4",
                "borderRadius": "8px",
                "marginBottom": "15px",
            },
        ),
        dbc.Row(
            [
                dbc.Col(
                    dcc.Graph(id="sound-waveform-plot", style={"height": "600px"}),
                    width=12,
                ),
            ],
            style={"backgroundColor": "#F8FAFD", "padding": "15px", "borderRadius": "10px"},
        ),
        dcc.Download(id="sound-waveform-download-data"),
    ],
    style={"margin": "40px", "backgroundColor": "#F8FAFD", "minHeight": "100vh"},
)

# ==============================================================
# 🔁 CALLBACKS
# ==============================================================

# 1️⃣ Lấy danh sách thời gian đo từ các file (mặc định chọn mới nhất)
@dash.callback(
    Output("sound-waveform-date-dropdown", "options"),
    Output("sound-waveform-date-dropdown", "value"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def update_time_dropdown(pathname, position):
    if pathname != "/sound/waveform":
        return [], None
    if not position:
        position = "Inboard"

    file_list = load_sound_waveform_list(position)  # Giả sử hàm này trả list {"label": timestamp, "value": filename}
    if not file_list:
        return [], None

    # Chọn file mới nhất (dựa trên label timestamp)
    latest_file = max(file_list, key=lambda x: pd.to_datetime(x["label"]))["value"]
    return file_list, latest_file


# 2️⃣ Vẽ sound waveform ~90k mẫu khi chọn thời gian (file) - Giới hạn 30k để perf
@dash.callback(
    Output("sound-waveform-plot", "figure"),
    Output("sound-waveform-chart-title", "children"),
    Input("sound-waveform-date-dropdown", "value"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_sound_waveform_plot(selected_file, unit, position):
    if not selected_file:
        return go.Figure(), "🔊 Biểu đồ Sound Waveform"

    df = load_sound_waveform_file(position, selected_file)
    if df.empty:
        return go.Figure(), "⚠️ Không có dữ liệu"

    # Giới hạn số mẫu (tương tự vibration: 30k cho perf, dù file có 90k)
    df_plot = df.head(30000).copy()  # Hoặc 90000 nếu máy mạnh

    # Cột waveform: Amplitude (Volts) vs Time_sec
    if "Time_sec" not in df_plot.columns or "Amplitude" not in df_plot.columns:
        return go.Figure(), "⚠️ Không có dữ liệu waveform"

    df_plot["Amplitude"] = df_plot["Amplitude"].ffill()
    timestamp = df_plot["Timestamp"].iloc[0] if "Timestamp" in df_plot.columns else "N/A"

    if not unit:
        unit = "Volts"

    fig = go.Figure()
    fig.add_trace(go.Scattergl(  # Dùng Scattergl cho dữ liệu lớn
        x=df_plot["Time_sec"],
        y=df_plot["Amplitude"],
        mode="lines",
        line=dict(color="#2E8B57"),
        hovertemplate='<b>Thời gian mẫu</b>: %{x:.6f}s<br><b>Giá trị</b>: %{y:.6f} ' + unit + '<extra></extra>'
    ))

    fig.update_layout(
        title=f"Sound Waveform {timestamp}",
        xaxis_title="Thời gian mẫu (giây)",
        yaxis_title=f"Giá trị (Volts)",
        plot_bgcolor="#F8FAFD",
        paper_bgcolor="#F8FAFD",
        font=dict(color="#003366"),
        hovermode="x unified",
        margin=dict(l=40, r=20, t=40, b=40),
    )

    chart_title = f"🔊 Sound Waveform - {timestamp} (Volts)"
    return fig, chart_title


# 3️⃣ Tải CSV cho file được chọn
@dash.callback(
    Output("sound-waveform-download-data", "data", allow_duplicate=True),
    Input("sound-waveform-download-btn", "n_clicks"),
    State("sound-waveform-date-dropdown", "value"),
    State("position-dropdown", "value"),
    prevent_initial_call=True,
)
def download_sound_waveform_data(n_clicks, selected_file, position):
    if not selected_file:
        return None

    df = load_sound_waveform_file(position, selected_file)
    if df.empty:
        return None

    # Tạo filename từ timestamp trong file
    timestamp_str = df["Timestamp"].iloc[0].strftime("%Y-%m-%d_%H-%M-%S") if "Timestamp" in df.columns else "unknown"
    filename = f"Sound_Waveform_{position}_{timestamp_str}.csv"
    return dcc.send_data_frame(df.to_csv, filename, index=False)