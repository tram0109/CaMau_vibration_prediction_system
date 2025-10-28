# frontend/pages/health_summary.py
# Trang Health Summary với giao diện phù hợp các page hiện tại
# Bao gồm sidebar, header nhất quán, tabs, timeline, table history

import dash
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pandas as pd

dash.register_page(__name__, path="/health-summary")

# ======================== HELPER FUNCTIONS ========================
def create_timeline_chart():
    """Tạo biểu đồ timeline với notifications"""
    start_date = datetime(2025, 4, 18)
    dates = [start_date + timedelta(days=i) for i in range(183)]
    
    fig = go.Figure()
    
    # Main timeline bar
    fig.add_trace(go.Scatter(
        x=dates,
        y=[1] * len(dates),
        mode='lines',
        line=dict(color='#28a745', width=10),
        name='Health Status',
        hovertemplate='%{x|%d %b %Y}<extra></extra>'
    ))
    
    # Add notification markers
    notification_dates = [
        datetime(2025, 8, 15),
        datetime(2025, 9, 20),
        datetime(2025, 10, 5)
    ]
    
    for date in notification_dates:
        fig.add_trace(go.Scatter(
            x=[date],
            y=[1],
            mode='markers',
            marker=dict(
                size=12,
                color='white',
                line=dict(color='#666', width=2),
                symbol='circle'
            ),
            hovertemplate=f'Notification<br>%{{x|%d %b %Y}}<extra></extra>',
            showlegend=False
        ))
    
    fig.update_layout(
        xaxis=dict(
            title="",
            showgrid=True,
            gridcolor='#e0e0e0',
            tickformat='%b %d',
            tickangle=-45
        ),
        yaxis=dict(
            title="",
            showticklabels=False,
            range=[0.5, 1.5],
            showgrid=False
        ),
        plot_bgcolor='#f9f9f9',
        height=250,
        margin=dict(l=50, r=20, t=10, b=80),
        hovermode='x unified',
        paper_bgcolor='white'
    )
    
    return fig

def create_history_table(data_type="equipment"):
    """Tạo bảng history data"""
    history_data = [
        {
            "Recommendation": "Subtle deviations emerging; monitor closely.",
            "Fault Mode": "None",
            "RUL": "80%",
            "Health Status": "Trending",
            "UF": "0.96",
            "MTTA": "21",
            "Date": "2025-10-17 07:21:13"
        },
        {
            "Recommendation": "Subtle deviations emerging; monitor closely.",
            "Fault Mode": "None",
            "RUL": "78%",
            "Health Status": "Trending",
            "UF": "0.96",
            "MTTA": "21",
            "Date": "2025-10-16 10:43:53"
        },
        {
            "Recommendation": "Normal operation; no action required.",
            "Fault Mode": "None",
            "RUL": "78%",
            "Health Status": "Acceptable",
            "UF": "0.96",
            "MTTA": "21",
            "Date": "2025-10-15 07:13:45"
        },
        {
            "Recommendation": "Normal operation; no action required.",
            "Fault Mode": "None",
            "RUL": "80%",
            "Health Status": "Acceptable",
            "UF": "0.96",
            "MTTA": "21",
            "Date": "2025-10-14 07:09:31"
        },
        {
            "Recommendation": "Normal operation; no action required.",
            "Fault Mode": "None",
            "RUL": "79%",
            "Health Status": "Acceptable",
            "UF": "0.96",
            "MTTA": "21",
            "Date": "2025-10-13 07:06:13"
        }
    ]
    
    df = pd.DataFrame(history_data)
    return dbc.Table.from_dataframe(
        df, 
        bordered=False, 
        hover=True, 
        responsive=True, 
        className="mb-0 striped table-small",
        striped=True
    )

