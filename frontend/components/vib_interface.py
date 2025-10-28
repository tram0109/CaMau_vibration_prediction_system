import dash
from dash import dcc, html, Input, Output, State, no_update
import dash_bootstrap_components as dbc
import pandas as pd
import os

# Import tất cả các loader có thể dùng
from backend.utils.data_loader import (
    load_speed_data,
    # load_rms_data,   # sẽ thêm sau nếu cần
    # load_peak_data,  # ví dụ
)

# ==============================================================
# 🎨 GIAO DIỆN CHỌN UNIT & POSITION
# ==============================================================
def get_vib_layout():
    return html.Div([
        # ===== Tiêu đề vùng mount =====
        dbc.Row(
            dbc.Col(
                html.H4("Mount Type - Vertical", className="text-white p-2 m-0 text-center"),
                style={
                    "backgroundColor": "#4682B4",
                    "borderTopLeftRadius": "8px",
                    "borderTopRightRadius": "8px",
                },
            )
        ),

        # ===== Bộ lọc: UNIT + POSITION =====
        dbc.Row(
            [
                # Ô chọn đơn vị
                dbc.Col([
                    html.Div([
                        html.Label("UNIT", className="fw-bold text-secondary mb-0"),
                        dcc.Dropdown(
                            id="unit-dropdown",
                            options=[
                                {"label": "Acceleration (g)", "value": "Acceleration (g)"},
                                {"label": "Velocity (mm/sec)", "value": "Velocity (mm/sec)"},
                                {"label": "Displacement (micron)", "value": "Displacement (micron)"},
                            ],
                            value="Acceleration (g)",
                            className="shadow-sm",
                            style={
                                "backgroundColor": "#FFF",
                                "borderRadius": "8px",
                                "height": "38px",
                            },
                        ),
                    ], style={"display": "flex", "flexDirection": "column", "gap": "6px"}),
                ], width=4),

                # Ô chọn vị trí
                dbc.Col([
                    html.Div([
                        html.Label("POSITION", className="fw-bold text-secondary mb-0"),
                        dcc.Dropdown(
                            id="position-dropdown",
                            options=[
                                {"label": "Inboard", "value": "Inboard"},
                                {"label": "Outboard", "value": "Outboard"},
                            ],
                            value="Inboard",
                            className="shadow-sm",
                            style={
                                "backgroundColor": "#FFF",
                                "borderRadius": "8px",
                                "height": "38px",
                            },
                        ),
                    ], style={"display": "flex", "flexDirection": "column", "gap": "6px"}),
                ], width=4),
            ],
            justify="between",
            align="center",
            className="g-3 mt-2 p-3 bg-light shadow-sm rounded-bottom",
        ),

        # Store chia sẻ dữ liệu cho các trang biểu đồ
        dcc.Store(id="loaded-data", storage_type="memory"),
    ],
    style={"marginBottom": "30px"})


# ==============================================================
# 🔁 CALLBACK CHUNG
# ==============================================================
def register_callbacks(app):
    """
    Callback dùng chung cho tất cả các trang biểu đồ.
    Tự động xác định trang hiện tại (Speed, RMS, …)
    và gọi hàm load dữ liệu tương ứng.
    """
    @app.callback(
        Output("loaded-data", "data"),
        Input("load-speed-btn", "n_clicks"),  
        State("position-dropdown", "value"),
        State("url", "pathname"),            
        prevent_initial_call=True
    )
    def load_vibration_data(n_clicks, position, pathname):
        if not n_clicks:
            return no_update

        # Xác định loại dữ liệu dựa trên đường dẫn trang
        pathname = (pathname or "").lower()
        df = pd.DataFrame()

        try:
            if "speed" in pathname:
                df = load_speed_data(position)
            # elif "rms" in pathname:
            #     df = load_rms_data(position)
            # elif "peak" in pathname:
            #     df = load_peak_data(position)
            else:
                print(f"⚠️ Không xác định được loại dữ liệu cho trang: {pathname}")
                return []

            if df is None or df.empty:
                print(f"⚠️ Không có dữ liệu cho {position} tại {pathname}")
                return []

            print(f"✅ Đã load {len(df)} dòng dữ liệu ({pathname}) - {position}")
            return df.to_dict("records")

        except Exception as e:
            print(f"❌ Lỗi load dữ liệu {pathname}: {e}")
            return []
