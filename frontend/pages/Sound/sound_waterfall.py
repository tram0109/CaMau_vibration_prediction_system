import dash
from dash import html, dcc, Input, Output, State, callback, no_update
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from scipy.interpolate import interp1d
import dash_bootstrap_components as dbc
from components.sound_interface import get_sound_layout
from backend.utils.data_loader import load_sound_waveform_list, load_sound_waveform_file


dash.register_page(__name__, path="/sound/waterfall")

PAGE_NAME = "Sound Waterfall"

# ==============================================================
# 🎨 GIAO DIỆN
# ==============================================================
layout = html.Div(
    [
        get_sound_layout(),  # sidebar + dropdown position

        # Store để lưu FFT data của từng file
        dcc.Store(id="sound-waterfall-fft-data", storage_type="memory"),

        # ===== Header với selector và title =====
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.Label(
                                "CHỌN THỜI GIAN (Multi-Select)",
                                style={
                                    "fontWeight": "600",
                                    "color": "white",
                                    "fontSize": "14px",
                                    "marginBottom": "10px",
                                    "textAlign": "center",
                                    "letterSpacing": "0.6px",
                                },
                            ),

                            # Nút toggle để bật/tắt dropdown
                            html.Div(
                                "⋮",
                                id="dropdown-toggle-btn",
                                n_clicks=0,
                                style={
                                    "backgroundColor": "#ffffff",
                                    "borderRadius": "8px",
                                    "padding": "8px",
                                    "textAlign": "center",
                                    "cursor": "pointer",
                                    "fontWeight": "600",
                                    "fontSize": "16px",
                                    "color": "#2c3e50",
                                    "border": "1px solid #dcdde1",
                                    "boxShadow": "0 1px 3px rgba(0,0,0,0.1)",
                                    "transition": "all 0.2s ease",
                                },
                            ),

                            # Collapse chứa dropdown
                            dbc.Collapse(
                                dcc.Dropdown(
                                    id="sound-waterfall-date-dropdown",
                                    placeholder="Chọn thời gian đo (có thể chọn nhiều)...",
                                    clearable=False,
                                    multi=True,
                                    style={
                                        "borderRadius": "8px",
                                        "padding": "0px 10px",
                                        "fontSize": "14px",
                                        "fontWeight": "500",
                                        "outline": "none",
                                        "height": "40px",
                                        "width": "100%",
                                        "textAlign": "left",
                                    },
                                    className="shadow-sm",
                                ),
                                id="dropdown-collapse",
                                is_open=False,  # ✅ Ẩn mặc định
                            ),
                        ],
                        style={
                            "display": "flex",
                            "flexDirection": "column",
                            "alignItems": "stretch",
                            "justifyContent": "flex-start",
                            "height": "100%",
                            "gap": "8px",
                        },
                    ),
                    width=3,
                    style={"paddingRight": "15px"},
                ),

                dbc.Col(
                    html.H4(
                        id="sound-waterfall-chart-title",
                        children="🔊 Sound Waterfall Spectrum",
                        style={
                            "textAlign": "center",
                            "fontWeight": "600",
                            "color": "white",
                            "margin": "0",
                            "fontSize": "18px",
                        },
                    ),
                    width=6,
                    style={"display": "flex", "alignItems": "center", "justifyContent": "center"},
                ),

                dbc.Col(
                    html.Button(
                        "⬇️ Tải",
                        id="sound-waterfall-download-btn",
                        n_clicks=0,
                        style={
                            "backgroundColor": "#0074D9",
                            "color": "white",
                            "border": "none",
                            "borderRadius": "6px",
                            "padding": "8px 16px",
                            "cursor": "pointer",
                            "fontWeight": "500",
                            "fontSize": "13px",
                            "width": "100%",
                            "height": "38px",
                        },
                    ),
                    width=3,
                    style={"paddingLeft": "15px"},
                ),
            ],
            align="center",
            style={
                "padding": "15px 20px",
                "backgroundColor": "#4682B4",
                "borderRadius": "8px",
                "marginBottom": "15px",
            },
        ),

        # ===== Hiển thị selected timestamps dưới dạng chips =====
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.Label(
                                "Thời gian đã chọn:",
                                style={
                                    "fontWeight": "600",
                                    "color": "#2c3e50",
                                    "fontSize": "12px",
                                    "marginBottom": "8px",
                                    "textAlign": "left",
                                    "textTransform": "uppercase",
                                    "letterSpacing": "0.5px",
                                },
                            ),
                            html.Div(
                                id="selected-timestamps-chips",
                                style={
                                    "display": "flex",
                                    "flexWrap": "wrap",
                                    "gap": "8px",
                                    "alignItems": "center",
                                    "justifyContent": "flex-start",
                                    "padding": "12px",
                                    "minHeight": "50px",
                                    "backgroundColor": "#ecf0f1",
                                    "borderRadius": "6px",
                                    "border": "1px solid #bdc3c7",
                                },
                            ),
                        ],
                        style={
                            "backgroundColor": "#ffffff",
                            "padding": "15px",
                            "borderRadius": "8px",
                            "marginBottom": "20px",
                            "boxShadow": "0 2px 4px rgba(0,0,0,0.05)",
                        },
                    ),
                    width=12,
                ),
            ],
            className="g-0",
        ),

        # ===== Biểu đồ Waterfall =====
        dbc.Row(
            [
                dbc.Col(
                    dcc.Graph(id="sound-waterfall-plot", style={"height": "650px"}),
                    width=12,
                ),
            ],
            style={
                "backgroundColor": "#ffffff",
                "padding": "15px",
                "borderRadius": "8px",
                "boxShadow": "0 2px 8px rgba(0,0,0,0.08)",
            },
        ),

        dcc.Download(id="sound-waterfall-download-data"),
    ],
    style={
        "padding": "20px",
        "backgroundColor": "#f5f7fa",
        "minHeight": "100vh",
        "fontFamily": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    },
)

