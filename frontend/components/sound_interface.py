import dash
from dash import dcc, html, Input, Output, State, no_update
import dash_bootstrap_components as dbc
import pandas as pd
import os

# Import data loader cho Sound
from backend.utils.data_loader import load_sound_rms

# ==============================================================
# 🎨 GIAO DIỆN CHỌN POSITION (CHỈ POSITION, KHÔNG CÓ UNIT)
# ==============================================================
def get_sound_layout():
    return html.Div([
        # ===== Tiêu đề =====
        dbc.Row(
            dbc.Col(
                html.H4("🔊 Sound RMS Settings", className="text-white p-2 m-0 text-center"),
                style={
                    "backgroundColor": "#4682B4",
                    "borderTopLeftRadius": "8px",
                    "borderTopRightRadius": "8px",
                },
            )
        ),

        # ===== Bộ lọc: CHỈ POSITION =====
        dbc.Row(
            [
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
                ], width=6),
            ],
            justify="center",
            align="center",
            className="g-3 mt-2 p-3 bg-light shadow-sm rounded-bottom",
        ),

        # Store chia sẻ dữ liệu
        dcc.Store(id="sound-rms-data", storage_type="memory"),
    ],
    style={"marginBottom": "30px"})


# ==============================================================
# 🔁 CALLBACK CHUNG
# ==============================================================
def register_callbacks(app):
    """
    Load dữ liệu Sound RMS khi:
    1. Mở trang /sound/rms
    2. Chọn Position (Inboard/Outboard)
    """
    @app.callback(
        Output("sound-rms-data", "data"),
        Input("url", "pathname"),
        Input("position-dropdown", "value"),
    )
    def load_sound_rms_data(pathname, position):
        if pathname != "/sound/rms":
            return dash.no_update

        if not position:
            position = "Inboard"

        try:
            df = load_sound_rms(position)
            
            if df is None or df.empty:
                print(f"⚠️ Không có dữ liệu cho {position}")
                return []

            if "Timestamp" in df.columns:
                df["Timestamp"] = pd.to_datetime(df["Timestamp"])

            print(f"✅ Đã load {len(df)} dòng dữ liệu (Sound RMS) - {position}")
            return df.to_dict("records")

        except Exception as e:
            print(f"❌ Lỗi load dữ liệu Sound RMS: {e}")
            return []