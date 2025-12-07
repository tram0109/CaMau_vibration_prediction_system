# import dash
# from dash import html, dcc, Input, Output, State
# import plotly.graph_objects as go
# import pandas as pd
# import dash_bootstrap_components as dbc
# import numpy as np
# from components.vib_interface import get_vib_layout
# from backend.utils.data_loader import load_humidity_data

# dash.register_page(__name__, path="/humidity")


# # ======================== HELPER FUNCTIONS ========================
# def calculate_smooth_humidity(humidity, window_size=5):
#     """Tính smooth humidity dùng moving average"""
#     if not humidity or len(humidity) < window_size:
#         return humidity
    
#     humidity_array = np.array(humidity)
#     smooth = np.convolve(humidity_array, np.ones(window_size)/window_size, mode='valid')
    
#     # Pad lại để có độ dài bằng với original
#     padding_start = (window_size - 1) // 2
#     padding_end = window_size - 1 - padding_start
    
#     if padding_start > 0:
#         smooth = np.concatenate([humidity_array[:padding_start], smooth])
#     if padding_end > 0:
#         smooth = np.concatenate([smooth, humidity_array[-padding_end:]])
    
#     return smooth.tolist()


# layout = html.Div(
#     [
#         get_vib_layout(),  # sidebar + dropdown position/unit

#         # Store dữ liệu humidity
#         dcc.Store(id="humidity-data", storage_type="memory"),

#         # ===== Header (Date + Title + Download) =====
#         dbc.Row(
#             [
#                 dbc.Col(
#                     html.Div([
#                         html.Label("DATE RANGE", className="fw-bold text-secondary text-white mb-1"),
#                         dcc.DatePickerRange(
#                             id="humidity-date-range",
#                             display_format="DD/MM/YYYY",
#                             start_date_placeholder_text="Start",
#                             end_date_placeholder_text="End",
#                             className="shadow-sm",
#                             style={"width": "100%"},
#                         )
#                     ]),
#                     width=3,
#                 ),

#                 dbc.Col(
#                     html.H4(
#                         id="humidity-chart-title",
#                         children="💧 HUMIDITY",
#                         style={
#                             "textAlign": "center",
#                             "fontWeight": "600",
#                             "color": "white",
#                             "margin": "0",
#                             "fontSize": "20px",
#                         },
#                     ),
#                     width=6,
#                     style={"display": "flex", "alignItems": "center", "justifyContent": "center"},
#                 ),

#                 dbc.Col(
#                     html.Button(
#                         "⬇️",
#                         id="humidity-download-btn",
#                         n_clicks=0,
#                         style={
#                             "backgroundColor": "#0074D9",
#                             "color": "white",
#                             "border": "none",
#                             "borderRadius": "8px",
#                             "padding": "8px 16px",
#                             "cursor": "pointer",
#                             "fontWeight": "500",
#                             "height": "38px",
#                             "float": "right",
#                         },
#                     ),
#                     width=3,
#                     style={"textAlign": "right"},
#                 ),
#             ],
#             align="center",
#             justify="between",
#             style={
#                 "padding": "10px 20px",
#                 "backgroundColor": "#4682B4",
#                 "borderRadius": "8px",
#                 "marginBottom": "15px",
#                 "display": "flex",
#                 "alignItems": "center",
#                 "boxShadow": "0 2px 6px rgba(0,0,0,0.1)",
#             },
#         ),

#         # ===== Biểu đồ =====
#         dbc.Row(
#             dbc.Col(
#                 dcc.Graph(id="humidity-plot", style={"height": "520px"}),
#                 width=12,
#             ),
#             className="mt-2",
#             style={
#                 "backgroundColor": "#F8FAFD",
#                 "padding": "15px",
#                 "borderRadius": "10px",
#                 "boxShadow": "0 1px 4px rgba(0,0,0,0.05)",
#             },
#         ),

