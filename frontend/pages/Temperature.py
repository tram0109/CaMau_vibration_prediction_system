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

# --- 1. IMPORT CÁC TÙY CHỌN TỪ VIB_INTERFACE ---
try:
    from components.vib_interface2 import TEMPERATURE_UNIT_OPTIONS
except ImportError:
    print("WARNING: Không thể import TEMPERATURE_UNIT_OPTIONS. Dùng giá trị fallback.")
    TEMPERATURE_UNIT_OPTIONS = [
        {'label': 'Celsius', 'value': 'Celsius'},
        {'label': 'Fahrenheit', 'value': 'Fahrenheit'}
    ]

# --- 2. IMPORT HÀM QUERY TỪ DATABASE ---
try:
    from backend.database.query import (
        get_temperature_data, 
        get_equipment_info, 
        get_component_info,
        get_non_running_periods
    )
except ImportError:
    print("WARNING: Không thể import các hàm query. Sử dụng dữ liệu/hàm giả.")
    def get_temperature_data(eq_name, comp_name, start, end):
        return pd.DataFrame()
    def get_equipment_info(id):
        return {"name": "Demo Equipment"}
    def get_component_info(id):
        return {"name": "Demo Component"}
    def get_non_running_periods(eq_name, comp_name, start, end):
        return pd.DataFrame()

dash.register_page(__name__, path="/temperature")

