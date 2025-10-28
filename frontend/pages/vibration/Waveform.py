import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_waveform_list, load_waveform_file

dash.register_page(__name__, path="/vibration/waveform")

PAGE_NAME = "Waveform"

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
                                id="waveform-date-dropdown",
                                placeholder="Chọn thời gian đo...",
                                clearable=False,
                                style={
                                    # "backgroundColor": "#FFFFFF",
                                    "borderRadius": "10px",
                                    # "border": "2px solid #1B5E91",
                                    # "boxShadow": "0 2px 6px rgba(0,0,0,0.15)",
                                    # "color": "#1E3A5F",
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
                        id="waveform-chart-title",
                        children="📊 Waveform - Trục X",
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
                        id="waveform-download-btn",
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
                    dcc.Tabs(
                        id="waveform-axis-tabs",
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
                dbc.Col(dcc.Graph(id="waveform-plot", style={"height": "600px"}), width=12),
            ],
            style={"backgroundColor": "#F8FAFD", "padding": "15px", "borderRadius": "10px"},
        ),
        dcc.Download(id="waveform-download-data"),
    ],
    style={"margin": "40px", "backgroundColor": "#F8FAFD", "minHeight": "100vh"},
)

# ==============================================================
# 🔁 CALLBACKS
# ==============================================================

# 1️⃣ Lấy danh sách thời gian đo từ các file
@dash.callback(
    Output("waveform-date-dropdown", "options"),
    Output("waveform-date-dropdown", "value"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def update_time_dropdown(pathname, position):
    if pathname != "/vibration/waveform":
        return [], None
    if not position:
        position = "Inboard"

    file_list = load_waveform_list(position)
    if not file_list:
        return [], None

    latest_file = file_list[-1]["value"]
    return file_list, latest_file


# 2️⃣ Vẽ waveform 30.400 mẫu khi chọn thời gian (file)
@dash.callback(
    Output("waveform-plot", "figure"),
    Output("waveform-chart-title", "children"),
    Input("waveform-axis-tabs", "value"),
    Input("waveform-date-dropdown", "value"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_waveform_plot(axis, selected_file, unit, position):
    if not selected_file:
        return go.Figure(), "📊 Biểu đồ Waveform"

    df = load_waveform_file(position, selected_file)
    if df.empty:
        return go.Figure(), "⚠️ Không có dữ liệu"

    df_plot = df.head(30400).copy()

    waveform_col = f"Vib Waveform Data(Vib-{axis}) Acceleration (g)"
    if waveform_col not in df_plot.columns:
        return go.Figure(), f"⚠️ Không có dữ liệu cho trục {axis}"

    df_plot[waveform_col] = df_plot[waveform_col].ffill()
    timestamp = df_plot["Timestamp"].iloc[0] if "Timestamp" in df_plot.columns else "N/A"

    if not unit:
        unit = "g"

    fig = go.Figure()
    fig.add_trace(go.Scattergl(
        x=df_plot["Time(sec)"],
        y=df_plot[waveform_col],
        mode="lines",
        line=dict(color="#2E8B57"),
        hovertemplate='<b>Thời gian mẫu</b>: %{x:.6f}s<br><b>Giá trị</b>: %{y:.2f} ' + unit + '<extra></extra>'
    ))

    fig.update_layout(
        title=f"Waveform {timestamp} - Trục {axis}",
        xaxis_title="Thời gian mẫu (giây)",
        yaxis_title=f"Giá trị ({unit})",
        plot_bgcolor="#F8FAFD",
        paper_bgcolor="#F8FAFD",
        font=dict(color="#003366"),
        hovermode="x unified",
        margin=dict(l=40, r=20, t=40, b=40),
    )

    chart_title = f"📊 Waveform - {timestamp} - Trục {axis} ({unit})"
    return fig, chart_title
