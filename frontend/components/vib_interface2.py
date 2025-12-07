import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import pandas as pd

# Tùy chọn cho Spectrum/Waveform 
DEFAULT_UNIT_OPTIONS = [
    {"label": "Acceleration (g)", "value": "Acceleration (g)"},
    {"label": "Velocity (mm/sec)", "value": "Velocity (mm/sec)"},
    {"label": "Displacement (micron)", "value": "Displacement (micron)"}
]

# Tùy chọn cho nhóm Amplitude 
AMPLITUDE_UNIT_OPTIONS = [
    {'label': 'mm/s', 'value': 'mm/s'},
    {'label': 'in/s', 'value': 'in/s'}
]

TEMPERATURE_UNIT_OPTIONS = [
    {'label': 'Celsius', 'value': 'Celsius'},
    {'label': 'Fahrenheit', 'value': 'Fahrenheit'}
]

# ==============================================================
# 🎨 CÁC THÀNH PHẦN LỌC (FILTER COMPONENTS)
# ==============================================================
def _get_filter_style(hidden=False):
    style = {"flex": "1 1 250px", "minWidth": "250px"}
    if hidden:
        style["display"] = "none"
    return style

# XÓA: _get_equipment_filter
# XÓA: _get_component_filter

def _get_unit_filter(hidden=False, options=DEFAULT_UNIT_OPTIONS, value=None):
    """
    Hàm filter unit đã được sửa đổi để nhận options và value động.
    """
    if value is None:
        value = options[0]['value'] if options else None
        
    return dbc.Col([
        html.Div([
            html.Label("UNIT", className="fw-bold text-secondary mb-0"),
            dcc.Dropdown(
                id="filter-unit", # ID CỤC BỘ
                options=options, 
                value=value,     
                clearable=False,
                className="shadow-sm"
            ),
        ], style={"display": "flex", "flexDirection": "column", "gap": "6px"}),
    ], style=_get_filter_style(hidden))


def _get_domain_filter(hidden=False):
    return dbc.Col([
        html.Div([
            html.Label("DOMAIN", className="fw-bold text-secondary mb-0"),
            dcc.Dropdown(
                id="filter-domain", # ID CỤC BỘ
                options=[],  
                placeholder="Select Domain",
                className="shadow-sm"
            ),
        ], style={"display": "flex", "flexDirection": "column", "gap": "6px"}),
    ], style=_get_filter_style(hidden))

# ==============================================================
# 🎨 GIAO DIỆN CHỌN FILTER (HÀM ĐỂ GỌI TỪ CÁC TRANG)
# ==============================================================
def create_layout(title: str, active_filters: list, unit_group: str="default"):
    """
    Tạo ra layout filter linh hoạt cho CÁC FILTER CỤC BỘ (Unit, Domain).
    """
    if unit_group == "amplitude":
        current_unit_options = AMPLITUDE_UNIT_OPTIONS
        current_unit_value = AMPLITUDE_UNIT_OPTIONS[0]['value'] 
    elif unit_group =="temperature":
        current_unit_options = TEMPERATURE_UNIT_OPTIONS
        current_unit_value = TEMPERATURE_UNIT_OPTIONS[0]['value'] 
    else: # "default"
        current_unit_options = DEFAULT_UNIT_OPTIONS
        current_unit_value = DEFAULT_UNIT_OPTIONS[0]['value']
        
    # Chỉ render các filter cục bộ
    local_filters = [
        _get_unit_filter(
            hidden="unit" not in active_filters,
            options=current_unit_options,
            value=current_unit_value
        ),
        _get_domain_filter(hidden="domain" not in active_filters),
    ]

    return html.Div([
        dbc.Row(
            dbc.Col(
                html.H4(f"{title}", className="text-white p-2 m-0 text-center"),
                style={
                    "backgroundColor": "#4682B4",
                    "borderTopLeftRadius": "8px",
                    "borderTopRightRadius": "8px",
                },
            )
        ),
        dbc.Row(
            local_filters, # Chỉ render filter cục bộ
            className="mt-2 p-3 bg-light shadow-sm rounded-bottom", 
            style={
                "display": "flex", 
                "flexWrap": "wrap",
                "gap": "20px"
            }
        ),
        # Store này chỉ dùng để chứa data cho biểu đồ (nếu cần)
        dcc.Store(id="loaded-data", storage_type="memory"),
    ],
    style={"marginBottom": "30px"})

# ==============================================================
# 🔄 HÀM ĐĂNG KÝ CALLBACKS (Sẽ được gọi 1 lần trong app.py)
# ==============================================================
def register_callbacks(app):
    
    # Callback này là CỤC BỘ, chỉ ảnh hưởng đến filter 'domain'
    @app.callback(
        Output("filter-domain", "options"),
        Output("filter-domain", "value"),
        Input("filter-unit", "value"),
        prevent_initial_call=True
    )
    def update_domain_options(unit):
        if unit == "Acceleration (g)":
            options = [
                {"label": "Time Domain", "value": "Time Domain"},
                {"label": "Envelope", "value": "Envelope"},
                {"label": "Denoised Time Domain", "value": "Denoised Time Domain"},
            ]
            value = "Time Domain"
        elif unit == "Velocity (mm/sec)":
            options = [
                {"label": "Frequency Domain", "value": "Frequency Domain"},
                {"label": "Order Domain", "value": "Order Domain"},
                # ... (các options khác)
            ]
            value = "Frequency Domain"
        elif unit == "Displacement (micron)":
            options = [
                {"label": "Frequency Domain", "value": "Frequency Domain"},
                {"label": "Order Domain", "value": "Order Domain"},
                {"label": "Cycles/min (CPM)", "value": "Cycles/min (CPM)"},
            ]
            value = "Frequency Domain"
        else: # Cho trường hợp "amplitude"
            options = [{"label": f"{unit} Data", "value": f"{unit} Data"}]
            value = options[0]['value'] if options else None

        return options, value