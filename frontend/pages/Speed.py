import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_speed_data

dash.register_page(__name__, path="/speed")

layout = html.Div(
    [
        get_vib_layout(),  # sidebar + dropdown position/unit

        # Store dữ liệu speed
        dcc.Store(id="speed-data", storage_type="memory"),

        # ===== Header (Date + Title + Download) =====
        dbc.Row(
            [
                dbc.Col(
                    html.Div([
                        html.Label("DATE RANGE", className="fw-bold text-secondary text-white mb-1"),
                        dcc.DatePickerRange(
                            id="speed-date-range",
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
                        id="speed-chart-title",
                        children="📈 SPEED",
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
                        id="speed-download-btn",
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
                dcc.Graph(id="speed-plot", style={"height": "520px"}),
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

        dcc.Download(id="speed-download-data"),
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
    Output("speed-data", "data"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def load_speed_on_page_open(pathname, position):
    if pathname != "/speed":
        return dash.no_update

    if not position:
        position = "Inboard"

    df = load_speed_data(position)
    if not df.empty and "Timestamp" in df.columns:
        df["Timestamp"] = pd.to_datetime(df["Timestamp"])

    return df.to_dict("records") if not df.empty else []


# 2️⃣ Set mặc định DatePickerRange = 3tháng cuối dữ liệu
@dash.callback(
    Output("speed-date-range", "start_date"),
    Output("speed-date-range", "end_date"),
    Input("speed-data", "data")
)
def set_default_date_range(data):
    if not data:
        return dash.no_update, dash.no_update

    df = pd.DataFrame(data)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    end_date = df["Timestamp"].max()
    start_date = end_date - pd.DateOffset(months=1) 
    return start_date.date(), end_date.date()

# 3️⃣ Vẽ biểu đồ Speed
@dash.callback(
    Output("speed-plot", "figure"),
    Output("speed-chart-title", "children"),
    Input("speed-date-range", "start_date"),
    Input("speed-date-range", "end_date"),
    Input("speed-data", "data"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_speed_plot(start_date, end_date, data, unit, position):
    if not data:
        return go.Figure(), "📈 SPEED"

    df = pd.DataFrame(data)
    if df.empty or "Timestamp" not in df.columns:
        return go.Figure(), "⚠️ Không có dữ liệu"

    df["Timestamp"] = pd.to_datetime(df["Timestamp"])  # Chuyển đổi sang datetime

    if not start_date or not end_date:
        start_date, end_date = df["Timestamp"].min().date(), df["Timestamp"].max().date()
    else:
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)

    if not unit:
        unit = "RPM"
    if not position:
        position = "Inboard"

    # Lọc dữ liệu trong phạm vi ngày
    mask = (df["Timestamp"] >= start_date) & (df["Timestamp"] <= end_date)
    df_plot = df.loc[mask].copy()

    # Xác định cột Speed (giả sử cột thứ 3 là Speed, điều chỉnh nếu khác)
    if "Speed" not in df_plot.columns and len(df.columns) > 2:
        df_plot["Speed"] = df_plot.iloc[:, 2].astype(float)  # Cột thứ 3 (index 2)

    # Fill NaN
    df_plot["Speed"] = df_plot["Speed"].fillna(method='ffill')

    # Vẽ biểu đồ
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_plot["Timestamp"],
        y=df_plot["Speed"],
        mode="markers",
        name=f"{position}",
        line=dict(color="#2E8B57", width=2),
        hovertemplate='<b>Thời gian:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                      '<b>Tốc độ:</b> %{y:.2f}<extra></extra>'
    ))

    fig.update_xaxes(
        tickformat="%Y-%m-%d %H:%M:%S",
        tickangle=45,
        dtick="21600000"  
    )
    fig.update_layout(
        title=f"Tốc độ theo thời gian - {position}",
        xaxis_title="Thời gian",
        yaxis_title=f"Tốc độ ({unit})",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#003366"),
        hovermode="x unified",
        margin=dict(l=40, r=20, t=40, b=40)
    )

    return fig, f"📈 Biểu đồ SPEED - {position}"


# 4️⃣ Tải CSV
@dash.callback(
    Output("speed-download-data", "data", allow_duplicate=True),
    Input("speed-download-btn", "n_clicks"),
    State("speed-data", "data"),
    State("position-dropdown", "value"),
    prevent_initial_call=True,
)
def download_speed_data(n_clicks, data, position):
    if not data:
        return None
    df = pd.DataFrame(data)
    return dcc.send_data_frame(df.to_csv, f"Speed_{position}.csv", index=False)
