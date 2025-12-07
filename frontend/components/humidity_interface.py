import os
import json
import csv
import argparse
import requests
from datetime import datetime, timedelta, timezone
import dash
from dash import html, dcc, Input, Output, State, no_update
import dash_bootstrap_components as dbc
import pandas as pd


# ==============================================================
# 🎨 GIAO DIỆN CHỌN UNIT & COMPONENT
# ==============================================================
def get_humidity_layout():
    """
    Layout cho giao diện Humidity
    - Component selector: Inboard / Outboard
    - Unit selector: Celsius (°C) / Kelvin (K)
    - Store để chia sẻ dữ liệu
    """
    return html.Div([
        # ===== Tiêu đề vùng component =====
        dbc.Row(
            dbc.Col(
                html.H4(
                    "Select Component",
                    className="text-white p-2 m-0 text-center",
                    style={
                        "backgroundColor": "#4682B4",
                        "borderTopLeftRadius": "8px",
                        "borderTopRightRadius": "8px",
                    }
                ),
            )
        ),

        # ===== Bộ lọc: UNIT + COMPONENT =====
        dbc.Row(
            [
                # Ô chọn Unit
                dbc.Col([
                    html.Div([
                        html.Label(
                            "TEMPERATURE UNIT",
                            className="fw-bold text-secondary mb-0",
                            style={
                                "fontSize": "12px",
                                "fontWeight": "600",
                                "color": "#555",
                                "textTransform": "uppercase",
                                "letterSpacing": "0.5px",
                            }
                        ),
                        dcc.Dropdown(
                            id="humidity-unit-dropdown",
                            options=[
                                {"label": "Celsius (°C)", "value": "Celsius"},
                                {"label": "Kelvin (K)", "value": "Kelvin"},
                            ],
                            value="Celsius",
                            clearable=False,
                            className="shadow-sm",
                            style={
                                "backgroundColor": "#FFF",
                                "borderRadius": "8px",
                                "height": "38px",
                                "fontSize": "14px",
                            },
                        ),
                    ], style={
                        "display": "flex",
                        "flexDirection": "column",
                        "gap": "6px"
                    }),
                ], width=4),

                # Ô chọn Component
                dbc.Col([
                    html.Div([
                        html.Label(
                            "COMPONENT",
                            className="fw-bold text-secondary mb-0",
                            style={
                                "fontSize": "12px",
                                "fontWeight": "600",
                                "color": "#555",
                                "textTransform": "uppercase",
                                "letterSpacing": "0.5px",
                            }
                        ),
                        dcc.Dropdown(
                            id="humidity-position-dropdown",
                            options=[
                                {"label": "Inboard", "value": "Inboard"},
                                {"label": "Outboard", "value": "Outboard"},
                            ],
                            value="Inboard",
                            clearable=False,
                            className="shadow-sm",
                            style={
                                "backgroundColor": "#FFF",
                                "borderRadius": "8px",
                                "height": "38px",
                                "fontSize": "14px",
                            },
                        ),
                    ], style={
                        "display": "flex",
                        "flexDirection": "column",
                        "gap": "6px"
                    }),
                ], width=4),

                # Spacer
                dbc.Col(width=4),
            ],
            justify="between",
            align="center",
            className="g-3 mt-2 p-3 bg-light shadow-sm rounded-bottom",
            style={
                "backgroundColor": "#f8f9fa",
                "borderBottomLeftRadius": "8px",
                "borderBottomRightRadius": "8px",
            },
        ),

        # Store chia sẻ dữ liệu cho các trang biểu đồ
        dcc.Store(id="humidity-loaded-data", storage_type="memory"),
    ],
    style={"marginBottom": "30px"})


# ==============================================================
# 🔁 CALLBACK CHUNG
# ==============================================================
def register_callbacks(app):
    """
    Callback dùng chung cho tất cả các trang humidity biểu đồ.
    Tự động xác định trang hiện tại (Humidity RMS, Waveform, …)
    và gọi hàm load dữ liệu tương ứng.
    """
    @app.callback(
        Output("humidity-loaded-data", "data"),
        Input("humidity-unit-dropdown", "value"),
        Input("humidity-position-dropdown", "value"),
        State("url", "pathname"),
        prevent_initial_call=False,
    )
    def load_humidity_data(unit, position, pathname):
        """
        Load dữ liệu humidity khi:
        1. Chọn unit (°C hoặc K)
        2. Chọn component (Inboard / Outboard)
        3. Mở trang humidity
        
        Returns: Dict chứa unit, position, và metadata
        """
        if not pathname or "/humidity" not in pathname:
            return no_update

        if not unit:
            unit = "Celsius"

        if not position:
            position = "Inboard"

        try:
            # Prepare data object
            humidity_config = {
                "unit": unit,
                "position": position,
                "pathname": pathname,
                "loaded_at": datetime.now(timezone.utc).isoformat(),
            }

            # Unit conversion info
            if unit == "Celsius":
                humidity_config["unit_symbol"] = "°C"
                humidity_config["description"] = "Temperature in Celsius"
            else:  # Kelvin
                humidity_config["unit_symbol"] = "K"
                humidity_config["description"] = "Temperature in Kelvin"

            print(f"✅ Humidity Config: {position} | Unit: {unit} (°C or K)")
            return humidity_config

        except Exception as e:
            print(f"❌ Lỗi load humidity config: {e}")
            return no_update