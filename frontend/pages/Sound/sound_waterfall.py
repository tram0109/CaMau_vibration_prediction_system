import dash
from dash import html, dcc, Input, Output, State, callback
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from scipy.interpolate import interp1d
import dash_bootstrap_components as dbc
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_sound_waveform_list, load_sound_waveform_file

dash.register_page(__name__, path="/sound/waterfall")

PAGE_NAME = "Sound Waterfall"

# ==============================================================
# 🎨 GIAO DIỆN
# ==============================================================
layout = html.Div(
    [
        get_vib_layout(),
        
        # Header với selector và title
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

                            # Nút giả lập để bật/tắt dropdown
                            html.Div(
                                "...",
                                id="dropdown-toggle-btn",
                                n_clicks=0,
                                style={
                                    "backgroundColor": "#ffffff",
                                    "borderRadius": "8px",
                                    "padding": "5px",
                                    "textAlign": "center",
                                    "cursor": "pointer",
                                    "fontWeight": "500",
                                    "fontSize": "14px",
                                    "color": "#2c3e50",
                                    "border": "1px solid #dcdde1",
                                    "boxShadow": "0 1px 3px rgba(0,0,0,0.1)",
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
                                is_open=False,  # 👈 Ẩn mặc định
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
                        },
                    ),
                    width=3,
                    style={"paddingLeft": "15px"},
                ),
            ],
            align="center",
            style={
                "backgroundColor": "#4682B4",
                "borderRadius": "8px",
                "marginBottom": "15px",
            },
        ),

        # Hiển thị selected timestamps dưới dạng chips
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

        # Chart area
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