#         dcc.Download(id="humidity-download-data"),
#     ],
#     style={
#         "marginLeft": "40px",
#         "marginTop": "40px",
#         "paddingRight": "20px",
#         "paddingBottom": "20px",
#         "backgroundColor": "#F8FAFD",
#         "minHeight": "100vh",
#     },
# )


# # ============================================================== #
# # 🔁 CALLBACKS
# # ============================================================== #

# # 1️⃣ Load dữ liệu khi mở trang hoặc chọn Inboard/Outboard
# @dash.callback(
#     Output("humidity-data", "data"),
#     Input("url", "pathname"),
#     Input("position-dropdown", "value"),
# )
# def load_humidity_on_page_open(pathname, position):
#     if pathname != "/humidity":
#         return dash.no_update

#     if not position:
#         position = "Inboard"

#     df = load_humidity_data(position)
#     if not df.empty and "Timestamp" in df.columns:
#         df["Timestamp"] = pd.to_datetime(df["Timestamp"])

#     return df.to_dict("records") if not df.empty else []


# # 2️⃣ Set mặc định DatePickerRange = 1 tháng cuối dữ liệu
# @dash.callback(
#     Output("humidity-date-range", "start_date"),
#     Output("humidity-date-range", "end_date"),
#     Input("humidity-data", "data")
# )
# def set_default_date_range(data):
#     if not data:
#         return dash.no_update, dash.no_update

#     df = pd.DataFrame(data)
#     df["Timestamp"] = pd.to_datetime(df["Timestamp"])
#     end_date = df["Timestamp"].max()
#     start_date = end_date - pd.DateOffset(months=3) 
#     return start_date.date(), end_date.date()

# # 3️⃣ Vẽ biểu đồ Humidity với Smooth
# @dash.callback(
#     Output("humidity-plot", "figure"),
#     Output("humidity-chart-title", "children"),
#     Input("humidity-date-range", "start_date"),
#     Input("humidity-date-range", "end_date"),
#     Input("humidity-data", "data"),
#     State("unit-dropdown", "value"),
#     State("position-dropdown", "value"),
# )
# def update_humidity_plot(start_date, end_date, data, unit, position):
#     if not data:
#         return go.Figure(), "💧 HUMIDITY"

#     df = pd.DataFrame(data)
#     if df.empty or "Timestamp" not in df.columns:
#         return go.Figure(), "⚠️ Không có dữ liệu"

#     df["Timestamp"] = pd.to_datetime(df["Timestamp"])

#     if not start_date or not end_date:
#         start_date, end_date = df["Timestamp"].min().date(), df["Timestamp"].max().date()
#     else:
#         start_date = pd.to_datetime(start_date)
#         end_date = pd.to_datetime(end_date)

#     if not unit:
#         unit = "%RH"
#     if not position:
#         position = "Inboard"

#     # Lọc dữ liệu trong phạm vi ngày
#     mask = (df["Timestamp"] >= start_date) & (df["Timestamp"] <= end_date)
#     df_plot = df.loc[mask].copy()

#     # Xác định cột Humidity
#     if "Humidity" not in df_plot.columns and len(df.columns) > 2:
#         df_plot["Humidity"] = df_plot.iloc[:, 2].astype(float)

#     # Fill NaN
#     df_plot["Humidity"] = df_plot["Humidity"].fillna(method='ffill')

#     # Tính smooth humidity
#     humidity_values = df_plot["Humidity"].tolist()
#     smooth_humidity = calculate_smooth_humidity(humidity_values, window_size=5)

#     # Tính max humidity + 10% padding
#     max_humidity = max(humidity_values) if humidity_values else 100
#     y_max = max_humidity * 1.1

#     # Vẽ biểu đồ
#     fig = go.Figure()
    
#     # Thêm data points (xanh lá)
#     fig.add_trace(go.Scatter(
#         x=df_plot["Timestamp"],
#         y=humidity_values,
#         mode="lines+markers",
#         name="Humidity",
#         line=dict(color="#1abc9c", width=2),
#         marker=dict(size=4, color="#1abc9c"),
#         hovertemplate='<b>Thời gian:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
#                       '<b>Độ ẩm:</b> %{y:.2f} %<extra></extra>'
#     ))

