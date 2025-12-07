import dash
from dash import html, dcc, Input, Output, State, no_update
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import dash_bootstrap_components as dbc
from components.sound_interface import get_sound_layout
from backend.utils.data_loader import load_sound_waveform_list, load_sound_waveform_file


dash.register_page(__name__, path="/sound/spectrum")

PAGE_NAME = "Sound Spectrum"

# ==============================================================
# 🎨 GIAO DIỆN
# ==============================================================
layout = html.Div(
    [
        get_sound_layout(),  # sidebar + dropdown position

        # Store để lưu waveform data và FFT result
        dcc.Store(id="sound-spectrum-waveform-data", storage_type="memory"),
        dcc.Store(id="sound-spectrum-fft-data", storage_type="memory"),

        # ===== Header (Dropdown thời gian + Title + Download) =====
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
                            "height": "38px",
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
                "display": "flex",
                "alignItems": "center",
            },
        ),

        # ===== Biểu đồ =====
        dbc.Row(
            [
                dbc.Col(
                    dcc.Graph(id="sound-spectrum-plot", style={"height": "600px"}),
                    width=12,
                ),
            ],
            style={
                "backgroundColor": "#F8FAFD",
                "padding": "15px",
                "borderRadius": "10px",
                "boxShadow": "0 1px 4px rgba(0,0,0,0.05)",
            },
        ),

        dcc.Download(id="sound-spectrum-download-data"),
    ],
    style={
        "marginLeft": "40px",
        "marginTop": "40px",
        "paddingRight": "20px",
        "paddingBottom": "20px",
        "backgroundColor": "#F8FAFD",
        "minHeight": "100vh",
    },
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
    """
    Load danh sách các file waveform có sẵn
    Mặc định chọn file mới nhất
    """
    if pathname != "/sound/spectrum":
        return [], None

    if not position:
        position = "Inboard"

    try:
        # Load danh sách file: [{"label": "timestamp", "value": "filename"}, ...]
        file_list = load_sound_waveform_list(position)

        if not file_list or len(file_list) == 0:
            print(f"⚠️ Không có file spectrum cho {position}")
            return [], None

        # Chọn file mới nhất (dựa trên label timestamp)
        try:
            latest_file = max(
                file_list,
                key=lambda x: pd.to_datetime(x.get("label", "1900-01-01"))
            )["value"]
        except Exception:
            # Nếu không parse được timestamp, chọn file đầu tiên
            latest_file = file_list[0]["value"]

        print(f"✅ Load {len(file_list)} file spectrum - {position}")
        print(f"   Latest: {latest_file}")

        return file_list, latest_file

    except Exception as e:
        print(f"❌ Lỗi load danh sách file spectrum: {e}")
        return [], None


# 2️⃣ Load dữ liệu waveform và tính FFT
@dash.callback(
    Output("sound-spectrum-waveform-data", "data"),
    Output("sound-spectrum-fft-data", "data"),
    Input("sound-spectrum-date-dropdown", "value"),
    State("position-dropdown", "value"),
)
def load_and_compute_fft(selected_file, position):
    """
    Load dữ liệu waveform từ file
    Tính FFT (Fast Fourier Transform)
    Lưu cả waveform và FFT vào Store
    """
    if not selected_file:
        return dash.no_update, dash.no_update

    if not position:
        position = "Inboard"

    try:
        # Load waveform
        df = load_sound_waveform_file(position, selected_file)

        if df is None or df.empty:
            print(f"⚠️ Không có dữ liệu waveform cho file: {selected_file}")
            return [], []

        # Giới hạn 90k mẫu (đủ cho FFT)
        df = df.head(90000).copy()

        # Kiểm tra cột
        if "Time_sec" not in df.columns or "Amplitude" not in df.columns:
            print("⚠️ Missing columns: Time_sec or Amplitude")
            return [], []

        # Clean amplitude
        df["Amplitude"] = pd.to_numeric(df["Amplitude"], errors="coerce").ffill()

        # ===== TÍNH FFT =====
        amplitude = df["Amplitude"].values
        n = len(amplitude)

        # Tính sampling rate (Hz)
        time_diffs = np.diff(df["Time_sec"].values)
        if len(time_diffs) > 0:
            fs = 1.0 / np.mean(time_diffs)
        else:
            fs = 1.0  # Default fallback

        # Tính FFT
        freqs = np.fft.fftfreq(n, 1/fs)
        fft_vals = np.fft.fft(amplitude)
        magnitude = np.abs(fft_vals) / n  # Normalize

        # Chỉ lấy positive frequencies
        positive_mask = freqs > 0
        freqs_pos = freqs[positive_mask].tolist()
        magnitude_pos = magnitude[positive_mask].tolist()

        # Lưu metadata
        fft_result = {
            "freqs": freqs_pos,
            "magnitude": magnitude_pos,
            "fs": float(fs),
            "n_samples": n,
            "timestamp": df["Timestamp"].iloc[0].strftime("%Y-%m-%d %H:%M:%S") if "Timestamp" in df.columns else "N/A"
        }

        print(f"✅ Tính FFT: {n} samples, fs={fs:.1f} Hz, max_freq={max(freqs_pos):.1f} Hz")

        return df.to_dict("records"), fft_result

    except Exception as e:
        print(f"❌ Lỗi load/tính FFT: {e}")
        import traceback
        traceback.print_exc()
        return [], []