# 1️⃣ Lấy danh sách thời gian đo
@callback(
    Output("sound-waterfall-date-dropdown", "options"),
    Output("sound-waterfall-date-dropdown", "value"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def update_time_dropdown(pathname, position):
    if pathname != "/sound/waterfall":
        return [], None

    if not position:
        position = "Inboard"

    file_list = load_sound_waveform_list(position)
    if not file_list:
        return [], None

    sorted_files = sorted(file_list, key=lambda x: pd.to_datetime(x["label"]), reverse=True)
    default_values = [f["value"] for f in sorted_files[:7]]
    
    return file_list, default_values


# 1.5️⃣ Hiển thị selected timestamps dưới dạng chips
@callback(
    Output("selected-timestamps-chips", "children"),
    Input("sound-waterfall-date-dropdown", "value"),
    State("sound-waterfall-date-dropdown", "options"),
)
def render_selected_chips(selected_values, all_options):
    if not selected_values:
        return html.Span(
            "Chưa chọn thời gian nào",
            style={"color": "#95a5a6", "fontSize": "13px", "fontStyle": "italic"}
        )

    chips = []
    for val in selected_values:
        label = next((opt["label"] for opt in all_options if opt["value"] == val), val)
        label_short = pd.to_datetime(label).strftime("%Y-%m-%d %H:%M:%S")

        chip = html.Div(
            [
                html.Span(label_short, style={"fontSize": "12px", "fontWeight": "500"}),
                html.Span("✕", id={"type": "delete-chip", "index": val}, n_clicks=0,
                          style={"cursor": "pointer", "marginLeft": "6px", "fontWeight": "bold"})
            ],
            style={
                "display": "flex",
                "alignItems": "center",
                "justifyContent": "space-between",
                "backgroundColor": "#ffc107",
                "color": "#000",
                "borderRadius": "20px",
                "padding": "4px 8px",
                "fontSize": "12px",
                "whiteSpace": "nowrap",
            },
        )
        chips.append(chip)
    return chips


# 2️⃣ Mở dropdown khi click vào vùng chọn
@callback(
    Output("dropdown-collapse", "is_open"),
    Input("dropdown-toggle-btn", "n_clicks"),
    State("dropdown-collapse", "is_open"),
    prevent_initial_call=True,
)
def toggle_dropdown_on_click(n_clicks, is_open):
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
    return False


# 4️⃣ Xóa chip
@callback(
    Output("sound-waterfall-date-dropdown", "value", allow_duplicate=True),
    Input({"type": "delete-chip", "index": dash.dependencies.ALL}, "n_clicks"),
    State("sound-waterfall-date-dropdown", "value"),
    prevent_initial_call=True,
)
def delete_selected_timestamp(n_clicks_list, current_value):
    if not n_clicks_list or not any(n_clicks_list):
        return dash.no_update

    clicked_index = next(i for i, n in enumerate(n_clicks_list) if n > 0)
    new_value = [v for i, v in enumerate(current_value) if i != clicked_index]
    return new_value if new_value else []


# 5️⃣ Vẽ biểu đồ Waterfall
@callback(
    Output("sound-waterfall-plot", "figure"),
    Output("sound-waterfall-chart-title", "children"),
    Input("sound-waterfall-date-dropdown", "value"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_sound_waterfall_plot(selected_files, unit, position):
    if not selected_files or len(selected_files) < 2:
        fig = go.Figure()
        fig.update_layout(
            title="🔊 Chọn ít nhất 2 thời gian để vẽ waterfall",
            plot_bgcolor="#f5f7fa",
            paper_bgcolor="#f5f7fa",
            font=dict(color="#7f8c8d", size=14),
        )
        return fig, "🔊 Biểu đồ Sound Waterfall Spectrum"

    timestamps, magnitudes = [], []
    freqs_all = None

    for filename in selected_files:
        df = load_sound_waveform_file(position, filename)
        if df.empty:
            continue

        df_plot = df.head(90000).copy()
        if "Time_sec" not in df_plot.columns or "Amplitude" not in df_plot.columns:
            continue

        df_plot["Amplitude"] = df_plot["Amplitude"].ffill()

        time_diffs = np.diff(df_plot["Time_sec"])
        fs = 1 / np.mean(time_diffs) if len(time_diffs) > 0 else 1
        amplitude = df_plot["Amplitude"].values
        n = len(amplitude)
        freqs = np.fft.fftfreq(n, 1/fs)
        fft_vals = np.fft.fft(amplitude)
        magnitude = np.abs(fft_vals) / n

        positive_mask = freqs > 0
        freqs_pos, magnitude_pos = freqs[positive_mask], magnitude[positive_mask]

        ts_label = next((f["label"] for f in load_sound_waveform_list(position) if f["value"] == filename), "N/A")
        timestamps.append(ts_label)
        magnitudes.append(magnitude_pos)
        if freqs_all is None:
            freqs_all = freqs_pos

    if not magnitudes or freqs_all is None:
        return go.Figure(), "⚠️ Không thể tính spectrum"

    # Resample để khớp độ dài
    num_traces, num_freqs = len(magnitudes), len(freqs_all)
    Z = np.zeros((num_traces, num_freqs))
    for i in range(num_traces):
        if len(magnitudes[i]) != num_freqs:
            interp_func = interp1d(np.linspace(0, 1, len(magnitudes[i])), magnitudes[i], kind='linear', fill_value="extrapolate")
            magnitudes[i] = interp_func(np.linspace(0, 1, num_freqs))
        Z[i, :] = magnitudes[i]

    Y = np.arange(num_traces)
    if not unit:
        unit = "Volts"

    fig = go.Figure()
    fig.add_trace(go.Surface(
        x=freqs_all,
        y=Y,
        z=Z,
        colorscale="Viridis",
        colorbar=dict(title=f"Độ lớn<br>({unit})", thickness=15, len=0.7, tickformat=".2e"),
        hovertemplate='<b>Tần số:</b> %{x:.2f} Hz<br><b>Trace:</b> %{y}<br><b>Thời gian:</b> %{text}<br><b>Magnitude:</b> %{z:.6e}<extra></extra>',
        text=timestamps,
        showscale=True
    ))

    fig.update_layout(
        title={"text": f"Sound Waterfall Spectrum - {num_traces} traces", "x": 0.5, "xanchor": "center"},
        scene=dict(
            xaxis_title="Tần số (Hz)",
            yaxis_title="Trace (Thời gian)",
            zaxis_title=f"Độ lớn ({unit})",
            xaxis=dict(range=[0, max(freqs_all)], showgrid=True, gridcolor="#ecf0f1"),
            yaxis=dict(
                tickmode="array",
                tickvals=Y,
                ticktext=[f"Trace {i+1}: {pd.to_datetime(ts).strftime('%m-%d %H:%M')}" for i, ts in enumerate(timestamps)],
                showgrid=True,
                gridcolor="#ecf0f1",
            ),
            zaxis=dict(tickformat=".2e", showgrid=True, gridcolor="#ecf0f1"),
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.2)),
            bgcolor="rgba(245, 247, 250, 0.5)",
        ),
        plot_bgcolor="#f5f7fa",
        paper_bgcolor="#ffffff",
        font=dict(color="#2c3e50", size=11),
        margin=dict(l=50, r=50, t=60, b=50),
    )

    chart_title = f"🔊 Sound Waterfall Spectrum - {num_traces} traces ({unit})"
    return fig, chart_title


# 6️⃣ Tải CSV
@callback(
    Output("sound-waterfall-download-data", "data", allow_duplicate=True),
    Input("sound-waterfall-download-btn", "n_clicks"),
    State("sound-waterfall-date-dropdown", "value"),
    State("position-dropdown", "value"),
    prevent_initial_call=True,
)
def download_sound_waterfall_data(n_clicks, selected_files, position):
    if not selected_files:
        return None

    dfs = []
    for filename in selected_files:
        df = load_sound_waveform_file(position, filename)
        if not df.empty:
            dfs.append(df)

    if not dfs:
        return None

    df_combined = pd.concat(dfs, keys=selected_files, names=['File'])
    start_ts = selected_files[0] if selected_files else "unknown"
    filename = f"Sound_Waterfall_{position}_{start_ts}.csv"
    return dcc.send_data_frame(df_combined.to_csv, filename, index=True)