#     # Thêm smooth line (vàng/cam)
#     fig.add_trace(go.Scatter(
#         x=df_plot["Timestamp"],
#         y=smooth_humidity,
#         mode="lines",
#         name="Smooth Humidity",
#         line=dict(color="#f39c12", width=2, dash='solid'),
#         hovertemplate='<b>Thời gian:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
#                       '<b>Smooth:</b> %{y:.2f} %<extra></extra>'
#     ))

#     max_y = df_plot["Humidity"].max()
#     buffer = max_y * 0.1  # Buffer 10% để có khoảng trống trên đỉnh

#     tickvals = pd.date_range(
#         start=df["Timestamp"].min(), 
#         end=df["Timestamp"].max(), 
#         freq="1D"  # mỗi ngày 1 tick, vẫn giữ giờ thực trong dữ liệu
#     )

#     fig.update_yaxes(
#         range=[0, max_y + buffer],
#         tickformat=".0f",
#         gridcolor="#E0E0E0",
#     )

#     fig.update_xaxes(
#         tickvals= tickvals,
#         tickformat="%d-%b-%Y %H:%M:%S",
#         tickangle=-90,
#         showgrid=True,
#         showline=True,
#         ticklabelmode="instant",
#         ticks="outside",        
#         showticklabels=True,      
#         tickfont=dict(size=10, color="black"),
#         linecolor="black",       
#     )
    
#     fig.update_layout(
#         title=f"Độ ẩm theo thời gian - {position}",
#         xaxis_title="Thời gian",
#         yaxis_title=f"Độ ẩm (%rH)",
#         yaxis=dict(
#             range=[0, y_max],
#             zeroline=True,
#             zerolinecolor='#666'
#         ),
#         plot_bgcolor="#FFFFFF",
#         paper_bgcolor="#FFFFFF",
#         font=dict(color="#003366"),
#         hovermode="x unified",
#         margin=dict(l=40, r=20, t=40, b=40),
#         showlegend=True,
#         legend=dict(
#             x=0.01,
#             y=0.99,
#             bgcolor='rgba(255, 255, 255, 0.8)',
#             bordercolor='#ccc',
#             borderwidth=1
#         )
#     )

#     return fig, f"💧 Biểu đồ HUMIDITY - {position}"


# # 4️⃣ Tải CSV
# @dash.callback(
#     Output("humidity-download-data", "data", allow_duplicate=True),
#     Input("humidity-download-btn", "n_clicks"),
#     State("humidity-data", "data"),
#     State("position-dropdown", "value"),
#     prevent_initial_call=True,
# )
# def download_humidity_data(n_clicks, data, position):
#     if not data:
#         return None
#     df = pd.DataFrame(data)
#     return dcc.send_data_frame(df.to_csv, f"Humidity_{position}.csv", index=False)

import dash
from dash import html, dcc, Input, Output, State, no_update, callback_context
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
from datetime import datetime, date, timedelta
import sys
from pathlib import Path

# --- Thêm đường dẫn Backend ---
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

# --- 1. IMPORT HÀM QUERY TỪ DATABASE ---
# (Không cần TEMPERATURE_UNIT_OPTIONS)
try:
    from backend.database.query import (
        get_humidity_data,  # <-- SỬA: Dùng hàm get_humidity_data
        get_equipment_info, 
        get_component_info,
        get_non_running_periods
    )
except ImportError:
    print("WARNING: Không thể import các hàm query. Sử dụng dữ liệu/hàm giả.")
    def get_humidity_data(eq_name, comp_name, start, end):
        return pd.DataFrame()
    def get_equipment_info(id):
        return {"name": "Demo Equipment"}
    def get_component_info(id):
        return {"name": "Demo Component"}
    def get_non_running_periods(eq_name, comp_name, start, end):
        return pd.DataFrame()

dash.register_page(__name__, path="/humidity") # <-- SỬA: Đổi path