# ======================== TAB CONTENT (Giữ nguyên logic, nhưng wrap trong cards nhất quán) ========================
equipment_content = html.Div([
    # Selection Row (Plant/Equipment) - Tích hợp vào dropdown chính
    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("Select Plant", className="fw-bold mb-1", style={"fontSize": "13px", "color": "#495057"}),
                    dcc.Dropdown(
                        id="equipment-plant-dropdown",
                        options=[{"label": "PVGas Vietnam", "value": "pvgas"}],
                        value="pvgas",
                        clearable=False,
                        className="dropdown-small"
                    )
                ], width=4),

                dbc.Col([
                    html.Label("Select Equipment", className="fw-bold mb-1", style={"fontSize": "13px", "color": "#495057"}),
                    dcc.Dropdown(
                        id="component-dropdown-equip",
                        options=[{"label": "Blower H-1781", "value": "h1781"}],
                        value="h1781",
                        clearable=False,
                        className="dropdown-small"
                    )
                ], width=4),
                
            ], className="g-2")
        ], className="p-3")
    ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

    # Equipment Health Status
    dbc.Card([
        dbc.CardHeader(
            html.H5("Equipment Health Status", className="header-title"),
            className="header-dark"
        ),
        dbc.CardBody([
            dbc.Row([
                # Left: Health Metrics
                dbc.Col([
                    html.H6("Fault Mode :", className="mb-3 fw-bold"),
                    
                    create_history_table("equipment")
                ], width=8),
                
                # Right: Equipment Image
                dbc.Col([
                    html.Img(
                        src="../assets/blower_image.jpg",
                        className="equip-image",
                        alt="Equipment Image",
                        style={"width": "100%", "height": "auto", "borderRadius": "8px"}
                    )
                ], width=4)
            ], className="g-3")
        ], className="p-3")
    ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

    # Equipment Timeline
    dbc.Card([
        dbc.CardHeader([
            dbc.Row([
                dbc.Col(html.H5("Equipment Timeline", className="header-title"), width="auto"),
                dbc.Col([
                    dbc.InputGroup([
                        dbc.InputGroupText(html.I(className="fas fa-calendar", style={"color": "#5b8ab8"})),
                        dbc.Input(
                            type="text",
                            value="18 Apr, 2025 - 17 Oct, 2025",
                            readonly=True,
                            id="equipment-date-range",
                            className="dropdown-small"
                        )
                    ], size="sm"),
                    dcc.Dropdown(
                        id="equipment-timeline-interval",
                        options=[
                            {"label": "Daily", "value": "daily"},
                            {"label": "Weekly", "value": "weekly"},
                            {"label": "Monthly", "value": "monthly"}
                        ],
                        value="weekly",
                        clearable=False,
                        className="dropdown-small m-1"
                    )
                ], width="auto", className="ms-auto")
            ], align="center", className="g-2")
        ], className="header-dark"),
        dbc.CardBody([
            html.Div([
                html.Div(className="legend-flex", children=[
                    html.Span([html.I(className="fas fa-exclamation-triangle me-2", style={"color": "#dc3545"}), "Late-Stage Fault"]),
                    html.Span([html.I(className="fas fa-edit me-2", style={"color": "#fd7e14"}), "Early-Stage Fault"]),
                    html.Span([html.I(className="fas fa-circle me-2", style={"color": "#ffc107"}), "Anomaly Detected"]),
                    html.Span([html.I(className="fas fa-flag me-2", style={"color": "#6c757d"}), "Caution"]),
                ], style={"marginBottom": "10px"}),
                html.Div(className="legend-colors", children=[
                    html.Span("● Acceptable", style={"color": "#28a745", "marginRight": "15px"}),
                    html.Span("● Trending", style={"color": "#ffc107", "marginRight": "15px"}),
                    html.Span("● Unsatisfactory", style={"color": "#fd7e14", "marginRight": "15px"}),
                    html.Span("● Unacceptable", style={"color": "#dc3545"}),
                ], style={"marginBottom": "15px"}),
            ], className="text-center"),
            dcc.Graph(
                id="equipment-timeline-chart",
                figure=create_timeline_chart(),
                config={"displayModeBar": False},
                style={"height": "250px"}
            )
        ], className="p-3")
    ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

    # Equipment History
    dbc.Card([
        dbc.CardHeader([
            dbc.Row([
                dbc.Col(html.H5("Equipment History", className="header-title"), width="auto"),
                dbc.Col([
                    dbc.InputGroup([
                        dbc.InputGroupText(html.I(className="fas fa-calendar", style={"color": "#5b8ab8"})),
                        dbc.Input(
                            type="text",
                            value="10 Oct, 2025 - 17 Oct, 2025",
                            readonly=True,
                            id="equipment-history-date-range",
                            className="dropdown-small"
                        )
                    ], size="sm")
                ], width="auto", className="ms-auto")
            ], align="center", className="g-2")
        ], className="header-dark"),
        dbc.CardBody([
            html.Div([
                create_history_table("equipment")
            ], className="overflow-auto", style={"maxHeight": "300px"})
        ], className="p-3")
    ], className="card-shadow", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"})
])

component_content = html.Div([
    # Selection Row (Plant/Equipment/Component)
    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("Select Plant", className="fw-bold mb-1", style={"fontSize": "13px", "color": "#495057"}),
                    dcc.Dropdown(
                        id="component-plant-dropdown",
                        options=[{"label": "PVGas Vietnam", "value": "pvgas"}],
                        value="pvgas",
                        clearable=False,
                        className="dropdown-small"
                    )
                ], width=4),
                
                dbc.Col([
                    html.Label("Select Equipment", className="fw-bold mb-1", style={"fontSize": "13px", "color": "#495057"}),
                    dcc.Dropdown(
                        id="component-dropdown-equip",
                        options=[{"label": "Blower H-1781", "value": "h1781"}],
                        value="h1781",
                        clearable=False,
                        className="dropdown-small"
                    )
                ], width=4),
                
                dbc.Col([
                    html.Label("Select Component", className="fw-bold mb-1", style={"fontSize": "13px", "color": "#495057"}),
                    dcc.Dropdown(
                        id="component-dropdown-comp",
                        options=[{"label": "Motor DE", "value": "motor_de"}],
                        value="motor_de",
                        clearable=False,
                        className="dropdown-small"
                    )
                ], width=4),
            ], className="g-2")
        ], className="p-3")
    ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

    # Component Health Status
    dbc.Card([
        dbc.CardHeader(
            html.H5("Component Health Status", className="header-title"),
            className="header-dark"
        ),
        dbc.CardBody([
            dbc.Row([
                # Left: Health Metrics
                dbc.Col([
                    html.H6("Fault Mode :", className="mb-3 fw-bold"),
                    
                    create_history_table("component")
                ], width=8),
                
                # Right: Equipment Image
                dbc.Col([
                    html.Img(
                        src="../assets/blower_image.jpg",
                        className="equip-image",
                        alt="Equipment Image",
                        style={"width": "100%", "height": "auto", "borderRadius": "8px"}
                    )
                ], width=4)
            ], className="g-3")
        ], className="p-3")
    ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

    # Component Timeline
    dbc.Card([
        dbc.CardHeader([
            dbc.Row([
                dbc.Col(html.H5("Component Timeline", className="header-title"), width="auto"),
                dbc.Col([
                    dbc.Row([
                        dbc.Col([
                            dbc.InputGroup([
                                dbc.InputGroupText(html.I(className="fas fa-calendar", style={"color": "#5b8ab8"})),
                                dbc.Input(
                                    type="text",
                                    value="17 Apr, 2025 - 16 Oct, 2025",
                                    readonly=True,
                                    id="component-date-range",
                                    className="dropdown-small"
                                )
                            ], size="sm"),
                        ], width=8),
                        dbc.Col([
                            dcc.Dropdown(
                                id="component-timeline-interval",
                                options=[
                                    {"label": "Daily", "value": "daily"},
                                    {"label": "Weekly", "value": "weekly"},
                                    {"label": "Monthly", "value": "monthly"}
                                ],
                                value="weekly",
                                clearable=False,
                                className="dropdown-small"
                            ),
                        ], width=4)
                    ], className="g-2")
                ], width="auto", className="ms-auto")
            ], align="center", className="g-2")
        ], className="header-dark"),
        dbc.CardBody([
            html.Div([
                html.Div(className="legend-flex", children=[
                    html.Span([html.I(className="fas fa-exclamation-triangle me-2", style={"color": "#dc3545"}), "Late-Stage Fault"]),
                    html.Span([html.I(className="fas fa-edit me-2", style={"color": "#fd7e14"}), "Early-Stage Fault"]),
                    html.Span([html.I(className="fas fa-circle me-2", style={"color": "#ffc107"}), "Anomaly Detected"]),
                    html.Span([html.I(className="fas fa-flag me-2", style={"color": "#6c757d"}), "Caution"]),
                ], style={"marginBottom": "10px"}),
                html.Div(className="legend-colors", children=[
                    html.Span("● Acceptable", style={"color": "#28a745", "marginRight": "15px"}),
                    html.Span("● Trending", style={"color": "#ffc107", "marginRight": "15px"}),
                    html.Span("● Unsatisfactory", style={"color": "#fd7e14", "marginRight": "15px"}),
                    html.Span("● Unacceptable", style={"color": "#dc3545"}),
                ], style={"marginBottom": "15px"}),
            ], className="text-center"),
            dcc.Graph(
                id="component-timeline-chart",
                figure=create_timeline_chart(),
                config={"displayModeBar": False},
                style={"height": "250px"}
            )
        ], className="p-3")
    ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

    # Component History
    dbc.Card([
        dbc.CardHeader([
            dbc.Row([
                dbc.Col(html.H5("Component History", className="header-title"), width="auto"),
                dbc.Col([
                    dbc.InputGroup([
                        dbc.InputGroupText(html.I(className="fas fa-calendar", style={"color": "#5b8ab8"})),
                        dbc.Input(
                            type="text",
                            value="9 Oct, 2025 - 16 Oct, 2025",
                            readonly=True,
                            id="component-history-date-range",
                            className="dropdown-small"
                        )
                    ], size="sm")
                ], width="auto", className="ms-auto")
            ], align="center", className="g-2")
        ], className="header-dark"),
        dbc.CardBody([
            html.Div([
                create_history_table("component")
            ], className="overflow-auto", style={"maxHeight": "300px"})
        ], className="p-3")
    ], className="card-shadow", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"})
])

# ======================== MAIN LAYOUT (Nhất quán với các page) ========================
layout = html.Div(
    [
        # Store dữ liệu nếu cần (tương lai)
        dcc.Store(id="health-data", storage_type="memory"),

        # Header Row (nhất quán: Dropdown + Title + Download)
        dbc.Row(
            [
                dbc.Col(
                    html.Div([
                        html.Label("SELECT PLANT/EQUIPMENT", className="fw-bold text-white mb-1", style={"fontSize": "13px"}),
                        dcc.Dropdown(
                            id="health-plant-equip-dropdown",
                            placeholder="Select Plant/Equipment...",
                            multi=False,
                            style={"width": "100%"},
                            className="shadow-sm",
                        )
                    ]),
                    width=3,
                ),

                dbc.Col(
                    html.H4(
                        id="health-chart-title",
                        children="📊 HEALTH SUMMARY",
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
                        id="health-download-btn",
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

        # Tabs dưới header (nhất quán)
        dbc.Row(
            dbc.Col(
                dbc.Tabs([
                    dbc.Tab(label="Equipment", tab_id="equipment", label_style={"fontWeight": "500"}),
                    dbc.Tab(label="Component", tab_id="component", label_style={"fontWeight": "500"}),
                ], id="main-tabs", active_tab="equipment", className="mb-3"),
                width=12,
            ),
            className="mt-2",
        ),

        # Nội dung tab hiển thị bên dưới (nhất quán với card style)
        html.Div(id="tab-content", className="mt-2", style={"backgroundColor": "#F8FAFD", "padding": "15px", "borderRadius": "10px", "boxShadow": "0 1px 4px rgba(0,0,0,0.05)"}),

        dcc.Download(id="health-download-data"),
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

# ======================== CALLBACKS ========================
@dash.callback(
    Output("tab-content", "children"),
    Input("main-tabs", "active_tab"),
)
def update_tab_content(active_tab):
    if active_tab == "equipment":
        return equipment_content
    elif active_tab == "component":
        return component_content
    return html.Div("Default Content")

@dash.callback(
    Output("equipment-timeline-chart", "figure"),
    Input("equipment-timeline-interval", "value"),
    prevent_initial_call=False
)
def update_equipment_timeline(interval):
    """Update equipment timeline chart"""
    return create_timeline_chart()

@dash.callback(
    Output("component-timeline-chart", "figure"),
    Input("component-timeline-interval", "value"),
    prevent_initial_call=False
)
def update_component_timeline(interval):
    """Update component timeline chart"""
    return create_timeline_chart()

@dash.callback(
    Output("health-download-data", "data", allow_duplicate=True),
    Input("health-download-btn", "n_clicks"),
    State("main-tabs", "active_tab"),
    prevent_initial_call=True,
)
def download_health_data(n_clicks, active_tab):
    """Download data dựa trên tab hiện tại"""
    if active_tab == "equipment":
        filename = "Equipment_Health_Summary.csv"
    else:
        filename = "Component_Health_Summary.csv"
    
    # Giả sử data từ store hoặc table
    df = pd.DataFrame({"Sample": ["Data"], "Value": [1]})  # Thay bằng data thực
    return dcc.send_data_frame(df.to_csv, filename, index=False)

# Để register callbacks trong main app nếu cần
def register_health_callbacks(app):
    """Register callbacks nếu dùng global app"""
    pass  # Các callback đã dùng @dash.callback