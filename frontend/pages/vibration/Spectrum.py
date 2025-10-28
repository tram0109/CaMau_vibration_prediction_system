import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import dash_bootstrap_components as dbc
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_waveform_list, load_waveform_file

dash.register_page(__name__, path="/vibration/spectrum")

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
                                id="spectrum-date-dropdown",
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
                    width=3,
                ),
                dbc.Col(
                    html.H4(
                        id="spectrum-chart-title",
                        children="📈 Biểu đồ Spectrum (FFT)",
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
                        id="spectrum-download-btn",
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

        # ==============================================================
        # 🔹 Tabs trục và Tabs phổ
        # ==============================================================
        dbc.Row(
            [
                # Tabs trục X, Y, Z
                dbc.Col(
                    dcc.Tabs(
                        id="spectrum-axis-tabs",
                        value="X",
                        children=[
                            dcc.Tab(label="Trục X", value="X", className="custom-tab", selected_className="custom-tab--selected"),
                            dcc.Tab(label="Trục Y", value="Y", className="custom-tab", selected_className="custom-tab--selected"),
                            dcc.Tab(label="Trục Z", value="Z", className="custom-tab", selected_className="custom-tab--selected"),
                        ],
                        className="custom-tabs-container",
                    ),
                    width=12,
                ),

                # Tabs loại phổ RPM / BPFI / BPFO / BSF
                dbc.Col(
                    dcc.Tabs(
                        id="spectrum-type-tabs",
                        value="RPM",
                        children=[
                            dcc.Tab(label="RPM", value="RPM", className="custom-tab", selected_className="custom-tab--selected"),
                            dcc.Tab(label="BPFI", value="BPFI", className="custom-tab", selected_className="custom-tab--selected"),
                            dcc.Tab(label="BPFO", value="BPFO", className="custom-tab", selected_className="custom-tab--selected"),
                            dcc.Tab(label="BSF", value="BSF", className="custom-tab", selected_className="custom-tab--selected"),
                        ],
                        className="custom-tabs-container",
                    ),
                    width=12,
                ),

                # 🔘 Nút điều khiển hiển thị
                html.Div(
                    [
                        dbc.Checklist(
                            options=[{"label": "Hiển thị marker đặc trưng", "value": "show_markers"}],
                            value=["show_markers"],
                            id="spectrum-show-markers",
                            switch=True,
                            inline=True,
                            style={"marginTop": "10px", "marginLeft": "15px"},
                        ),
                        dbc.Checklist(
                            options=[{"label": "Log scale (biên độ)", "value": "log_scale"}],
                            value=[],
                            id="spectrum-log-scale",
                            switch=True,
                            inline=True,
                            style={"marginTop": "10px", "marginLeft": "40px"},
                        ),
                    ],
                    style={"display": "flex", "alignItems": "center", "gap": "20px"},
                ),

                # Biểu đồ
                dbc.Col(
                    dcc.Graph(id="spectrum-plot", style={"height": "600px"}),
                    width=12,
                ),
            ],
            style={"backgroundColor": "#F8FAFD", "padding": "15px", "borderRadius": "10px"},
        ),

        dcc.Download(id="spectrum-download-data"),
    ],
    style={"margin": "40px", "backgroundColor": "#F8FAFD", "minHeight": "100vh"},
)

# ==============================================================
# 🔁 CALLBACKS
# ==============================================================