# ======================================================
# 📋 LAYOUT CỦA TRANG
# ======================================================
layout = html.Div(
    [
        # Stores: Đổi tên các ID
        dcc.Store(id="humidity-full-data-store", storage_type="memory"),
        dcc.Store(id="humidity-filtered-data-store", storage_type="memory"),
        dcc.Store(id="humidity-legend-visibility", storage_type="memory", data={
            "HUMIDITY": True,
            "SMOOTH HUMIDITY": True,
            "NON RUNNING": True
            # (Xóa các ngưỡng Alarm, Warning...)
        }),

        # 1. CARD FILTER
        dbc.Card(
            dbc.CardBody(
                dbc.Row(
                    [
                        # --- CỘT 1: EQUIPMENT ---
                        # (Sửa width=6)
                        dbc.Col([
                            html.Label("EQUIPMENT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="global-equipment-dropdown",
                                placeholder="Select Equipment...",
                                className="shadow-sm"
                            )
                        ], width=6), # <-- SỬA: width=6
                        
                        # --- CỘT 2: COMPONENT ---
                        # (Sửa width=6)
                        dbc.Col([
                            html.Label("COMPONENT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="global-component-dropdown",
                                placeholder="Select Component...",
                                className="shadow-sm"
                            )
                        ], width=6), # <-- SỬA: width=6
                        
                        # --- CỘT 3: UNIT (ĐÃ XÓA) ---
                    ],
                    align="center", 
                    className="g-2"
                )
            ),
            className="card-shadow mb-3"
        ),

        # 2. Biểu đồ (Output)
        dbc.Card([
            dbc.CardHeader(
                dbc.Row(
                    [
                        # --- CỘT 1: PRESETS (Đổi ID) ---
                        dbc.Col(
                            dbc.DropdownMenu(
                                label="Presets",
                                children=[
                                    dbc.DropdownMenuItem("Today", id="humidity-preset-today"),
                                    dbc.DropdownMenuItem("Yesterday", id="humidity-preset-yesterday"),
                                    dbc.DropdownMenuItem("Week", id="humidity-preset-week"),
                                    dbc.DropdownMenuItem("Month", id="humidity-preset-month"),
                                    dbc.DropdownMenuItem("6 months", id="humidity-preset-6months"),
                                    dbc.DropdownMenuItem("Year", id="humidity-preset-year"),
                                ],
                                color="light", 
                                size="sm",
                                toggle_style={"borderRadius": "6px"}
                            ),
                            width="auto", 
                        ),

                        # --- CỘT 2: DATE PICKER (Đổi ID) ---
                        dbc.Col(
                            dbc.InputGroup(
                                [
                                    dbc.InputGroupText(html.I(className="fas fa-calendar-alt")),
                                    dcc.DatePickerRange(
                                        id="humidity-date-range", # <-- SỬA ID
                                        display_format="DD MMM, YYYY",
                                        start_date=None,
                                        end_date=None,
                                        with_portal=False,
                                        month_format="MMMM YYYY",
                                        show_outside_days=True,
                                        number_of_months_shown=2,
                                        className="form-control",
                                        style={"fontSize": "0.875rem"}
                                    ),
                                ],
                                size="sm"
                            ),
                            width="auto",
                        ),

                        # --- CỘT 3: TITLE (CENTER) (Đổi ID và children) ---
                        dbc.Col(
                            html.H4(
                                id="humidity-chart-title", # <-- SỬA ID
                                children=" HUMIDITY",    # <-- SỬA Title
                                style={
                                    "textAlign": "center",
                                    "fontWeight": "600",
                                    "color": "#003366",
                                    "margin": "0",
                                    "fontSize": "20px",
                                },
                            ),
                            width="auto",
                            style={"display": "flex", "alignItems": "center", "justifyContent": "center", "flex": "1"},
                        ),

                        # --- CỘT 4: DOWNLOAD BUTTON (Đổi ID) ---
                        dbc.Col([
                            dbc.Button(
                                [html.I(className="fas fa-download me-2"), "CSV"],
                                id="btn-download-humidity-csv", # <-- SỬA ID
                                color="primary",
                                className="fw-bold",
                            ),
                            dcc.Download(id="download-humidity-csv"), # <-- SỬA ID
                        ], width="auto"),
                    ],
                    align="center",
                    className="g-2"
                ),
                style={"backgroundColor": "#F8F9FA", "borderBottom": "2px solid #E0E0E0"}
            ),
            dbc.CardBody(
                [
                    dcc.Loading(
                        dcc.Graph(
                            id="humidity-chart-output", # <-- SỬA ID
                            style={"height": "60vh"},
                            config={"responsive": True, "displayModeBar": True}
                        )
                    ),
                    # (Xóa hàng "Irregular Time Series")
                ]
            )]
        )
    ],
    style={"padding": "20px"}
)

