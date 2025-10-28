# import dash
# from dash import html, dcc, Input, Output
# import plotly.graph_objects as go
# import pandas as pd
# import dash_bootstrap_components as dbc
# from datetime import datetime
# from backend.utils.data_loader import load_rms_data  # Giả sử dùng load_rms_data cho ví dụ, có thể cần chỉnh sửa
# from components.vib_interface import get_vib_layout

# dash.register_page(__name__, path="/vibration/peak")

# PAGE_NAME = "Peak"

# layout = html.Div(
#     [
#         get_vib_layout(),
#         dbc.Row(
#             [
#                 dbc.Col(
#                     html.Div([
#                         html.Label("DATE RANGE", className="fw-bold text-secondary mb-0"),
#                         dcc.DatePickerRange(
#                             id="peak-date-range",
#                             display_format="DD/MM/YYYY",
#                             style={"backgroundColor": "white", "borderRadius": "8px", "padding": "4px 8px", "border": "1px solid #ccc", "width": "100%", "height": "38px"},
#                             className="shadow-sm",
#                         )
#                     ], style={'display': 'flex', 'flexDirection': 'column', 'gap': '6px'}),
#                     width=3,
#                 ),
#                 dbc.Col(
#                     html.H4(id="peak-chart-title", children="📊 Peak - Trục X", style={"textAlign": "center", "fontWeight": "600", "color": "white", "margin": "0", "fontSize": "20px"}),
#                     width=6,
#                     style={"display": "flex", "alignItems": "center", "justifyContent": "center"},
#                 ),
#                 dbc.Col(
#                     html.Button("⬇️ Tải dữ liệu", id="peak-download-btn", n_clicks=0, style={"backgroundColor": "#0074D9", "color": "white", "border": "none", "borderRadius": "8px", "padding": "6px 14px", "cursor": "pointer", "fontWeight": "500", "float": "right"}),
#                     width=3,
#                     style={"textAlign": "right"},
#                 ),
#             ],
#             align="center",
#             justify="between",
#             style={"padding": "10px 20px", "backgroundColor": "#4682B4", "borderRadius": "8px", "marginBottom": "15px", "display": "flex", "alignItems": "center"},
#         ),
#         dbc.Row(
#             [
#                 dbc.Col(
#                     dcc.Tabs(id="peak-axis-tabs", value="X", children=[dcc.Tab(label="Trục X", value="X"), dcc.Tab(label="Trục Y", value="Y"), dcc.Tab(label="Trục Z", value="Z")], style={"backgroundColor": "#F8FAFD", "borderRadius": "8px"}),
#                     width=12,
#                     style={"marginBottom": "10px"},
#                 ),
#                 dbc.Col(dcc.Graph(id="peak-plot", style={"height": "500px"}), width=12),
#             ],
#             className="mt-2",
#             style={"backgroundColor": "#F8FAFD", "padding": "15px", "borderRadius": "10px"},
#         ),
#         dcc.Download(id="peak-download-data"),
#     ],
#     style={"marginLeft": "40px", "marginTop": "40px", "paddingRight": "20px", "paddingBottom": "20px", "backgroundColor": "#F8FAFD", "minHeight": "100vh"},
# )

# @dash.callback(
#     Output("peak-plot", "figure"),
#     Output("peak-chart-title", "children"),
#     Input("peak-axis-tabs", "value"),
#     Input("peak-date-range", "start_date"),
#     Input("peak-date-range", "end_date"),
#     Input("unit-dropdown", "value"),
#     Input("position-dropdown", "value"),
# )
# def update_peak_plot(axis, start_date, end_date, unit, position):
#     df = load_rms_data(unit=unit, position=position)  # Giả sử dùng load_rms_data, cần điều chỉnh nếu có file Peak riêng
#     if not start_date or not end_date:
#         start_date = df["Timestamp"].min()
#         end_date = df["Timestamp"].max()
#     dff = df[(df["Timestamp"] >= start_date) & (df["Timestamp"] <= end_date)]

#     fig = go.Figure()
#     fig.add_trace(go.Scatter(
#         x=dff["Timestamp"],
#         y=dff[axis],
#         mode="lines+markers",
#         name=f"{position.capitalize()} - Trục {axis}",
#         line=dict(color="#0074D9"),
#         hovertemplate='<b>Thời gian</b>: %{x|%d/%m/%Y %H:%M:%S}<br><b>Giá trị Peak</b>: %{y:.2f} ' + unit + '<br><extra></extra>'
#     ))

#     fig.update_layout(
#         title=f"Peak theo thời gian - Trục {axis}",
#         xaxis_title="Thời gian",
#         yaxis_title=f"Giá trị Peak ({unit})",
#         plot_bgcolor="#F8FAFD",
#         paper_bgcolor="#F8FAFD",
#         font=dict(color="#003366"),
#         hovermode="x unified",
#         hoverlabel=dict(bgcolor="white", font_size=12, font_color="#003366")
#     )

#     chart_title = f"📊 Biểu đồ Peak - Trục {axis} ({unit})"
#     return fig, chart_title

# @dash.callback(
#     Output("peak-download-data", "data", allow_duplicate=True),
#     Input("peak-download-btn", "n_clicks"),
#     Input("unit-dropdown", "value"),
#     Input("position-dropdown", "value"),
#     prevent_initial_call=True,
# )
# def download_peak_data(n_clicks, unit, position):
#     df = load_rms_data(unit=unit, position=position)  # Cần điều chỉnh nếu có file Peak riêng
#     return dcc.send_data_frame(df.to_csv, f"Peak_data_{position}_{unit}.csv", index=False)