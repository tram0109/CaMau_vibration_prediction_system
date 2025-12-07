import dash
from dash import html, dcc, Input, Output, State, no_update
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from datetime import datetime, timedelta, date
import pandas as pd
import sys
from pathlib import Path
from dash import callback_context
from components.selection_card import create_layout as create_selection_card

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

dash.register_page(__name__, path="/health-summary")

# ======================================================
# 🎨 HELPER FUNCTIONS
# ======================================================
def get_default_date_range():
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    return start_date, end_date

default_start, default_end = get_default_date_range()

def create_timeline_chart():
    """Tạo biểu đồ timeline với notifications"""
    start_date = datetime(2025, 4, 18)
    dates = [start_date + timedelta(days=i) for i in range(183)]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=[1] * len(dates),
        mode='lines',
        line=dict(color='#28a745', width=10),
        name='Health Status',
        hovertemplate='%{x|%d %b %Y}<extra></extra>'
    ))
    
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
            marker=dict(size=12, color='white', line=dict(color='#666', width=2)),
            hovertemplate=f'Notification<br>%{{x|%d %b %Y}}<extra></extra>',
            showlegend=False
        ))
    
    fig.update_layout(
        xaxis=dict(title="", showgrid=True, gridcolor='#e0e0e0', tickformat='%b %d', tickangle=-45),
        yaxis=dict(title="", showticklabels=False, range=[0.5, 1.5], showgrid=False),
        plot_bgcolor='#f9f9f9',
        height=250,
        margin=dict(l=50, r=20, t=10, b=80),
        hovermode='x unified',
        paper_bgcolor='white'
    )
    
    return fig

def create_health_status_table(health_data: dict) -> dbc.Table:
    """
    Tạo bảng health status (dạng ngang) một cách linh động
    từ bất kỳ dict dữ liệu nào được truyền vào.
    """
    if not health_data:
        # Tạo DataFrame rỗng với thông báo
        df = pd.DataFrame([{"Status": "No data available"}])
    else:
        
        friendly_data = {}
        for key, value in health_data.items():
            friendly_data[key] = value
        df = pd.DataFrame([friendly_data])

    return dbc.Table.from_dataframe(
        df,
        bordered=False, 
        hover=True, 
        responsive=True, 
        className="mb-0 striped table-small",
        striped=True
    )

def create_empty_table() -> dbc.Table:
    """Tạo bảng rỗng"""
    df = pd.DataFrame([{
        "Recommendation": "No data",
        "Fault Mode": "N/A",
        "RUL": "N/A",
        "Health Status": "N/A",
        "UF": "N/A",
        "MTTA": "N/A",
        "Date": "N/A"
    }])
    return dbc.Table.from_dataframe(df, bordered=False, hover=True, responsive=True,
                                   className="mb-0 striped table-small", striped=True)


def create_history_table():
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

# ======================================================
# 📋 LAYOUT
# ======================================================