# ======================================================
# 🔄 CALLBACKS
# ======================================================

# Callback 1: Tải TOÀN BỘ dữ liệu khi Equipment/Component thay đổi
@dash.callback(
    Output("humidity-full-data-store", "data"), # <-- SỬA
    Input("global-equipment-dropdown", "value"),
    Input("global-component-dropdown", "value"),
    prevent_initial_call=True
)
def load_full_humidity_data_to_store(equipment_id, component_id): # <-- SỬA
    if not all([equipment_id, component_id]):
        return no_update

    try:
        eq_info = get_equipment_info(equipment_id)
        comp_info = get_component_info(component_id)
        
        if not eq_info or not comp_info:
            raise Exception("Không thể tìm thấy thông tin Eq/Comp từ ID")
             
        equipment_name = eq_info['name']
        component_name = comp_info['name']

        df = get_humidity_data(equipment_name, component_name, None, None) # <-- SỬA
        
        if df is None or df.empty:
            print(f"Không có dữ liệu Humidity cho {equipment_name} / {component_name}") # <-- SỬA
            return None
            
        print(f"✅ Đã tải {len(df)} dòng (Full) vào Store")
        return df.to_dict('records')

    except Exception as e:
        print(f"❌ Lỗi khi tải full data: {e}")
        return None


# Callback 2: Set ngày mặc định + Vẽ biểu đồ
@dash.callback(
    Output("humidity-date-range", "start_date"),     # <-- SỬA
    Output("humidity-date-range", "end_date"),       # <-- SỬA
    Output("humidity-chart-output", "figure"),       # <-- SỬA
    Output("humidity-filtered-data-store", "data"),  # <-- SỬA
    Output("humidity-chart-title", "children"),      # <-- SỬA
    [
        Input("humidity-full-data-store", "data"),    # <-- SỬA
        Input("humidity-date-range", "start_date"),   # <-- SỬA
        Input("humidity-date-range", "end_date"),     # <-- SỬA
        # Input("filter-unit", "value"), (ĐÃ XÓA)
        Input("global-equipment-dropdown", "value"),
        Input("global-component-dropdown", "value"),
        Input("humidity-preset-today", "n_clicks"),     # <-- SỬA
        Input("humidity-preset-yesterday", "n_clicks"), # <-- SỬA
        Input("humidity-preset-week", "n_clicks"),      # <-- SỬA
        Input("humidity-preset-month", "n_clicks"),     # <-- SỬA
        Input("humidity-preset-6months", "n_clicks"),   # <-- SỬA
        Input("humidity-preset-year", "n_clicks"),      # <-- SỬA
        # Input("toggle-time-series", "value"), (ĐÃ XÓA)
        Input("humidity-legend-visibility", "data"),  # <-- SỬA
    
    ],
    prevent_initial_call=True
)

