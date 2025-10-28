import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import dash_bootstrap_components as dbc
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_sound_waveform_list, load_sound_waveform_file

dash.register_page(__name__, path="/sound/spectrum")

PAGE_NAME = "Sound Spectrum"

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
                                id="sound-spectrum-date-dropdown",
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
                        id="sound-spectrum-chart-title",
                        children="🔊 Sound Frequency Spectrum",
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
                        id="sound-spectrum-download-btn",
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
                    dcc.Graph(id="sound-spectrum-plot", style={"height": "600px"}),
                    width=12,
                ),
            ],
            style={"backgroundColor": "#F8FAFD", "padding": "15px", "borderRadius": "10px"},
        ),
        dcc.Download(id="sound-spectrum-download-data"),
    ],
    style={"margin": "40px", "backgroundColor": "#F8FAFD", "minHeight": "100vh"},
)

# ==============================================================
# 🔁 CALLBACKS
# ==============================================================

# 1️⃣ Lấy danh sách thời gian đo từ các file (mặc định chọn mới nhất)
@dash.callback(
    Output("sound-spectrum-date-dropdown", "options"),
    Output("sound-spectrum-date-dropdown", "value"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def update_time_dropdown(pathname, position):
    if pathname != "/sound/spectrum":
        return [], None
    if not position:
        position = "Inboard"

    file_list = load_sound_waveform_list(position)
    if not file_list:
        return [], None

    # Chọn file mới nhất (dựa trên label timestamp)
    latest_file = max(file_list, key=lambda x: pd.to_datetime(x["label"]))["value"]
    return file_list, latest_file


# 2️⃣ Vẽ Frequency Spectrum từ dữ liệu waveform (~90k mẫu) khi chọn thời gian (file)
@dash.callback(
    Output("sound-spectrum-plot", "figure"),
    Output("sound-spectrum-chart-title", "children"),
    Input("sound-spectrum-date-dropdown", "value"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_sound_spectrum_plot(selected_file, unit, position):
    if not selected_file:
        fig = go.Figure()
        fig.update_layout(title="🔊 Biểu đồ Frequency Spectrum")
        return fig, "🔊 Biểu đồ Frequency Spectrum"

    df = load_sound_waveform_file(position, selected_file)
    if df.empty:
        return go.Figure(), "⚠️ Không có dữ liệu"

    # Giới hạn số mẫu để tránh lag (90k đầy đủ nếu máy mạnh)
    df_plot = df.head(90000).copy()  # Hoặc df toàn bộ

    # Đảm bảo cột
    if "Time_sec" not in df_plot.columns or "Amplitude" not in df_plot.columns:
        return go.Figure(), "⚠️ Không có dữ liệu waveform"

    df_plot["Amplitude"] = df_plot["Amplitude"].ffill()

    # Tính sampling rate (Hz): 1 / mean delta Time_sec
    time_diffs = np.diff(df_plot["Time_sec"])
    fs = 1 / np.mean(time_diffs) if len(time_diffs) > 0 else 1  # Default 1 Hz nếu lỗi

    # Tính FFT từ Amplitude
    amplitude = df_plot["Amplitude"].values
    n = len(amplitude)
    freqs = np.fft.fftfreq(n, 1/fs)  # Frequencies (Hz)
    fft_vals = np.fft.fft(amplitude)  # FFT values
    magnitude = np.abs(fft_vals) / n  # Normalized magnitude (Volts)

    # Chỉ lấy phần dương (positive freqs) để plot
    positive_mask = freqs > 0
    freqs_pos = freqs[positive_mask]
    magnitude_pos = magnitude[positive_mask]

    timestamp = df_plot["Timestamp"].iloc[0] if "Timestamp" in df_plot.columns else "N/A"

    if not unit:
        unit = "Volts"

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=freqs_pos,
        y=magnitude_pos,
        mode="lines",
        line=dict(color="#0E2161"),  # Xanh lá như screenshot
        name="Frequency Spectrum",
        hovertemplate='<b>Tần số (Hz):</b> %{x:.2f}<br><b>Độ lớn (Volts):</b> %{y:.6f}<extra></extra>'  # Định dạng Volts
    ))

    fig.update_layout(
        title=f"Frequency Spectrum {timestamp}",
        xaxis_title="Tần số (Hz)",  # Đơn vị Hz
        yaxis_title=f"Độ lớn (Volts)",  # Đơn vị Volts
        plot_bgcolor="#F8FAFD",
        paper_bgcolor="#F8FAFD",
        font=dict(color="#003366"),
        hovermode="x unified",
        margin=dict(l=40, r=20, t=40, b=40),
        # Giống screenshot: Linear X từ 0 đến fs/2 (~40k), Y nhỏ (0 đến 0.000004)
        xaxis=dict(range=[0, fs/2], showgrid=True, gridcolor="#E0E0E0"),
        yaxis=dict(range=[0, max(magnitude_pos) * 1.1] if magnitude_pos.size > 0 else [0, 0.000005], 
                   showgrid=True, gridcolor="#E0E0E0", tickformat=".6f"),  # Precision cho Volts nhỏ
    )

    chart_title = f"🔊 Frequency Spectrum - {timestamp} ({unit})"
    return fig, chart_title


# 3️⃣ Tải CSV cho file được chọn (dữ liệu waveform gốc)
@dash.callback(
    Output("sound-spectrum-download-data", "data", allow_duplicate=True),
    Input("sound-spectrum-download-btn", "n_clicks"),
    State("sound-spectrum-date-dropdown", "value"),
    State("position-dropdown", "value"),
    prevent_initial_call=True,
)
def download_sound_spectrum_data(n_clicks, selected_file, position):
    if not selected_file:
        return None

    df = load_sound_waveform_file(position, selected_file)
    if df.empty:
        return None

    # Tạo filename từ timestamp trong file
    timestamp_str = df["Timestamp"].iloc[0].strftime("%Y-%m-%d_%H-%M-%S") if "Timestamp" in df.columns else "unknown"
    filename = f"Sound_Spectrum_Waveform_{position}_{timestamp_str}.csv"
    return dcc.send_data_frame(df.to_csv, filename, index=False)