layout = html.Div([
    dcc.Store(id='selected-equipment-store', data=None),
    dcc.Store(id='selected-component-store', data=None),

    # ===== TABS =====
    dbc.Tabs([
        # ===== EQUIPMENT TAB =====
        dbc.Tab(
            label="Equipment",
            tab_id="equipment",
            label_style={"fontWeight": "500"},
            children=[
                html.Div([

                    dbc.Card([
                        dbc.CardBody([
                            dbc.Row([
                                dbc.Col([
                                    html.Label("Select Equipment", className="fw-bold mb-2"),
                                    dcc.Dropdown(
                                        id="equipment-display-dropdown",
                                        options=[
                                            {"label": "Blower H-1781", "value": 1}
                                        ],
                                        value=1,
                                        disabled=True,  # Không cho click
                                        clearable=False,
                                        searchable=False,
                                        style={"cursor": "not-allowed"}
                                    )
                                ], width=4),
                            ], className="g-3")
                        ], className="p-3")
                    ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

                    # Health Status Card
                    dbc.Card([
                        dbc.CardHeader(
                            html.H5("Equipment Health Status", className="header-title"),
                            className="header-dark"
                        ),
                        dbc.CardBody([
                            dbc.Row([
                                dbc.Col([
                                    html.H6("Fault Mode :", className="mb-3 fw-bold"),
                                    html.Div(
                                        id="equipment-health-table",
                                        style={
                                            "maxHeight": "300px",
                                            "overflowY": "auto",
                                            "paddingRight": "10px"
                                        }
                                    )
                                ], width=9),
                                dbc.Col([
                                    html.Img(
                                        src="../assets/blower_image.jpg",
                                        alt="Equipment Image",
                                        style={
                                            "width": "100%",
                                            "height": "100px",
                                            "objectFit": "cover",
                                            "borderRadius": "2px"
                                        }
                                    )
                                ], width=3, style={"display": "flex", "alignItems": "center", "justifyContent": "center"})
                            ], className="g-3")
                        ], className="p-3")
                    ], className="card-shadow mb-3",
                       style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),
                       

                    dbc.Card([
                        dbc.CardHeader([
                                dbc.Row(
                                    [
                                        # Col 1: Title (Ở bên trái)
                                        dbc.Col(
                                            html.H5("Equipment Timeline", className="header-title"),
                                            width="auto"
                                        ),
                                        
                                        # Col 2: Dropdown Interval (Đẩy sang phải)
                                        dbc.Col(
                                            dcc.Dropdown(
                                                id="equipment-timeline-interval-eq", 
                                                options=[
                                                    {"label": "Daily", "value": "daily"},
                                                    {"label": "Weekly", "value": "weekly"},
                                                    {"label": "Monthly", "value": "monthly"}
                                                ],
                                                value="weekly",
                                                clearable=False,
                                                className="dropdown-small",
                                                style={"width": "120px", "fontSize": "0.875rem"}
                                            ),
                                            width="auto", 
                                            className="ms-auto" # Đẩy Col này sang phải
                                        ),

                                        # Col 3: THÊM MỚI PRESETS (với ID mới)
                                        dbc.Col(
                                            dbc.DropdownMenu(
                                                label="Presets",
                                                children=[
                                                    # Đặt ID mới, ví dụ 'timeline-preset-...'
                                                    dbc.DropdownMenuItem("Today", id="timeline-preset-today"),
                                                    dbc.DropdownMenuItem("Yesterday", id="timeline-preset-yesterday"),
                                                    dbc.DropdownMenuItem("Week", id="timeline-preset-week"),
                                                    dbc.DropdownMenuItem("Month", id="timeline-preset-month"),
                                                    dbc.DropdownMenuItem("6 months", id="timeline-preset-6months"),
                                                    dbc.DropdownMenuItem("Year", id="timeline-preset-year"),
                                                ],
                                                color="light", 
                                                size="sm",
                                                toggle_style={"borderRadius": "6px"}
                                            ),
                                            width="auto", 
                                        ),

                                        # Col 4: DatePicker (với ID mới)
                                        dbc.Col(
                                            dbc.InputGroup(
                                                [
                                                    dbc.InputGroupText(html.I(className="fas fa-calendar-alt")),
                                                    dcc.DatePickerRange(
                                                        id="equipment-timeline-date-range-eq",
                                                        display_format="DD MMM, YYYY",
                                                        start_date=datetime(2025, 5, 4), # Bạn có thể dùng default_start
                                                        end_date=datetime(2025, 11, 2),   # Bạn có thể dùng default_end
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
                                        )
                                    ], 
                                    align="center",
                                    className="g-2" # Thêm khoảng đệm
                                )
                            ], className="header-dark"),
                        
                        dbc.CardBody([
                            # Legend Row
                            html.Div([
                                html.Span([
                                    html.Span("●", style={"color": "#28a745", "marginRight": "8px"}),
                                    html.Span("Acceptable", style={"color": "black", "fontWeight": "500"})
                                ]),

                                html.Span([
                                    html.Span( "  ●", style={"color": "#ffc107", "marginRight": "8px",}),
                                    html.Span("Trending", style={"color": "black", "fontWeight": "500"})
                                ]),
                                
                                html.Span([
                                    html.Span( "  ●", style={"color": "#fd7e14", "marginRight": "8px"}),
                                    html.Span("Unsatisfactory", style={"color": "black", "fontWeight": "500"})
                                ]),
                                
                                html.Span([
                                    html.Span( "  ●", style={"color": "#dc3545", "marginRight": "8px"}),
                                    html.Span("Unacceptable", style={"color": "black", "fontWeight": "500"})
                                ]),
                            ], style={"marginBottom": "15px"}),
                            
                            # Fault Indicators Legend
                            html.Div([
                                html.Span([
                                    html.I(
                                        className="fas fa-exclamation-triangle me-2",
                                        style={"color": "#dc3545"}
                                    ),
                                    "Late-Stage Fault"
                                ], style={"marginRight": "20px"}),
                                html.Span([
                                    html.I(
                                        className="fas fa-edit me-2",
                                        style={"color": "#fd7e14"}
                                    ),
                                    "Early-Stage Fault"
                                ], style={"marginRight": "20px"}),
                                html.Span([
                                    html.I(
                                        className="fas fa-circle me-2",
                                        style={"color": "#ffc107"}
                                    ),
                                    "Anomaly Detected"
                                ], style={"marginRight": "20px"}),
                                html.Span([
                                    html.I(
                                        className="fas fa-flag me-2",
                                        style={"color": "#6c757d"}
                                    ),
                                    "Caution"
                                ], style={"marginRight": "20px"}),
                                html.Span([
                                    html.I(
                                        className="fas fa-triangle me-2",
                                        style={"color": "#17a2b8"}
                                    ),
                                    "Condition Intelligence"
                                ]),
                            ], style={"marginBottom": "15px", "backgroundColor": "#f0f0f0", "padding": "8px", "borderRadius": "4px"}),
                            
                            # Chart
                            dcc.Graph(
                                id="equipment-timeline-chart",
                                figure=create_timeline_chart(),
                                config={"displayModeBar": False},
                                style={"height": "200px", "marginBottom": "0"}
                            )
                        ], className="p-3")
                    ], className="card-shadow mb-3",
                       style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

                    dbc.Card([
                        dbc.CardHeader([
                            dbc.Row([
                                dbc.Col(html.H5("Equipment History", className="header-title"), width="auto"),
                                dbc.Col(
                                    dbc.DropdownMenu(
                                        label="Presets",  # Chữ hiển thị trên nút
                                        children=[
                                            dbc.DropdownMenuItem("Today", id="preset-today"),
                                            dbc.DropdownMenuItem("Yesterday", id="preset-yesterday"),
                                            dbc.DropdownMenuItem("Week", id="preset-week"),
                                            dbc.DropdownMenuItem("Month", id="preset-month"),
                                            dbc.DropdownMenuItem("6 months", id="preset-6months"),
                                            dbc.DropdownMenuItem("Year", id="preset-year"),
                                        ],
                                        color="white", 
                                        size="sm",
                                        toggle_style={
                                            "borderRadius": "6px"  # <-- Ghi giá trị bạn muốn ở đây
                                    }
                                    ),
                                    width="auto", 
                                    className="ms-auto"
                                ),

    
                                
                                dbc.Col(
                                    dbc.InputGroup(
                                        [
                                            # 1. Icon (đặt bên trái)
                                            dbc.InputGroupText(
                                                html.I(className="fas fa-calendar-alt")
                                            ),
                                            
                                            # 2. DatePicker (đặt bên phải)
                                            dcc.DatePickerRange(
                                                id="my-date-picker",
                                                start_date=default_start,
                                                end_date=default_end,
                                                display_format="DD MMM, YYYY",
                                                month_format="MMMM YYYY",
                                                show_outside_days=True,
                                                number_of_months_shown=2, # <-- Nên dùng 2 tháng
                                                
                                                # FIX 1: Thêm class "form-control" của Bootstrap
                                                className="form-control",
                                                
                                                # FIX 2: Style cỡ chữ cho khớp
                                                style={"fontSize": "0.875rem"}
                                            ),
                                        ],
                                        size="sm" # <-- Ép cả nhóm có chiều cao "small"
                                    ),
                                    width="auto", # Col tự co giãn
                                )
                            ], align="center")
                        ], className="header-dark"),
                        
                        dbc.CardBody([
                            html.Div(
                                create_history_table(),
                                className="overflow-auto",
                                style={"maxHeight": "300px"}
                            )
                        ], className="p-3")
                    ], className="card-shadow",
                       style={ "position": "relative", "zIndex": "1"})
                ], style={"marginTop": "15px"})
            ]
        ),

        # ===== COMPONENT TAB =====
        dbc.Tab(
            label="Component",
            tab_id="component",
            label_style={"fontWeight": "500"},
            children=[
                html.Div([
                    # Selection Card
                    # dbc.Card([
                    #     dbc.CardBody([
                    #         dbc.Row([
                    #             dbc.Col([
                    #                 html.Label("Select Equipment", className="fw-bold mb-2"),
                    #                 dcc.Dropdown(
                    #                     id="equipment-dropdown-comp",
                    #                     placeholder="Choose equipment..."
                    #                 )
                    #             ], width=4),
                                
                    #             dbc.Col([
                    #                 html.Label("Select Component", className="fw-bold mb-2"),
                    #                 dcc.Dropdown(
                    #                     id="component-dropdown",
                    #                     placeholder="Choose component..."
                    #                 )
                    #             ], width=4)
                    #         ], className="g-3")
                    #     ], className="p-3")
                    # ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),
                    create_selection_card(),
                    # Health Status Card
                    dbc.Card([
                        dbc.CardHeader(
                            html.H5("Component Health Status", className="header-title"),
                            className="header-dark"
                        ),
                        dbc.CardBody([
                            dbc.Row([
                                dbc.Col([
                                    html.H6("Fault Mode :", className="mb-3 fw-bold"),
                                    html.Div(id="component-health-table")
                                ], width=9),
                                dbc.Col([
                                    html.Img(
                                        src="../assets/blower_image.jpg",
                                        alt="Equipment Image",
                                        style={
                                            "width": "100%",
                                            "height": "100px",
                                            "objectFit": "cover",
                                            "borderRadius": "2px"
                                        }
                                    )
                                ], width=3, style={"display": "flex", "alignItems": "center", "justifyContent": "center"})
                            ], className="g-3")
                        ], className="p-3")
                    ], className="card-shadow mb-3",
                       style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),

                    # Component Timeline Card 
                    dbc.Card([
                        dbc.CardHeader([
                            dbc.Row(
                                [
                                    # Col 1: Title (Sửa thành "Component")
                                    dbc.Col(
                                        html.H5("Component Timeline", className="header-title"),
                                        width="auto"
                                    ),
                                    
                                    # Col 2: Dropdown Interval (ID mới)
                                    dbc.Col(
                                        dcc.Dropdown(
                                            id="component-timeline-interval", # <-- ID MỚI
                                            options=[
                                                {"label": "Daily", "value": "daily"},
                                                {"label": "Weekly", "value": "weekly"},
                                                {"label": "Monthly", "value": "monthly"}
                                            ],
                                            value="weekly",
                                            clearable=False,
                                            className="dropdown-small",
                                            style={"width": "120px", "fontSize": "0.875rem"}
                                        ),
                                        width="auto", 
                                        className="ms-auto" # Đẩy sang phải
                                    ),

                                    # Col 3: Presets (ID mới)
                                    dbc.Col(
                                        dbc.DropdownMenu(
                                            label="Presets",
                                            children=[
                                                # ID mới với hậu tố '-comp'
                                                dbc.DropdownMenuItem("Today", id="comp-preset-today"),
                                                dbc.DropdownMenuItem("Yesterday", id="comp-preset-yesterday"),
                                                dbc.DropdownMenuItem("Week", id="comp-preset-week"),
                                                dbc.DropdownMenuItem("Month", id="comp-preset-month"),
                                                dbc.DropdownMenuItem("6 months", id="comp-preset-6months"),
                                                dbc.DropdownMenuItem("Year", id="comp-preset-year"),
                                            ],
                                            color="light", 
                                            size="sm",
                                            toggle_style={"borderRadius": "6px"}
                                        ),
                                        width="auto", 
                                    ),

                                    # Col 4: DatePicker (ID mới)
                                    dbc.Col(
                                        dbc.InputGroup(
                                            [
                                                dbc.InputGroupText(html.I(className="fas fa-calendar-alt")),
                                                dcc.DatePickerRange(
                                                    id="component-timeline-date-range", # <-- ID MỚI
                                                    display_format="DD MMM, YYYY",
                                                    start_date=default_start, # Dùng giá trị default
                                                    end_date=default_end,     # Dùng giá trị default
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
                                    )
                                ], 
                                align="center",
                                className="g-2" # Thêm khoảng đệm
                            )
                        ], className="header-dark"),
                        
                        dbc.CardBody([
                            html.Div([
                                html.Span([
                                    html.Span("●", style={"color": "#28a745", "marginRight": "8px"}),
                                    html.Span("Acceptable", style={"color": "black", "fontWeight": "500"})
                                ]),

                                html.Span([
                                    html.Span( "  ●", style={"color": "#ffc107", "marginRight": "8px",}),
                                    html.Span("Trending", style={"color": "black", "fontWeight": "500"})
                                ]),
                                
                                html.Span([
                                    html.Span( "  ●", style={"color": "#fd7e14", "marginRight": "8px"}),
                                    html.Span("Unsatisfactory", style={"color": "black", "fontWeight": "500"})
                                ]),
                                
                                html.Span([
                                    html.Span( "  ●", style={"color": "#dc3545", "marginRight": "8px"}),
                                    html.Span("Unacceptable", style={"color": "black", "fontWeight": "500"})
                                ]),
                            ], style={"marginBottom": "15px"}),
                            
                            html.Div([
                                html.Span([
                                    html.I(
                                        className="fas fa-exclamation-triangle me-2",
                                        style={"color": "#dc3545"}
                                    ),
                                    "Late-Stage Fault"
                                ], style={"marginRight": "20px"}),
                                html.Span([
                                    html.I(
                                        className="fas fa-edit me-2",
                                        style={"color": "#fd7e14"}
                                    ),
                                    "Early-Stage Fault"
                                ], style={"marginRight": "20px"}),
                                html.Span([
                                    html.I(
                                        className="fas fa-circle me-2",
                                        style={"color": "#ffc107"}
                                    ),
                                    "Anomaly Detected"
                                ], style={"marginRight": "20px"}),
                                html.Span([
                                    html.I(
                                        className="fas fa-flag me-2",
                                        style={"color": "#6c757d"}
                                    ),
                                    "Caution"
                                ], style={"marginRight": "20px"}),
                                html.Span([
                                    html.I(
                                        className="fas fa-triangle me-2",
                                        style={"color": "#17a2b8"}
                                    ),
                                    "Condition Intelligence"
                                ]),
                            ], style={"marginBottom": "15px", "backgroundColor": "#f0f0f0", "padding": "8px", "borderRadius": "4px"}),
                            
                            
                            dcc.Graph(
                                id="component-timeline-chart", # <-- ID MỚI
                                figure=create_timeline_chart(),
                                config={"displayModeBar": False},
                                style={"height": "250px"}
                            )
                        ], className="p-3")
                    ], className="card-shadow mb-3",
                        style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"}),
                        
                # Component history Card (ĐÃ SỬA)
                        dbc.Card([
                            dbc.CardHeader([
                                dbc.Row(
                                    [
                                        # Col 1: Title (Đổi H5)
                                        dbc.Col(
                                            html.H5("Component History", className="header-title"), 
                                            width="auto"
                                        ),
                                        
                                        # Col 2: Presets (ID MỚI)
                                        dbc.Col(
                                            dbc.DropdownMenu(
                                                label="Presets",
                                                children=[
                                                    # Thêm hậu tố '-comp' cho ID
                                                    dbc.DropdownMenuItem("Today", id="comp-preset-today"),
                                                    dbc.DropdownMenuItem("Yesterday", id="comp-preset-yesterday"),
                                                    dbc.DropdownMenuItem("Week", id="comp-preset-week"),
                                                    dbc.DropdownMenuItem("Month", id="comp-preset-month"),
                                                    dbc.DropdownMenuItem("6 months", id="comp-preset-6months"),
                                                    dbc.DropdownMenuItem("Year", id="comp-preset-year"),
                                                ],
                                                color="white", 
                                                size="sm",
                                                toggle_style={"borderRadius": "6px"}
                                            ),
                                            width="auto", 
                                            className="ms-auto"
                                        ),
                        
                                        # Col 3: DatePicker (ID MỚI)
                                        dbc.Col(
                                            dbc.InputGroup(
                                                [
                                                    dbc.InputGroupText(
                                                        html.I(className="fas fa-calendar-alt")
                                                    ),
                                                    dcc.DatePickerRange(
                                                        id="comp-date-picker", # <-- ID MỚI
                                                        start_date=default_start,
                                                        end_date=default_end,
                                                        display_format="DD MMM, YYYY",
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
                                        )
                                    ], 
                                    align="center",
                                    className="g-2" # Thêm khoảng đệm
                                )
                            ], className="header-dark"),
                            
                            dbc.CardBody([
                                html.Div(
                                    create_history_table(),
                                    className="overflow-auto",
                                    style={"maxHeight": "300px"}
                                )
                            ], className="p-3")
                        ], className="card-shadow",
                           style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"})
                           
                ], style={"marginTop": "15px"})
            ]
        ),
    ], id="health-tabs", active_tab="equipment", className="mb-3"),

], style={
    "marginLeft": "40px",
    "marginTop": "40px",
    "paddingRight": "20px",
    "paddingBottom": "20px",
    "backgroundColor": "#F8FAFD",
    "minHeight": "100vh",
})

# ===== CALLBACK 6: Update Equipment Health Status =====
@dash.callback(
    Output('equipment-health-table', 'children'),
    Input('selected-equipment-store', 'data'),
    prevent_initial_call=False
)
def update_equipment_health(equipment_id):
    """Cập nhật health status của equipment"""
    if not equipment_id:
        return create_empty_table()
    
    try:
        
        health_data = {
            "Health Status": "Acceptable",
            "RUL": "80%",
            "UF": "0.96",
            "Latest 'Running Condition' Data": "2025-11-04 08:33:07",
            "Energy Loss (INR)": "NA",
            "MTTA (Days)": "21"
        }
        
        return create_health_status_table(health_data)
    except Exception as e:
        print(f"❌ Error: {e}")
        return create_empty_table()


# ===== CALLBACK 7: Update Component Health Status =====
@dash.callback(
    Output('component-health-table', 'children'),
    Input('selected-component-store', 'data'),
    prevent_initial_call=False
)
def update_component_health(component_id):
    """Cập nhật health status của component"""
    if not component_id:
        return create_empty_table()
    
    try:
        
        health_data = {
            "Health Status": "Acceptable",
            "RUL": "80%",
            "UF": "0.97",
            "Latest 'Running Condition' Data": "2025-11-04 08:33:07",
            "Energy Consumption (ΔkW)": "NA",
            "MTTA Days": "21 Days"
            
        }
        
        return create_health_status_table(health_data)
    except Exception as e:
        print(f"❌ Error: {e}")
        return create_empty_table()
    
@dash.callback(
    Output("equipment-timeline-chart", "figure"),
    Input("equipment-timeline-interval-eq", "value"),
    prevent_initial_call=False
)
def update_equipment_timeline(interval):
    """Update equipment timeline chart dựa trên interval"""
    return create_timeline_chart()
# ===== Toggle DatePicker Wrapper =====

@dash.callback(
    Output("my-date-picker", "start_date"),
    Output("my-date-picker", "end_date"),
    [
        Input("preset-today", "n_clicks"),
        Input("preset-yesterday", "n_clicks"),
        Input("preset-week", "n_clicks"),
        Input("preset-month", "n_clicks"),
        Input("preset-6months", "n_clicks"),
        Input("preset-year", "n_clicks"),
    ],
    prevent_initial_call=True
)
def update_datepicker_from_presets(
    n_today, n_yesterday, n_week, n_month, n_sixmonths, n_year
):
    ctx = callback_context
    if not ctx.triggered:
        return no_update, no_update

    # Lấy ID của nút preset vừa được bấm
    id_triggered = ctx.triggered[0]["prop_id"].split(".")[0]
    
    now = date.today()
    start_date, end_date = None, None

    if id_triggered == "preset-today":
        start_date = end_date = now
    elif id_triggered == "preset-yesterday":
        start_date = end_date = (now - timedelta(days=1))
    elif id_triggered == "preset-week":
        start_date = (now - timedelta(days=7))
        end_date = now
    elif id_triggered == "preset-month":
        start_date = (now - timedelta(days=30))
        end_date = now
    elif id_triggered == "preset-6months":
        start_date = (now - timedelta(days=180))
        end_date = now
    elif id_triggered == "preset-year":
        start_date = (now - timedelta(days=365))
        end_date = now

    if start_date and end_date:
        return start_date, end_date

    return no_update, no_update



@dash.callback(
    Output("equipment-timeline-date-range-eq", "start_date"),
    Output("equipment-timeline-date-range-eq", "end_date"),
    [
        Input("timeline-preset-today", "n_clicks"),
        Input("timeline-preset-yesterday", "n_clicks"),
        Input("timeline-preset-week", "n_clicks"),
        Input("timeline-preset-month", "n_clicks"),
        Input("timeline-preset-6months", "n_clicks"),
        Input("timeline-preset-year", "n_clicks"),
    ],
    prevent_initial_call=True
)
def update_timeline_datepicker_from_presets(
    n_today, n_yesterday, n_week, n_month, n_sixmonths, n_year
):
    ctx = callback_context
    if not ctx.triggered:
        return no_update, no_update

    # Lấy ID của nút preset vừa được bấm
    id_triggered = ctx.triggered[0]["prop_id"].split(".")[0]
    
    now = date.today()
    start_date, end_date = None, None

    # Logic tính toán y hệt
    if id_triggered == "timeline-preset-today":
        start_date = end_date = now
    elif id_triggered == "timeline-preset-yesterday":
        start_date = end_date = (now - timedelta(days=1))
    elif id_triggered == "timeline-preset-week":
        start_date = (now - timedelta(days=7))
        end_date = now
    elif id_triggered == "timeline-preset-month":
        start_date = (now - timedelta(days=30))
        end_date = now
    elif id_triggered == "timeline-preset-6months":
        start_date = (now - timedelta(days=180))
        end_date = now
    elif id_triggered == "timeline-preset-year":
        start_date = (now - timedelta(days=365))
        end_date = now

    if start_date and end_date:
        return start_date, end_date

    return no_update, no_update



# CALLBACK MỚI CHO PRESETS CỦA "COMPONENT TIMELINE"
@dash.callback(
    Output("component-timeline-date-range", "start_date"),
    Output("component-timeline-date-range", "end_date"),
    [
        Input("comp-preset-today", "n_clicks"),
        Input("comp-preset-yesterday", "n_clicks"),
        Input("comp-preset-week", "n_clicks"),
        Input("comp-preset-month", "n_clicks"),
        Input("comp-preset-6months", "n_clicks"),
        Input("comp-preset-year", "n_clicks"),
    ],
    prevent_initial_call=True
)
def update_component_datepicker_from_presets(
    n_today, n_yesterday, n_week, n_month, n_sixmonths, n_year
):
    ctx = callback_context
    if not ctx.triggered:
        return no_update, no_update

    id_triggered = ctx.triggered[0]["prop_id"].split(".")[0]
    
    now = date.today()
    start_date, end_date = None, None

    if id_triggered == "comp-preset-today":
        start_date = end_date = now
    elif id_triggered == "comp-preset-yesterday":
        start_date = end_date = (now - timedelta(days=1))
    elif id_triggered == "comp-preset-week":
        start_date = (now - timedelta(days=7))
        end_date = now
    elif id_triggered == "comp-preset-month":
        start_date = (now - timedelta(days=30))
        end_date = now
    elif id_triggered == "comp-preset-6months":
        start_date = (now - timedelta(days=180))
        end_date = now
    elif id_triggered == "comp-preset-year":
        start_date = (now - timedelta(days=365))
        end_date = now

    if start_date and end_date:
        return start_date, end_date

    return no_update, no_update