# 1️⃣ Dropdown thời gian
@dash.callback(
    Output("spectrum-date-dropdown", "options"),
    Output("spectrum-date-dropdown", "value"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def update_spectrum_dropdown(pathname, position):
    if pathname != "/vibration/spectrum":
        return [], None

    file_list = load_waveform_list(position)
    if not file_list:
        return [], None

    latest_file = file_list[-1]["value"]
    return file_list, latest_file


# 2️⃣ FFT + marker + log scale + harmonics
@dash.callback(
    Output("spectrum-plot", "figure"),
    Output("spectrum-chart-title", "children"),
    Input("spectrum-axis-tabs", "value"),
    Input("spectrum-type-tabs", "value"),
    Input("spectrum-date-dropdown", "value"),
    Input("spectrum-show-markers", "value"),
    Input("spectrum-log-scale", "value"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_spectrum_plot(axis, spec_type, selected_file, show_opts, log_opts, unit, position):
    if not selected_file:
        return go.Figure(), "📈 Biểu đồ Spectrum (FFT)"

    df = load_waveform_file(position, selected_file)
    if df.empty:
        return go.Figure(), "⚠️ Không có dữ liệu waveform"

    time_col = "Time(sec)"
    wave_col = f"Vib Waveform Data(Vib-{axis}) Acceleration (g)"
    if wave_col not in df.columns or time_col not in df.columns:
        return go.Figure(), f"⚠️ Thiếu cột {wave_col} hoặc {time_col}"

    df_proc = df.head(30400)
    time = df_proc[time_col].values
    signal = df_proc[wave_col].fillna(0).astype(float).values
    n = len(signal)
    if n < 2:
        return go.Figure(), "⚠️ Không đủ dữ liệu để tính FFT"

    dt = np.mean(np.diff(time))
    if dt <= 0 or np.isnan(dt):
        dt = 1e-3

    freq = np.fft.rfftfreq(n, dt)
    fft_mag = np.abs(np.fft.rfft(signal)) * 2.0 / n

    # --- Thông số chuẩn ---
    RPM_Hz = 2930 / 60.0
    freqs = {
        "RPM": RPM_Hz,
        "VPF": 586.0,
        "BPFI": 529.6,
        "BPFO": 398.1,
        "BSF": 166.7,
    }
    colors = {
        "RPM": "#ff7f0e",
        "VPF": "#2ca02c",
        "BPFI": "#d62728",
        "BPFO": "#9467bd",
        "BSF": "#8c564b",
    }

    fig = go.Figure()
    fig.add_trace(go.Scattergl(
        x=freq,
        y=fft_mag,
        mode="lines",
        line=dict(color="#2E8B57"),
        name="FFT",
        hovertemplate='<b>Tần số</b>: %{x:.1f} Hz<br><b>Biên độ</b>: %{y:.6f} g<extra></extra>'
    ))

    if "show_markers" in show_opts:
        shapes = []
        annotations = []

        # Marker chính
        for name, f0 in freqs.items():
            if f0 > freq.max():
                continue
            idx = (np.abs(freq - f0)).argmin()
            amp = float(fft_mag[idx])
            shapes.append({
                "type": "line",
                "x0": f0, "x1": f0,
                "y0": 0, "y1": max(fft_mag) * 1.05,
                "line": {"color": colors[name], "width": 3 if name == spec_type else 1.5, "dash": "dot"},
            })
            annotations.append({
                "x": f0,
                "y": amp * 1.05,
                "text": f"{name}<br>{f0:.1f} Hz",
                "showarrow": True,
                "arrowhead": 2,
                "ax": 0,
                "ay": -30,
                "font": {"size": 11, "color": colors[name]},
                "bgcolor": "rgba(255,255,255,0.8)",
            })

        # Harmonics của RPM
        for i in range(2, 5):
            hfreq = RPM_Hz * i
            if hfreq > freq.max():
                continue
            idx = (np.abs(freq - hfreq)).argmin()
            amp = float(fft_mag[idx])
            shapes.append({
                "type": "line",
                "x0": hfreq, "x1": hfreq,
                "y0": 0, "y1": max(fft_mag) * 1.05,
                "line": {"color": "#ffbb78", "width": 1.5, "dash": "dot"},
            })
            annotations.append({
                "x": hfreq,
                "y": amp * 1.05,
                "text": f"{i}×RPM<br>{hfreq:.1f} Hz",
                "showarrow": True,
                "arrowhead": 2,
                "ax": 0,
                "ay": -30,
                "font": {"size": 10, "color": "#ffbb78"},
                "bgcolor": "rgba(255,255,255,0.8)",
            })

        fig.update_layout(shapes=shapes, annotations=annotations)

    yaxis_type = "log" if "log_scale" in log_opts else "linear"

    fig.update_layout(
        title=f"Spectrum {spec_type} – {selected_file} – Trục {axis}",
        xaxis_title="Tần số (Hz)",
        yaxis_title=f"Biên độ ({unit or 'g'})",
        xaxis=dict(range=[0, 1500]),
        yaxis=dict(type=yaxis_type),
        plot_bgcolor="#F8FAFD",
        paper_bgcolor="#F8FAFD",
        font=dict(color="#003366"),
        hovermode="x unified",
        margin=dict(l=40, r=20, t=40, b=40),
    )
    

    chart_title = f"📈 Spectrum {spec_type} – Trục {axis} – {selected_file}"
    return fig, chart_title
