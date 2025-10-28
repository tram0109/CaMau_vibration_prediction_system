import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
import numpy as np
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_humidity_data

dash.register_page(__name__, path="/humidity")


# ======================== HELPER FUNCTIONS ========================
def calculate_smooth_humidity(humidity, window_size=5):
    """Tính smooth humidity dùng moving average"""
    if not humidity or len(humidity) < window_size:
        return humidity
    
    humidity_array = np.array(humidity)
    smooth = np.convolve(humidity_array, np.ones(window_size)/window_size, mode='valid')
    
    # Pad lại để có độ dài bằng với original
    padding_start = (window_size - 1) // 2
    padding_end = window_size - 1 - padding_start
    
    if padding_start > 0:
        smooth = np.concatenate([humidity_array[:padding_start], smooth])
    if padding_end > 0:
        smooth = np.concatenate([smooth, humidity_array[-padding_end:]])
    
    return smooth.tolist()


layout = html.Div(
    [
        get_vib_layout(),  # sidebar + dropdown position/unit

        # Store dữ liệu humidity
        dcc.Store(id="humidity-data", storage_type="memory"),

        # ===== Header (Date + Title + Download) =====
        dbc.Row(
            [
                dbc.Col(
                    html.Div([
                        html.Label("DATE RANGE", className="fw-bold text-secondary text-white mb-1"),
                        dcc.DatePickerRange(
                            id="humidity-date-range",
                            display_format="DD/MM/YYYY",
                            start_date_placeholder_text="Start",
                            end_date_placeholder_text="End",
                            className="shadow-sm",
                            style={"width": "100%"},
                        )
                    ]),
                    width=3,
                ),

                dbc.Col(
                    html.H4(
                        id="humidity-chart-title",
                        children="💧 HUMIDITY",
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
                        id="humidity-download-btn",
                        n_clicks=0,
                        style={
                            "backgroundColor": "#0074D9",
                            "color": "white",
                            "border": "none",
                            "borderRadius": "8px",
                            "padding": "8px 16px",
                            "cursor": "pointer",
                            "fontWeight": "500",
                            "height": "38px",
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
                "boxShadow": "0 2px 6px rgba(0,0,0,0.1)",
            },
        ),

        # ===== Biểu đồ =====
        dbc.Row(
            dbc.Col(
                dcc.Graph(id="humidity-plot", style={"height": "520px"}),
                width=12,
            ),
            className="mt-2",
            style={
                "backgroundColor": "#F8FAFD",
                "padding": "15px",
                "borderRadius": "10px",
                "boxShadow": "0 1px 4px rgba(0,0,0,0.05)",
            },
        ),

        dcc.Download(id="humidity-download-data"),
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


# ============================================================== #
# 🔁 CALLBACKS
# ============================================================== #

# 1️⃣ Load dữ liệu khi mở trang hoặc chọn Inboard/Outboard
@dash.callback(
    Output("humidity-data", "data"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def load_humidity_on_page_open(pathname, position):
    if pathname != "/humidity":
        return dash.no_update

    if not position:
        position = "Inboard"

    df = load_humidity_data(position)
    if not df.empty and "Timestamp" in df.columns:
        df["Timestamp"] = pd.to_datetime(df["Timestamp"])

    return df.to_dict("records") if not df.empty else []


# 2️⃣ Set mặc định DatePickerRange = 1 tháng cuối dữ liệu
@dash.callback(
    Output("humidity-date-range", "start_date"),
    Output("humidity-date-range", "end_date"),
    Input("humidity-data", "data")
)
def set_default_date_range(data):
    if not data:
        return dash.no_update, dash.no_update

    df = pd.DataFrame(data)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    end_date = df["Timestamp"].max()
    start_date = end_date - pd.DateOffset(months=3) 
    return start_date.date(), end_date.date()

# 3️⃣ Vẽ biểu đồ Humidity với Smooth
@dash.callback(
    Output("humidity-plot", "figure"),
    Output("humidity-chart-title", "children"),
    Input("humidity-date-range", "start_date"),
    Input("humidity-date-range", "end_date"),
    Input("humidity-data", "data"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_humidity_plot(start_date, end_date, data, unit, position):
    if not data:
        return go.Figure(), "💧 HUMIDITY"

    df = pd.DataFrame(data)
    if df.empty or "Timestamp" not in df.columns:
        return go.Figure(), "⚠️ Không có dữ liệu"

    df["Timestamp"] = pd.to_datetime(df["Timestamp"])

    if not start_date or not end_date:
        start_date, end_date = df["Timestamp"].min().date(), df["Timestamp"].max().date()
    else:
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)

    if not unit:
        unit = "%RH"
    if not position:
        position = "Inboard"

    # Lọc dữ liệu trong phạm vi ngày
    mask = (df["Timestamp"] >= start_date) & (df["Timestamp"] <= end_date)
    df_plot = df.loc[mask].copy()

    # Xác định cột Humidity
    if "Humidity" not in df_plot.columns and len(df.columns) > 2:
        df_plot["Humidity"] = df_plot.iloc[:, 2].astype(float)

    # Fill NaN
    df_plot["Humidity"] = df_plot["Humidity"].fillna(method='ffill')

    # Tính smooth humidity
    humidity_values = df_plot["Humidity"].tolist()
    smooth_humidity = calculate_smooth_humidity(humidity_values, window_size=5)

    # Tính max humidity + 10% padding
    max_humidity = max(humidity_values) if humidity_values else 100
    y_max = max_humidity * 1.1

    # Vẽ biểu đồ
    fig = go.Figure()
    
    # Thêm data points (xanh lá)
    fig.add_trace(go.Scatter(
        x=df_plot["Timestamp"],
        y=humidity_values,
        mode="lines+markers",
        name="Humidity",
        line=dict(color="#1abc9c", width=2),
        marker=dict(size=4, color="#1abc9c"),
        hovertemplate='<b>Thời gian:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                      '<b>Độ ẩm:</b> %{y:.2f} %<extra></extra>'
    ))

    # Thêm smooth line (vàng/cam)
    fig.add_trace(go.Scatter(
        x=df_plot["Timestamp"],
        y=smooth_humidity,
        mode="lines",
        name="Smooth Humidity",
        line=dict(color="#f39c12", width=2, dash='solid'),
        hovertemplate='<b>Thời gian:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                      '<b>Smooth:</b> %{y:.2f} %<extra></extra>'
    ))

    max_y = df_plot["Humidity"].max()
    buffer = max_y * 0.1  # Buffer 10% để có khoảng trống trên đỉnh

    tickvals = pd.date_range(
        start=df["Timestamp"].min(), 
        end=df["Timestamp"].max(), 
        freq="1D"  # mỗi ngày 1 tick, vẫn giữ giờ thực trong dữ liệu
    )

    fig.update_yaxes(
        range=[0, max_y + buffer],
        tickformat=".0f",
        gridcolor="#E0E0E0",
    )

    fig.update_xaxes(
        tickvals= tickvals,
        tickformat="%d-%b-%Y %H:%M:%S",
        tickangle=-90,
        showgrid=True,
        showline=True,
        ticklabelmode="instant",
        ticks="outside",        
        showticklabels=True,      
        tickfont=dict(size=10, color="black"),
        linecolor="black",       
    )
    
    fig.update_layout(
        title=f"Độ ẩm theo thời gian - {position}",
        xaxis_title="Thời gian",
        yaxis_title=f"Độ ẩm (%rH)",
        yaxis=dict(
            range=[0, y_max],
            zeroline=True,
            zerolinecolor='#666'
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#003366"),
        hovermode="x unified",
        margin=dict(l=40, r=20, t=40, b=40),
        showlegend=True,
        legend=dict(
            x=0.01,
            y=0.99,
            bgcolor='rgba(255, 255, 255, 0.8)',
            bordercolor='#ccc',
            borderwidth=1
        )
    )

    return fig, f"💧 Biểu đồ HUMIDITY - {position}"


# 4️⃣ Tải CSV
@dash.callback(
    Output("humidity-download-data", "data", allow_duplicate=True),
    Input("humidity-download-btn", "n_clicks"),
    State("humidity-data", "data"),
    State("position-dropdown", "value"),
    prevent_initial_call=True,
)
def download_humidity_data(n_clicks, data, position):
    if not data:
        return None
    df = pd.DataFrame(data)
    return dcc.send_data_frame(df.to_csv, f"Humidity_{position}.csv", index=False)