# ==============================================================
# 🔁 CALLBACKS
# ==============================================================

# 1️⃣ Lấy danh sách thời gian đo (mặc định chọn 7 file mới nhất)
@callback(
    Output("sound-waterfall-date-dropdown", "options"),
    Output("sound-waterfall-date-dropdown", "value"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def update_time_dropdown(pathname, position):
    """
    Load danh sách các file waveform
    Mặc định chọn 7 file mới nhất (cho waterfall)
    """
    if pathname != "/sound/waterfall":
        return [], None

    if not position:
        position = "Inboard"

    try:
        file_list = load_sound_waveform_list(position)
        
        if not file_list or len(file_list) == 0:
            print(f"⚠️ Không có file waterfall cho {position}")
            return [], None

        # Sort by timestamp (mới nhất trước)
        sorted_files = sorted(
            file_list,
            key=lambda x: pd.to_datetime(x.get("label", "1900-01-01")),
            reverse=True
        )

        # Mặc định chọn 7 file mới nhất (hoặc tất cả nếu < 7)
        default_count = min(7, len(sorted_files))
        default_values = [f["value"] for f in sorted_files[:default_count]]

        print(f"✅ Load {len(file_list)} file waterfall - {position}")
        print(f"   Default select: {default_count} files")

        return file_list, default_values

    except Exception as e:
        print(f"❌ Lỗi load danh sách file: {e}")
        return [], None


# 1.5️⃣ Hiển thị selected timestamps dưới dạng chips
@callback(
    Output("selected-timestamps-chips", "children"),
    Input("sound-waterfall-date-dropdown", "value"),
    State("sound-waterfall-date-dropdown", "options"),
)
def render_selected_chips(selected_values, all_options):
    """
    Render selected timestamps dưới dạng chips/tags
    """
    if not selected_values:
        return html.Span(
            "Chưa chọn thời gian nào",
            style={"color": "#95a5a6", "fontSize": "13px", "fontStyle": "italic"}
        )

    chips = []
    for idx, val in enumerate(selected_values):
        try:
            label = next((opt["label"] for opt in all_options if opt["value"] == val), val)
            label_short = pd.to_datetime(label).strftime("%Y-%m-%d %H:%M:%S")
        except:
            label_short = str(val)

        chip = html.Div(
            [
                html.Span(label_short, style={"fontSize": "12px", "fontWeight": "500"}),
                html.Span(
                    "✕",
                    id={"type": "delete-chip", "index": idx},
                    n_clicks=0,
                    style={
                        "cursor": "pointer",
                        "marginLeft": "6px",
                        "fontWeight": "bold",
                        "transition": "transform 0.1s ease",
                    }
                )
            ],
            style={
                "display": "flex",
                "alignItems": "center",
                "justifyContent": "space-between",
                "backgroundColor": "#3498db",
                "color": "#ffffff",
                "borderRadius": "20px",
                "padding": "4px 8px",
                "fontSize": "12px",
                "whiteSpace": "nowrap",
            },
        )
        chips.append(chip)

    return chips


# 2️⃣ Mở/đóng dropdown khi click toggle button
@callback(
    Output("dropdown-collapse", "is_open"),
    Input("dropdown-toggle-btn", "n_clicks"),
    State("dropdown-collapse", "is_open"),
    prevent_initial_call=True,
)
def toggle_dropdown_on_click(n_clicks, is_open):
    """
    Toggle dropdown visibility
    """
    if n_clicks:
        return not is_open
    return is_open


# 3️⃣ Đóng dropdown sau khi chọn xong
@callback(
    Output("dropdown-collapse", "is_open", allow_duplicate=True),
    Input("sound-waterfall-date-dropdown", "value"),
    prevent_initial_call=True,
)
def close_dropdown_after_select(value):
    """
    Auto-close dropdown khi selection thay đổi
    """
    return False


# 4️⃣ Xóa chip khi click ✕
@callback(
    Output("sound-waterfall-date-dropdown", "value", allow_duplicate=True),
    Input({"type": "delete-chip", "index": dash.dependencies.ALL}, "n_clicks"),
    State("sound-waterfall-date-dropdown", "value"),
    prevent_initial_call=True,
)
def delete_selected_timestamp(n_clicks_list, current_value):
    """
    Xóa file khỏi selection khi click chip delete button
    """
    if not n_clicks_list or not any(n_clicks_list):
        return no_update

    try:
        clicked_index = next(i for i, n in enumerate(n_clicks_list) if n > 0)
        new_value = [v for i, v in enumerate(current_value) if i != clicked_index]
        return new_value if new_value else []
    except StopIteration:
        return no_update


# 5️⃣ Tính FFT cho tất cả file được chọn
@callback(
    Output("sound-waterfall-fft-data", "data"),
    Input("sound-waterfall-date-dropdown", "value"),
    State("position-dropdown", "value"),
)
def compute_waterfall_fft(selected_files, position):
    """
    Load waveform từ các file và tính FFT
    Lưu kết quả FFT vào Store
    """
    if not selected_files or len(selected_files) < 2:
        return {}

    if not position:
        position = "Inboard"

    try:
        fft_data_list = []
        file_labels = []

        for filename in selected_files:
            df = load_sound_waveform_file(position, filename)

            if df is None or df.empty:
                print(f"⚠️ Skip: {filename} (no data)")
                continue

            # Giới hạn 90k mẫu
            df = df.head(90000).copy()

            # Check columns
            if "Time_sec" not in df.columns or "Amplitude" not in df.columns:
                print(f"⚠️ Skip: {filename} (missing columns)")
                continue

            # Clean amplitude
            df["Amplitude"] = pd.to_numeric(df["Amplitude"], errors="coerce").ffill()

            # ===== TÍNH FFT =====
            amplitude = df["Amplitude"].values
            n = len(amplitude)

            # Tính sampling rate
            time_diffs = np.diff(df["Time_sec"].values)
            if len(time_diffs) > 0:
                fs = 1.0 / np.mean(time_diffs)
            else:
                fs = 1.0

            # FFT
            freqs = np.fft.fftfreq(n, 1/fs)
            fft_vals = np.fft.fft(amplitude)
            magnitude = np.abs(fft_vals) / n

            # Positive frequencies only
            positive_mask = freqs > 0
            freqs_pos = freqs[positive_mask].tolist()
            magnitude_pos = magnitude[positive_mask].tolist()

            # Lấy label
            try:
                file_list = load_sound_waveform_list(position)
                label = next((f["label"] for f in file_list if f["value"] == filename), filename)
            except:
                label = filename

            fft_data_list.append({
                "filename": filename,
                "freqs": freqs_pos,
                "magnitude": magnitude_pos,
                "fs": float(fs),
                "n_samples": n,
                "label": label,
            })
            file_labels.append(label)

        if len(fft_data_list) < 2:
            print("⚠️ Cần ít nhất 2 file để vẽ waterfall")
            return {}

        print(f"✅ Tính FFT cho {len(fft_data_list)} file")
        return {"fft_data": fft_data_list, "count": len(fft_data_list)}

    except Exception as e:
        print(f"❌ Lỗi compute FFT: {e}")
        import traceback
        traceback.print_exc()
        return {}


# # 6️⃣ Vẽ biểu đồ Waterfall
# @callback(
#     Output("sound-waterfall-plot", "figure"),
#     Output("sound-waterfall-chart-title", "children"),
#     Input("sound-waterfall-fft-data", "data"),
#     State("position-dropdown", "value"),
# )
# def update_sound_waterfall_plot(fft_data, position):
#     """
#     Vẽ biểu đồ 3D Waterfall từ FFT data
#     - X: Frequency (Hz)
#     - Y: Trace/Time
#     - Z: Magnitude (Volts)
#     """
#     if not fft_data or "fft_data" not in fft_data or len(fft_data["fft_data"]) < 2:
#         fig = go.Figure()
#         fig.add_annotation(
#             text="🔊 Chọn ít nhất 2 thời gian để vẽ waterfall",
#             x=0.5, y=0.5,
#             xref="paper", yref="paper",
#             showarrow=False,
#             font=dict(size=16, color="#7f8c8d"),
#         )
#         fig.update_layout(
#             plot_bgcolor="#f5f7fa",
#             paper_bgcolor="#f5f7fa",
#         )
#         return fig, "🔊 Sound Waterfall Spectrum"

#     try:
#         fft_list = fft_data["fft_data"]

#         # Reference frequency array (từ file đầu tiên)
#         freqs_ref = np.array(fft_list[0]["freqs"])
#         num_traces = len(fft_list)
#         num_freqs = len(freqs_ref)

#         # Resample tất cả magnitude để khớp độ dài
#         Z = np.zeros((num_traces, num_freqs))
#         timestamps = []

#         for i, fft_item in enumerate(fft_list):
#             magnitude = np.array(fft_item["magnitude"])
#             label = fft_item["label"]
#             timestamps.append(label)

#             # Resample nếu cần
#             if len(magnitude) != num_freqs:
#                 interp_func = interp1d(
#                     np.linspace(0, 1, len(magnitude)),
#                     magnitude,
#                     kind="linear",
#                     fill_value="extrapolate"
#                 )
#                 magnitude = interp_func(np.linspace(0, 1, num_freqs))

#             Z[i, :] = magnitude

#         # ===== VẼ BIỂU ĐỒ =====
#         Y = np.arange(num_traces)

#         fig = go.Figure()
#         fig.add_trace(go.Surface(
#             x=freqs_ref,
#             y=Y,
#             z=Z,
#             colorscale="Viridis",
#             colorbar=dict(
#                 title="Độ lớn<br>(Volts)",
#                 thickness=15,
#                 len=0.7,
#                 tickformat=".2e",
#             ),
#             hovertemplate='<b>Tần số:</b> %{x:.2f} Hz<br>'
#                           '<b>Trace:</b> %{y}<br>'
#                           '<b>Thời gian:</b> %{text}<br>'
#                           '<b>Magnitude:</b> %{z:.6e} Volts<extra></extra>',
#             text=timestamps,
#             showscale=True
#         ))

#         # Format Y-axis labels (timestamp)
#         ticktext = [
#             f"Trace {i+1}: {pd.to_datetime(ts).strftime('%m-%d %H:%M')}"
#             for i, ts in enumerate(timestamps)
#         ]

#         fig.update_layout(
#             title={
#                 "text": f"Sound Waterfall Spectrum - {num_traces} traces ({position})",
#                 "x": 0.5,
#                 "xanchor": "center",
#                 "font": {"size": 18},
#             },
#             scene=dict(
#                 xaxis_title="Tần số (Hz)",
#                 yaxis_title="Trace (Thời gian)",
#                 zaxis_title="Độ lớn (Volts)",
#                 xaxis=dict(
#                     range=[0, max(freqs_ref)],
#                     showgrid=True,
#                     gridcolor="#ecf0f1",
#                 ),
#                 yaxis=dict(
#                     tickmode="array",
#                     tickvals=Y,
#                     ticktext=ticktext,
#                     showgrid=True,
#                     gridcolor="#ecf0f1",
#                 ),
#                 zaxis=dict(
#                     tickformat=".2e",
#                     showgrid=True,
#                     gridcolor="#ecf0f1",
#                 ),
#                 camera=dict(
#                     eye=dict(x=1.5, y=1.5, z=1.2)
#                 ),
#                 bgcolor="rgba(245, 247, 250, 0.5)",
#             ),
#             plot_bgcolor="#f5f7fa",
#             paper_bgcolor="#ffffff",
#             font=dict(color="#2c3e50", size=11),
#             margin=dict(l=50, r=50, t=60, b=50),
#         )

#         chart_title = f"🔊 Sound Waterfall Spectrum - {num_traces} traces ({position})"
#         return fig, chart_title

#     except Exception as e:
#         print(f"❌ Lỗi vẽ waterfall: {e}")
#         import traceback
#         traceback.print_exc()

#         fig = go.Figure()
#         fig.add_annotation(
#             text=f"⚠️ Lỗi vẽ biểu đồ: {str(e)[:50]}",
#             x=0.5, y=0.5,
#             xref="paper", yref="paper",
#             showarrow=False,
#             font=dict(size=14, color="#e74c3c"),
#         )
#         return fig, "⚠️ Lỗi"


@callback(
    Output("sound-waterfall-plot", "figure"),
    Output("sound-waterfall-chart-title", "children"),
    Input("sound-waterfall-fft-data", "data"),
    State("position-dropdown", "value"),
)
def update_sound_waterfall_plot(fft_data, position):
    """
    Vẽ waterfall với style "mái nhà" như hình ảnh
    """
    if not fft_data or "fft_data" not in fft_data or len(fft_data["fft_data"]) < 2:
        fig = go.Figure()
        fig.add_annotation(text="Chọn ≥2 files")
        return fig, "Waterfall"

    try:
        fft_list = fft_data["fft_data"]
        fig = go.Figure()
        
        # Color palette
        import plotly.express as px
        colors = px.colors.sequential.Viridis
        
        for i, fft_item in enumerate(fft_list):
            freqs = np.array(fft_item["freqs"])
            magnitude = np.array(fft_item["magnitude"])
            label = fft_item["label"]
            
            # ===== Surface =====
            z_surface = np.vstack([magnitude, magnitude])
            y_surface = [i - 0.45, i + 0.45]
            
            fig.add_trace(go.Surface(
                x=freqs,
                y=y_surface,
                z=z_surface,
                name=f"Trace {i}",
                colorscale="Viridis",
                showscale=False,
                opacity=0.8,
            ))
            
            # ===== Peak Line =====
            fig.add_trace(go.Scatter3d(
                x=freqs,
                y=[i] * len(freqs),
                z=magnitude,
                mode="lines",
                name=f"trace {i}",
                line=dict(
                    color=colors[i % len(colors)],
                    width=3
                ),
            ))
        
        fig.update_layout(
            title=f"Sound Waterfall - {len(fft_list)} traces ({position})",
            scene=dict(
                xaxis_title="Tần số (Hz)",
                yaxis_title="Trace",
                zaxis_title="Độ lớn (Volts)",
                camera=dict(eye=dict(x=1.5, y=1.5, z=1.2)),
            ),
            height=700,
        )
        
        return fig, f"🔊 Waterfall - {len(fft_list)} traces"

    except Exception as e:
        print(f"Error: {e}")
        return go.Figure(), "Error"
    

# 7️⃣ Tải CSV
@callback(
    Output("sound-waterfall-download-data", "data", allow_duplicate=True),
    Input("sound-waterfall-download-btn", "n_clicks"),
    State("sound-waterfall-date-dropdown", "value"),
    State("position-dropdown", "value"),
    prevent_initial_call=True,
)
def download_sound_waterfall_data(n_clicks, selected_files, position):
    """
    Download dữ liệu waveform từ tất cả file được chọn
    """
    if not selected_files:
        return None

    if not position:
        position = "Inboard"

    try:
        dfs = []
        
        for filename in selected_files:
            df = load_sound_waveform_file(position, filename)
            
            if df is not None and not df.empty:
                dfs.append(df)

        if not dfs:
            print("⚠️ Không có dữ liệu để download")
            return None

        # Combine tất cả dataframe
        df_combined = pd.concat(dfs, keys=selected_files, names=['File']).reset_index(level=0)

        # Tạo filename
        start_ts = selected_files[0] if selected_files else "unknown"
        filename = f"Sound_Waterfall_{position}_{len(selected_files)}_traces.csv"

        print(f"⬇️ Downloading: {filename} ({len(dfs)} files)")
        return dcc.send_data_frame(df_combined.to_csv, filename, index=False)

    except Exception as e:
        print(f"❌ Lỗi download: {e}")
        return None
    