# ======================================================
# 📋 LAYOUT CỦA TRANG
# ======================================================
layout = html.Div(
    [
        # Stores: Một store cho TẤT CẢ data (để lọc)
        dcc.Store(id="temperature-full-data-store", storage_type="memory"),
        dcc.Store(id="temperature-filtered-data-store", storage_type="memory"),
        dcc.Store(id="temperature-legend-visibility", storage_type="memory", data={
            "TEMPERATURE": True,
            "SMOOTH TEMPERATURE": True,
            "Email Alarm": True,
            "Warning": True,
            "Edge Threshold": True,
            "NON RUNNING": True
        }),

        # 1. CARD FILTER
        dbc.Card(
            dbc.CardBody(
                dbc.Row(
                    [
                        # --- CỘT 1: EQUIPMENT ---
                        dbc.Col([
                            html.Label("EQUIPMENT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="global-equipment-dropdown",
                                placeholder="Select Equipment...",
                                className="shadow-sm"
                            )
                        ], width=4),
                        
                        # --- CỘT 2: COMPONENT ---
                        dbc.Col([
                            html.Label("COMPONENT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="global-component-dropdown",
                                placeholder="Select Component...",
                                className="shadow-sm"
                            )
                        ], width=4),
                        
                        # --- CỘT 3: UNIT ---
                        dbc.Col([
                            html.Label("UNIT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="filter-unit",
                                options=TEMPERATURE_UNIT_OPTIONS,
                                value=TEMPERATURE_UNIT_OPTIONS[0]['value'],
                                clearable=False,
                                className="shadow-sm"
                            )
                        ], width=4),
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
                        # --- CỘT 1: PRESETS ---
                        dbc.Col(
                            dbc.DropdownMenu(
                                label="Presets",
                                children=[
                                    dbc.DropdownMenuItem("Today", id="temp-preset-today"),
                                    dbc.DropdownMenuItem("Yesterday", id="temp-preset-yesterday"),
                                    dbc.DropdownMenuItem("Week", id="temp-preset-week"),
                                    dbc.DropdownMenuItem("Month", id="temp-preset-month"),
                                    dbc.DropdownMenuItem("6 months", id="temp-preset-6months"),
                                    dbc.DropdownMenuItem("Year", id="temp-preset-year"),
                                ],
                                color="light", 
                                size="sm",
                                toggle_style={"borderRadius": "6px"}
                            ),
                            width="auto", 
                        ),

                        # --- CỘT 2: DATE PICKER ---
                        dbc.Col(
                            dbc.InputGroup(
                                [
                                    dbc.InputGroupText(html.I(className="fas fa-calendar-alt")),
                                    dcc.DatePickerRange(
                                        id="temperature-date-range",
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

                        # --- CỘT 3: TITLE (CENTER) ---
                        dbc.Col(
                            html.H4(
                                id="temperature-chart-title",
                                children=" TEMPERATURE",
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

                        # --- CỘT 4: DOWNLOAD BUTTON ---
                        dbc.Col([
                            dbc.Button(
                                [html.I(className="fas fa-download me-2"), "CSV"],
                                id="btn-download-temperature-csv",
                                color="primary",
                                className="fw-bold",
                            ),
                            dcc.Download(id="download-temperature-csv"),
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
                            id="temperature-chart-output", 
                            style={"height": "60vh"},
                            config={"responsive": True, "displayModeBar": True}
                        )
                    ),
                    dbc.Row([
                        dbc.Col([], width=True),  # Spacer
                        dbc.Col([
                            html.Div([
                                html.Label(
                                    "Irregular Time Series",
                                    style={"marginRight": "10px", "marginBottom": "0", "fontWeight": "500"}
                                ),
                                dbc.Checklist(
                                    id="toggle-time-series",
                                    options=[{"label": "", "value": 1}],
                                    value=[],
                                    switch=True,
                                    className="ms-2"
                                )
                            ], style={"display": "flex", "alignItems": "center", "justifyContent": "center"})
                        ], width="auto"),
                        dbc.Col([], width=True),  # Spacer
                    ], justify="center", align="center", className="mt-3")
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
    Output("temperature-full-data-store", "data"),
    Input("global-equipment-dropdown", "value"),
    Input("global-component-dropdown", "value"),
    prevent_initial_call=True
)
def load_full_data_to_store(equipment_id, component_id):
    if not all([equipment_id, component_id]):
        return no_update

    try:
        eq_info = get_equipment_info(equipment_id)
        comp_info = get_component_info(component_id)
        
        if not eq_info or not comp_info:
            raise Exception("Không thể tìm thấy thông tin Eq/Comp từ ID")
             
        equipment_name = eq_info['name']
        component_name = comp_info['name']

        df = get_temperature_data(equipment_name, component_name, None, None)
        
        if df is None or df.empty:
            print(f"Không có dữ liệu Temperature cho {equipment_name} / {component_name}")
            return None
            
        print(f"✅ Đã tải {len(df)} dòng (Full) vào Store")
        return df.to_dict('records')

    except Exception as e:
        print(f"❌ Lỗi khi tải full data: {e}")
        return None


# Callback 2: Set ngày mặc định + Vẽ biểu đồ
@dash.callback(
    Output("temperature-date-range", "start_date"),
    Output("temperature-date-range", "end_date"),
    Output("temperature-chart-output", "figure"),
    Output("temperature-filtered-data-store", "data"),
    Output("temperature-chart-title", "children"),
    [
        Input("temperature-full-data-store", "data"),
        Input("temperature-date-range", "start_date"),
        Input("temperature-date-range", "end_date"),
        Input("filter-unit", "value"),
        Input("global-equipment-dropdown", "value"), 
        Input("global-component-dropdown", "value"),
        Input("temp-preset-today", "n_clicks"),
        Input("temp-preset-yesterday", "n_clicks"),
        Input("temp-preset-week", "n_clicks"),
        Input("temp-preset-month", "n_clicks"),
        Input("temp-preset-6months", "n_clicks"),
        Input("temp-preset-year", "n_clicks"),
        Input("toggle-time-series", "value"),
        Input("temperature-legend-visibility", "data"),
      
    ],
    prevent_initial_call=True
)
def filter_and_draw_graph(
    trigger_data_store, 
    trigger_start_date, 
    trigger_end_date, 
    trigger_unit,
    equipment_id,
    component_id,
    n_today, n_yesterday, n_week, n_month, n_sixmonths, n_year,
    toggle_series_value,
    legend_visibility,

):
    ctx = callback_context
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0] if ctx.triggered else None
    
    # Xử lý presets
    now = date.today()
    if triggered_id == "temp-preset-today":
        start_date = end_date = now
    elif triggered_id == "temp-preset-yesterday":
        start_date = end_date = (now - timedelta(days=1))
    elif triggered_id == "temp-preset-week":
        start_date = (now - timedelta(days=7))
        end_date = now
    elif triggered_id == "temp-preset-month":
        start_date = (now - timedelta(days=30))
        end_date = now
    elif triggered_id == "temp-preset-6months":
        start_date = (now - timedelta(days=180))
        end_date = now
    elif triggered_id == "temp-preset-year":
        start_date = (now - timedelta(days=365))
        end_date = now
    else:
        start_date = trigger_start_date
        end_date = trigger_end_date
    
    if not trigger_data_store:
        return no_update, no_update, go.Figure(), None, " TEMPERATURE"

    df_full = pd.DataFrame(trigger_data_store)
    if df_full.empty:
        fig_empty = go.Figure().update_layout(
            title="No Data Loaded",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF"
        )
        return no_update, no_update, fig_empty, None, " TEMPERATURE"

    df_full['timestamp'] = pd.to_datetime(df_full['timestamp'])

    # Khi data mới được tải, set default date range
    if triggered_id == "temperature-full-data-store":
        start_date = df_full['timestamp'].min().date()
        end_date = df_full['timestamp'].max().date()
    else:
        start_date = start_date if start_date else df_full['timestamp'].min().date()
        end_date = end_date if end_date else df_full['timestamp'].max().date()

    # Lọc dữ liệu theo ngày
    df_filtered = df_full[
        (df_full['timestamp'].dt.date >= pd.to_datetime(start_date).date()) &
        (df_full['timestamp'].dt.date <= pd.to_datetime(end_date).date())
    ].copy()

    # Xử lý Unit
    temp_col = "Temperature"
    y_axis_title = "Temperature (°C)"
    
    if temp_col not in df_filtered.columns:
        fig_err = go.Figure().update_layout(
            title=f"Lỗi: Không tìm thấy cột '{temp_col}'",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF"
        )
        return no_update, no_update, fig_err, None, "🌡️ TEMPERATURE"

    if trigger_unit == "Fahrenheit":
        df_filtered['Temperature_F'] = df_filtered[temp_col] * 9/5 + 32
        temp_col = "Temperature_F"
        y_axis_title = "Temperature (°F)"

    # Vẽ biểu đồ
    fig = go.Figure()
    
    # Lấy dữ liệu non-running
    try:
        eq_info = get_equipment_info(equipment_id) if 'equipment_id' in locals() else None
        comp_info = get_component_info(component_id) if 'component_id' in locals() else None
        
        if eq_info and comp_info:
            non_running_df = get_non_running_periods(
                eq_info['name'], 
                comp_info['name'],
                pd.to_datetime(start_date),
                pd.to_datetime(end_date) + pd.Timedelta(days=1)
            )
            
            # Vẽ các vùng non-running
            if not non_running_df.empty:
                for idx, row in non_running_df.iterrows():
                    fig.add_vrect(
                        x0=row['start_time'],
                        x1=row['end_time'],
                        fillcolor="#D3D3D3",
                        opacity=0.3,
                        layer="below",
                        line_width=0,
                        annotation_text="NON RUNNING",
                        annotation_position="top left",
                        annotation_font_size=10,
                        annotation_font_color="#808080"
                    )
    except Exception as e:
        print(f"⚠️ Lỗi khi vẽ non-running: {e}")
    
    # Trace 1: Temperature chính
    fig.add_trace(go.Scatter(
        x=df_filtered["timestamp"],
        y=df_filtered[temp_col],
        mode="markers",
        name="TEMPERATURE",
        marker=dict(color="#1ABC9C", size=6),
        visible=legend_visibility.get("TEMPERATURE", True),
        hovertemplate='<b>Times:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                      '<b>Temperature:</b> %{y:.2f}<extra></extra>'
    ))
    
    # Trace 2: Email Alarm (63°C) - Vẽ như Scatter line để có thể click
    email_alarm_y = 63 if trigger_unit == "Celsius" else 63 * 9/5 + 32
    fig.add_trace(go.Scatter(
        x=df_filtered["timestamp"],
        y=[email_alarm_y] * len(df_filtered),
        mode="lines",
        name="Email Alarm",
        line=dict(color="#E74C3C", width=2, dash="dash"),
        visible=legend_visibility.get("Email Alarm", True),
        hovertemplate='<b>Email Alarm:</b> ' + f'{email_alarm_y:.2f}' + '<extra></extra>',
        showlegend=True
    ))
    
    # Trace 3: Warning (53°C) - Vẽ như Scatter line để có thể click
    warning_y = 53 if trigger_unit == "Celsius" else 53 * 9/5 + 32
    fig.add_trace(go.Scatter(
        x=df_filtered["timestamp"],
        y=[warning_y] * len(df_filtered),
        mode="lines",
        name="Warning",
        line=dict(color="#F39C12", width=2, dash="dash"),
        visible=legend_visibility.get("Warning", True),
        hovertemplate='<b>Warning:</b> ' + f'{warning_y:.2f}' + '<extra></extra>',
        showlegend=True
    ))
    
    # Trace 4: Edge Threshold (85°C) - Vẽ như Scatter line để có thể click
    edge_y = 85 if trigger_unit == "Celsius" else 85 * 9/5 + 32
    fig.add_trace(go.Scatter(
        x=df_filtered["timestamp"],
        y=[edge_y] * len(df_filtered),
        mode="lines",
        name="Edge Threshold",
        line=dict(color="#95A5A6", width=2, dash="dash"),
        visible=legend_visibility.get("Edge Threshold", True),
        hovertemplate='<b>Edge Threshold:</b> ' + f'{edge_y:.2f}' + '<extra></extra>',
        showlegend=True
    ))
    
    # Trace 5: Smooth Temperature (Trend line) - Exponential Moving Average
    if len(df_filtered) > 1:
        span = max(3, len(df_filtered) // 100)  # Giảm span để có dao động nhiều hơn
        df_filtered['smooth_temp'] = df_filtered[temp_col].ewm(span=span, adjust=False).mean()
        fig.add_trace(go.Scatter(
            x=df_filtered["timestamp"],
            y=df_filtered['smooth_temp'],
            mode="lines",
            name="SMOOTH TEMPERATURE",
            line=dict(color="#F39C12", width=2.5),
            visible=legend_visibility.get("SMOOTH TEMPERATURE", True),
            hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                          '<b>Smooth:</b> %{y:.2f}<extra></extra>'
        ))

    max_y = df_filtered[temp_col].max() if not df_filtered.empty else 100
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
        xaxis_title="Times",
        yaxis_title=y_axis_title,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#003366"),
        hovermode="x unified",
        margin=dict(l=40, r=20, t=60, b=60),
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
    
    return start_date, end_date, fig, df_filtered.to_dict('records'), f" TEMPERATURE"


# Callback 3: Cập nhật legend visibility khi click vào legend
@dash.callback(
    Output("temperature-legend-visibility", "data"),
    Input("temperature-chart-output", "clickData"),
    State("temperature-chart-output", "figure"),
    State("temperature-legend-visibility", "data"),
    prevent_initial_call=True
)
def toggle_legend_visibility(click_data, figure, current_visibility):
    if click_data is None or figure is None:
        return current_visibility
    
    try:
        # Lấy legend name từ click data
        curve_number = click_data.get("points", [{}])[0].get("curveNumber")
        if curve_number is None:
            return current_visibility
        
        # Lấy danh sách các trace từ figure
        traces = figure.get("data", [])
        if curve_number >= len(traces):
            return current_visibility
        
        # Lấy name của trace
        trace_name = traces[curve_number].get("name")
        
        if trace_name and trace_name in current_visibility:
            current_visibility[trace_name] = not current_visibility[trace_name]
    
    except Exception as e:
        print(f"Lỗi khi xử lý click legend: {e}")
    
    return current_visibility


# Callback 4: Download CSV
@dash.callback(
    Output("download-temperature-csv", "data"),
    Input("btn-download-temperature-csv", "n_clicks"),
    State("temperature-filtered-data-store", "data"),
    prevent_initial_call=True,
)
def download_csv(n_clicks, filtered_data):
    if filtered_data is None:
        return no_update
    df = pd.DataFrame(filtered_data)
    return dcc.send_data_frame(df.to_csv, "temperature_data_filtered.csv", index=False)