def filter_and_draw_humidity_graph(
    trigger_data_store, 
    trigger_start_date, 
    trigger_end_date, 
    equipment_id,
    component_id,
    n_today, n_yesterday, n_week, n_month, n_sixmonths, n_year,
    legend_visibility
):
    try:
        if not trigger_data_store:
            return no_update, no_update, go.Figure(), None, " HUMIDITY"

        df_full = pd.DataFrame(trigger_data_store)
        if df_full.empty:
            fig_empty = go.Figure().update_layout(
                title="No Data Loaded",
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF"
            )
            return no_update, no_update, fig_empty, None, " HUMIDITY"

        df_full['timestamp'] = pd.to_datetime(df_full['timestamp'])
        
        # Set date range
        ctx = callback_context
        triggered_id = ctx.triggered[0]["prop_id"].split(".")[0] if ctx.triggered else None
        now = date.today()
        
        if triggered_id == "humidity-full-data-store":
            start_date = df_full['timestamp'].min().date()
            end_date = df_full['timestamp'].max().date()
        elif triggered_id == "humidity-preset-today":
            start_date = end_date = now
        elif triggered_id == "humidity-preset-yesterday":
            start_date = end_date = (now - timedelta(days=1))
        elif triggered_id == "humidity-preset-week":
            start_date = (now - timedelta(days=7))
            end_date = now
        elif triggered_id == "humidity-preset-month":
            start_date = (now - timedelta(days=30))
            end_date = now
        elif triggered_id == "humidity-preset-6months":
            start_date = (now - timedelta(days=180))
            end_date = now
        elif triggered_id == "humidity-preset-year":
            start_date = (now - timedelta(days=365))
            end_date = now
        else:
            start_date = trigger_start_date
            end_date = trigger_end_date
        
        if start_date is None:
            start_date = df_full['timestamp'].min().date()
        if end_date is None:
            end_date = df_full['timestamp'].max().date()

        # Filter data
        filter_start_dt = pd.to_datetime(start_date)
        filter_end_dt = (pd.to_datetime(end_date) + pd.Timedelta(days=1))

        df_filtered = df_full[
            (df_full['timestamp'] >= filter_start_dt) &
            (df_full['timestamp'] < filter_end_dt)
        ].copy()

        humidity_col = "Humidity"
        
        if humidity_col not in df_filtered.columns:
            fig_err = go.Figure().update_layout(
                title=f"Error: Column '{humidity_col}' not found",
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF"
            )
            return no_update, no_update, fig_err, None, " HUMIDITY"

        # Create figure
        fig = go.Figure()
        
        # Add non-running periods
        non_running_df = pd.DataFrame()
        try:
            eq_info = get_equipment_info(equipment_id) if equipment_id else None
            comp_info = get_component_info(component_id) if component_id else None
            
            if eq_info and comp_info:
                non_running_df = get_non_running_periods(
                    eq_info['name'], 
                    comp_info['name'],
                    filter_start_dt, 
                    filter_end_dt
                )
                
                if not non_running_df.empty and legend_visibility.get("NON RUNNING", True):
                    non_running_df['start_time'] = pd.to_datetime(non_running_df['start_time'])
                    non_running_df['end_time'] = pd.to_datetime(non_running_df['end_time'])
                    
                    for idx, row in non_running_df.iterrows():
                        fig.add_vrect(
                            x0=row['start_time'],
                            x1=row['end_time'],
                            fillcolor="#BDBDBD",
                            opacity=0.3,
                            line_width=0,
                            layer="below"
                        )
                    
                    min_humidity = df_filtered[humidity_col].min() if not df_filtered.empty else 0
                    max_humidity = df_filtered[humidity_col].max() if not df_filtered.empty else 100
                    
                    dummy_x = [non_running_df.iloc[0]['start_time'], non_running_df.iloc[0]['end_time']]
                    dummy_y = [min_humidity, max_humidity]
                    
                    fig.add_trace(go.Scatter(
                        x=dummy_x,
                        y=dummy_y,
                        mode="lines",
                        name="NON RUNNING",
                        line=dict(color="#BDBDBD", width=3, dash="dot"),
                        marker=dict(color="#BDBDBD", size=0),
                        visible=legend_visibility.get("NON RUNNING", True),
                        showlegend=True,
                        hoverinfo="skip"
                    ))
        except Exception as e:
            pass
        
        # Add Humidity trace
        fig.add_trace(go.Scatter(
            x=df_filtered["timestamp"],
            y=df_filtered[humidity_col],
            mode="markers",
            name="HUMIDITY",
            marker=dict(color="#3498DB", size=6),
            visible=legend_visibility.get("HUMIDITY", True),
            hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                          '<b>Humidity:</b> %{y:.2f}%<extra></extra>'
        ))
        
        # Add Smooth Humidity trace
        if len(df_filtered) > 1:
            span = max(3, len(df_filtered) // 100)
            df_filtered['smooth_humidity'] = df_filtered[humidity_col].ewm(span=span, adjust=False).mean()
            fig.add_trace(go.Scatter(
                x=df_filtered["timestamp"],
                y=df_filtered['smooth_humidity'],
                mode="lines",
                name="SMOOTH HUMIDITY",
                line=dict(color="#F39C12", width=2.5),
                visible=legend_visibility.get("SMOOTH HUMIDITY", True),
                hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                              '<b>Smooth:</b> %{y:.2f}%<extra></extra>'
            ))

        # Update axes and layout
        max_y = df_filtered[humidity_col].max() if not df_filtered.empty else 100
        min_y = 0
        buffer = (max_y - min_y) * 0.1

        fig.update_yaxes(
            range=[min_y - buffer, max_y + buffer],
            tickformat=".0f",
            gridcolor="#E0E0E0",
        )

        fig.update_xaxes(
            tickformat="%d-%b-%Y %H:%M:%S",
            showgrid=True,
            showline=True,
            tickangle=-90,
            tickfont=dict(size=13, color="black"),
            linecolor="black",
            nticks=25,
        )

        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="Humidity (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(color="#003366"),
            hovermode="x unified",
            margin=dict(l=40, r=20, t=120, b=60),
            legend=dict(
                x=0, 
                y=1.15, 
                bgcolor="rgba(255, 255, 255, 0.95)",
                bordercolor="#E0E0E0",
                borderwidth=1,
                orientation="h"
            ),
            clickmode='event+select'
        )
        
        return start_date, end_date, fig, df_filtered.to_dict('records'), " HUMIDITY"

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return no_update, no_update, go.Figure(), None, " HUMIDITY"
# Callback 3: Cập nhật legend visibility khi click vào legend
@dash.callback(
    Output("humidity-legend-visibility", "data"),    # <-- SỬA
    Input("humidity-chart-output", "clickData"),     # <-- SỬA
    State("humidity-chart-output", "figure"),        # <-- SỬA
    State("humidity-legend-visibility", "data"),     # <-- SỬA
    prevent_initial_call=True
)
def toggle_humidity_legend_visibility(click_data, figure, current_visibility): # <-- SỬA
    if click_data is None or figure is None:
        return current_visibility
    
    try:
        curve_number = click_data.get("points", [{}])[0].get("curveNumber")
        if curve_number is None:
            return current_visibility
        
        traces = figure.get("data", [])
        if curve_number >= len(traces):
            return current_visibility
        
        trace_name = traces[curve_number].get("name")
        
        if trace_name and trace_name in current_visibility:
            current_visibility[trace_name] = not current_visibility[trace_name]
    
    except Exception as e:
        print(f"Lỗi khi xử lý click legend: {e}")
    
    return current_visibility


# Callback 4: Download CSV
@dash.callback(
    Output("download-humidity-csv", "data"),         # <-- SỬA
    Input("btn-download-humidity-csv", "n_clicks"),  # <-- SỬA
    State("humidity-filtered-data-store", "data"),   # <-- SỬA
    prevent_initial_call=True,
)
def download_humidity_csv(n_clicks, filtered_data): # <-- SỬA
    if filtered_data is None:
        return no_update
    df = pd.DataFrame(filtered_data)
    return dcc.send_data_frame(df.to_csv, "humidity_data_filtered.csv", index=False) # <-- SỬA

