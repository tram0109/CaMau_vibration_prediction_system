import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
from datetime import datetime
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_rms_data

dash.register_page(__name__, path="/vibration/rms")

PAGE_NAME = "RMS"

# ==============================================================
# 🎨 GIAO DIỆN
# ==============================================================
layout = html.Div(
    [
        get_vib_layout(),
        # Store dữ liệu RMS
        dcc.Store(id="rms-data", storage_type="memory"),
        dbc.Row(
            [
                dbc.Col(
                    html.Div([
                        html.Label("DATE RANGE", className="fw-bold text-secondary text-white mb-0 "),
                        dcc.DatePickerRange(
                            id="rms-date-range",
                            display_format="DD/MM/YYYY",
                            style={
                                # "backgroundColor": "white",
                                # "borderRadius": "8px",
                                # "padding": "4px 8px",
                                # "border": "1px solid #ccc",
                                "width": "100%",
                                "height": "38px",
                            },
                            className="shadow-sm",
                        )
                    ], style={'display': 'flex', 'flexDirection': 'column', 'gap': '6px'}),
                    width=3,
                ),
                dbc.Col(
                    html.H4(
                        id="rms-chart-title",
                        children="📊 RMS - Trục X",
                        style={
                            "textAlign": "center",
                            "fontWeight": "600",
                            "color": "white",
                            "margin": "0",
                            "fontSize": "20px",
                        },
                    ),
                    width=6,
                    style={
                        "display": "flex",
                        "alignItems": "center",
                        "justifyContent": "center",
                    },
                ),
                dbc.Col(
                    html.Button(
                        "⬇️",
                        id="rms-download-btn",
                        n_clicks=0,
                        style={
                            "backgroundColor": "#0074D9",
                            "color": "white",
                            "border": "none",
                            "borderRadius": "8px",
                            "padding": "6px 14px",
                            "cursor": "pointer",
                            "fontWeight": "500",
                            "float": "right",
                        },
                    ),
                    width=3,
                    style={"textAlign": "right"},
                ),
            ],
            align="center",
            justify="between",
            style={
                "padding": "10px 20px",
                "backgroundColor": "#4682B4",
                "borderRadius": "8px",
                "marginBottom": "15px",
                "display": "flex",
                "alignItems": "center",
            },
        ),
        dbc.Row(
            [
                dbc.Col(
                    dcc.Tabs(
                        id="rms-axis-tabs",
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
                dbc.Col(
                    dcc.Graph(id="rms-plot", style={"height": "500px"}),
                    width=12,
                ),
            ],
            className="mt-2",
            style={
                "backgroundColor": "#F8FAFD",
                "padding": "15px",
                "borderRadius": "10px",
            },
        ),
        dcc.Download(id="rms-download-data"),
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

# 1️⃣ Load dữ liệu khi mở trang hoặc chọn Inboard/Outboard
@dash.callback(
    Output("rms-data", "data"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def load_rms_on_page_open(pathname, position):
    if pathname != "/vibration/rms":
        return dash.no_update

    if not position:
        position = "Inboard"

    df = load_rms_data(position)
    if not df.empty and "Timestamp" in df.columns:
        df["Timestamp"] = pd.to_datetime(df["Timestamp"])

    return df.to_dict("records") if not df.empty else []

# 2️⃣ Set mặc định DatePickerRange 
@dash.callback(
    Output("rms-date-range", "start_date"),
    Output("rms-date-range", "end_date"),
    Input("rms-data", "data")
)
def set_default_date_range(data):
    if not data:
        return dash.no_update, dash.no_update

    df = pd.DataFrame(data)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    end_date = df["Timestamp"].max()
    start_date = end_date - pd.DateOffset(days=7) 
    return start_date.date(), end_date.date()

# 3️⃣ Vẽ biểu đồ RMS
@dash.callback(
    Output("rms-plot", "figure"),
    Output("rms-chart-title", "children"),
    Input("rms-axis-tabs", "value"),
    Input("rms-date-range", "start_date"),
    Input("rms-date-range", "end_date"),
    Input("rms-data", "data"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_rms_plot(axis, start_date, end_date, data, unit, position):
    if not data or not isinstance(data, list) or len(data) == 0:
        return go.Figure(), "📊 Biểu đồ RMS - Không có dữ liệu"

    df = pd.DataFrame(data)
    if df.empty or "Timestamp" not in df.columns:
        return go.Figure(), "📊 Biểu đồ RMS - Dữ liệu không hợp lệ"

    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors='coerce')
    if df["Timestamp"].isna().all():
        return go.Figure(), "📊 Biểu đồ RMS - Lỗi định dạng thời gian"

    if not start_date or not end_date:
        start_date = df["Timestamp"].max() - pd.DateOffset(days=7)
        end_date = df["Timestamp"].max()
    else:
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)

    if not unit:
        unit = "mm/s"
    if not position:
        position = "Inboard"

    # Lọc dữ liệu trong phạm vi ngày
    mask = (df["Timestamp"] >= start_date) & (df["Timestamp"] <= end_date)
    df_plot = df.loc[mask].copy()
    print(f"Filtered data shape: {df_plot.shape}")  # Debug: Kiểm tra số lượng dữ liệu sau khi lọc

    # Xác định cột RMS cho trục được chọn
    if axis not in df_plot.columns:
        possible_cols = [c for c in df_plot.columns if axis.lower() in c.lower() and "rms" in c.lower()]
        if possible_cols:
            df_plot[axis] = df_plot[possible_cols[0]]
        else:
            df_plot[axis] = 0
    elif df_plot[axis].isna().all():
        return go.Figure(), f"📊 Biểu đồ RMS - Trục {axis} không có dữ liệu"

    # Fill NaN
    df_plot[axis] = df_plot[axis].ffill()

    # Kiểm tra dữ liệu trước khi vẽ
    if df_plot.empty or df_plot[axis].isna().all():
        return go.Figure(), f"📊 Biểu đồ RMS - Không có dữ liệu để vẽ cho trục {axis}"

    # Vẽ biểu đồ
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_plot["Timestamp"],
        y=df_plot[axis],
        mode="lines+markers",
        name=f"{position.capitalize()} - Trục {axis}",
        line=dict(color="#2E8B57"),
        hovertemplate='<b>Thời gian</b>: %{x|%d/%m/%Y %H:%M}<br><b>Giá trị RMS</b>: %{y:.2f} ' + unit + '<br><extra></extra>'
    ))

    fig.update_xaxes(
        tickformat="%d/%m/%Y %H:%M",
        tickangle=45,
        dtick="7200000"  
    )
    fig.update_layout(
        title=f"RMS theo thời gian - Trục {axis}",
        xaxis_title="Thời gian",
        yaxis_title=f"Giá trị RMS ({unit})",
        plot_bgcolor="#F8FAFD",
        paper_bgcolor="#F8FAFD",
        font=dict(color="#003366"),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="white", font_size=12, font_color="#003366"),
        margin=dict(l=40, r=20, t=40, b=40)
    )

    chart_title = f"📊 Biểu đồ RMS - Trục {axis} ({unit})"
    return fig, chart_title

# 4️⃣ Tải CSV
@dash.callback(
    Output("rms-download-data", "data", allow_duplicate=True),
    Input("rms-download-btn", "n_clicks"),
    State("rms-data", "data"),
    State("position-dropdown", "value"),
    State("unit-dropdown", "value"),
    prevent_initial_call=True,
)
def download_rms_data(n_clicks, data, position, unit):
    if not data:
        return None
    df = pd.DataFrame(data)
    return dcc.send_data_frame(df.to_csv, f"RMS_data_{position}_{unit}.csv", index=False)