# 3️⃣ Vẽ Frequency Spectrum từ FFT
@dash.callback(
    Output("sound-spectrum-plot", "figure"),
    Output("sound-spectrum-chart-title", "children"),
    Input("sound-spectrum-fft-data", "data"),
    State("position-dropdown", "value"),
)
def update_sound_spectrum_plot(fft_data, position):
    """
    Vẽ biểu đồ Frequency Spectrum từ FFT data
    - X-axis: Frequency (Hz)
    - Y-axis: Magnitude (Volts)
    """
    if not fft_data or not isinstance(fft_data, dict) or "freqs" not in fft_data:
        return go.Figure(), "🔊 Sound Frequency Spectrum"

    try:
        freqs_pos = fft_data.get("freqs", [])
        magnitude_pos = fft_data.get("magnitude", [])
        fs = fft_data.get("fs", 1.0)
        timestamp = fft_data.get("timestamp", "N/A")

        if not freqs_pos or not magnitude_pos:
            return go.Figure(), "⚠️ Không có dữ liệu FFT"

        # ===== VẼ BIỂU ĐỒ =====
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=freqs_pos,
            y=magnitude_pos,
            mode="lines",
            line=dict(
                color="#0E2161",  # Xanh đậm
                width=1.5,
            ),
            name="Frequency Spectrum",
            hovertemplate='<b>Tần số:</b> %{x:.2f} Hz<br>'
                          '<b>Độ lớn:</b> %{y:.6f} Volts<extra></extra>'
        ))

        # Tính Y-axis range
        max_magnitude = max(magnitude_pos) if magnitude_pos else 0.000001
        buffer = max_magnitude * 0.1

        fig.update_xaxes(
            title="Tần số (Hz)",
            range=[0, fs/2],  # Nyquist frequency
            showgrid=True,
            gridcolor="#E0E0E0",
            zeroline=True,
        )

        fig.update_yaxes(
            title="Độ lớn (Volts)",
            range=[0, max_magnitude + buffer],
            showgrid=True,
            gridcolor="#E0E0E0",
            tickformat=".6f",  # 6 decimal places cho Volts nhỏ
        )

        fig.update_layout(
            title=f"Frequency Spectrum - {timestamp} ({position})",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(color="#003366"),
            hovermode="x unified",
            margin=dict(l=40, r=20, t=50, b=40),
        )

        chart_title = f"🔊 Frequency Spectrum ({position})"
        return fig, chart_title

    except Exception as e:
        print(f"❌ Lỗi vẽ spectrum: {e}")
        import traceback
        traceback.print_exc()
        return go.Figure(), "⚠️ Lỗi vẽ biểu đồ"


# 4️⃣ Tải CSV cho file được chọn (dữ liệu waveform gốc)
@dash.callback(
    Output("sound-spectrum-download-data", "data", allow_duplicate=True),
    Input("sound-spectrum-download-btn", "n_clicks"),
    State("sound-spectrum-waveform-data", "data"),
    State("sound-spectrum-date-dropdown", "value"),
    State("position-dropdown", "value"),
    prevent_initial_call=True,
)
def download_sound_spectrum_data(n_clicks, waveform_data, selected_file, position):
    """
    Download dữ liệu waveform gốc thành CSV
    (Không phải FFT result, vì FFT có thể tính lại)
    """
    if not waveform_data or not selected_file:
        return None

    try:
        df = pd.DataFrame(waveform_data)

        if df.empty:
            return None

        # Tạo filename từ timestamp
        if "Timestamp" in df.columns:
            try:
                timestamp_str = pd.to_datetime(df["Timestamp"].iloc[0]).strftime("%Y-%m-%d_%H-%M-%S")
            except:
                timestamp_str = "unknown"
        else:
            timestamp_str = "unknown"

        filename = f"Sound_Spectrum_Waveform_{position}_{timestamp_str}.csv"
        print(f"⬇️ Downloading: {filename}")

        return dcc.send_data_frame(df.to_csv, filename, index=False)

    except Exception as e:
        print(f"❌ Lỗi download: {e}")
        return None
    