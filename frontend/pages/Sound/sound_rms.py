import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
from components.vib_interface import get_vib_layout
from backend.utils.data_loader import load_sound_rms

dash.register_page(__name__, path="/sound/rms")

layout = html.Div(
    [
        get_vib_layout(),  # sidebar + dropdown position/unit

        # Store dữ liệu sound rms
        dcc.Store(id="sound-rms-data", storage_type="memory"),

        # ===== Header (Date + Title + Download) =====
        dbc.Row(
            [
                dbc.Col(
                    html.Div([
                        html.Label("DATE RANGE", className="fw-bold text-secondary text-white mb-1"),
                        dcc.DatePickerRange(
                            id="sound-rms-date-range",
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
                        id="sound-rms-chart-title",
                        children="🔊 SOUND RMS",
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
                        id="sound-rms-download-btn",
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
                dcc.Graph(id="sound-rms-plot", style={"height": "520px"}),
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

        dcc.Download(id="sound-rms-download-data"),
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
    Output("sound-rms-data", "data"),
    Input("url", "pathname"),
    Input("position-dropdown", "value"),
)
def load_sound_rms_on_page_open(pathname, position):
    if pathname != "/sound/rms":
        return dash.no_update

    if not position:
        position = "Inboard"

    df = load_sound_rms(position)
    if not df.empty and "Timestamp" in df.columns:
        df["Timestamp"] = pd.to_datetime(df["Timestamp"])

    return df.to_dict("records") if not df.empty else []


# 2️⃣ Set mặc định DatePickerRange = 1 tháng cuối dữ liệu
@dash.callback(
    Output("sound-rms-date-range", "start_date"),
    Output("sound-rms-date-range", "end_date"),
    Input("sound-rms-data", "data")
)
def set_default_date_range(data):
    if not data:
        return dash.no_update, dash.no_update

    df = pd.DataFrame(data)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    end_date = df["Timestamp"].max()
    start_date = end_date - pd.DateOffset(months=1) 
    return start_date.date(), end_date.date()

# 3️⃣ Vẽ biểu đồ Sound RMS
@dash.callback(
    Output("sound-rms-plot", "figure"),
    Output("sound-rms-chart-title", "children"),
    Input("sound-rms-date-range", "start_date"),
    Input("sound-rms-date-range", "end_date"),
    Input("sound-rms-data", "data"),
    State("unit-dropdown", "value"),
    State("position-dropdown", "value"),
)
def update_sound_rms_plot(start_date, end_date, data, unit, position):
    if not data:
        return go.Figure(), "🔊 SOUND RMS"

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
        unit = ""  # No specific unit for sound RMS, or adjust as needed
    if not position:
        position = "Inboard"

    # Lọc dữ liệu trong phạm vi ngày
    mask = (df["Timestamp"] >= start_date) & (df["Timestamp"] <= end_date)
    df_plot = df.loc[mask].copy()

    # Xác định cột Sound_RMS (or RMS if available)
    if "Sound_RMS" not in df_plot.columns and len(df.columns) > 1:
        df_plot["Sound_RMS"] = df_plot.iloc[:, 1].astype(float)  # Assume second column is Sound_RMS

    # Fill NaN
    df_plot["Sound_RMS"] = df_plot["Sound_RMS"].fillna(method='ffill')

    # Vẽ biểu đồ
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_plot["Timestamp"],
        y=df_plot["Sound_RMS"],
        mode="lines+markers",
        name=f"{position}",
        line=dict(color="#E74C3C", width=2),
        marker=dict(size=4),
        hovertemplate='<b>Thời gian:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                      '<b>Sound_RMS:</b> %{y:.2f}<extra></extra>'
    ))
    
    max_y = df_plot["Sound_RMS"].max()
    buffer = max_y * 0.1  # Buffer 10% để có khoảng trống trên đỉnh

    tickvals = pd.date_range(
        start=df_plot["Timestamp"].min(),  # Use df_plot for filtered data
        end=df_plot["Timestamp"].max(), 
        freq="1D"  # mỗi ngày 1 tick, vẫn giữ giờ thực trong dữ liệu
    )

    fig.update_yaxes(
        range=[0, max_y + buffer],
        tickformat=".2f",  # Adjust for Sound_RMS precision
        gridcolor="#E0E0E0",
    )

    fig.update_xaxes(
        tickvals=tickvals,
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
        title=f"Sound RMS theo thời gian - {position}",
        xaxis_title="Thời gian",
        yaxis_title=f"Sound_RMS (dB)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#003366"),
        hovermode="x unified",
        margin=dict(l=40, r=20, t=40, b=40)
    )

    return fig, f"🔊 Biểu đồ SOUND RMS - {position}"


# 4️⃣ Tải CSV
@dash.callback(
    Output("sound-rms-download-data", "data", allow_duplicate=True),
    Input("sound-rms-download-btn", "n_clicks"),
    State("sound-rms-data", "data"),
    State("position-dropdown", "value"),
    prevent_initial_call=True,
)
def download_sound_rms_data(n_clicks, data, position):
    if not data:
        return None
    df = pd.DataFrame(data)
    return dcc.send_data_frame(df.to_csv, f"Sound_RMS_{position}.csv", index=False)