# import dash
# from dash import html, dcc, Input, Output
# import plotly.graph_objects as go
# import pandas as pd
# import dash_bootstrap_components as dbc
# from datetime import datetime
# from backend.utils.data_loader import load_rms_data
# from components.vib_interface import get_vib_layout

# dash.register_page(__name__, path="/vibration/rms")

# PAGE_NAME = "RMS"

# # ==============================================================
# # 🎨 GIAO DIỆN
# # ==============================================================
# layout = html.Div(
#     [
#         # Gọi layout từ vib_interface
#         get_vib_layout(),

#         # ======== Thanh tiêu đề trên biểu đồ =========
#         dbc.Row(
#             [
#                 # Trái: chọn thời gian hiển thị
#                 dbc.Col(
#                     html.Div([
#                         html.Label("DATE RANGE", className="fw-bold text-secondary mb-0"),
#                         dcc.DatePickerRange(
#                             id="rms-date-range",
#                             display_format="DD/MM/YYYY",
#                             style={
#                                 "backgroundColor": "white",
#                                 "borderRadius": "8px",
#                                 "padding": "4px 8px",
#                                 "border": "1px solid #ccc",
#                                 "width": "100%",
#                                 "height": "38px",
#                             },
#                             className="shadow-sm",
#                         )
#                     ], style={'display': 'flex', 'flexDirection': 'column', 'gap': '6px'}),
#                     width=3,
#                 ),

#                 # Giữa: tên biểu đồ
#                 dbc.Col(
#                     html.H4(
#                         id="rms-chart-title",
#                         children="📊 RMS - Trục X",
#                         style={
#                             "textAlign": "center",
#                             "fontWeight": "600",
#                             "color": "white",
#                             "margin": "0",
#                             "fontSize": "20px",
#                         },
#                     ),
#                     width=6,
#                     style={
#                         "display": "flex",
#                         "alignItems": "center",
#                         "justifyContent": "center",
#                     },
#                 ),

#                 # Phải: nút tải dữ liệu
#                 dbc.Col(
#                     html.Button(
#                         "⬇️ Tải dữ liệu",
#                         id="rms-download-btn",
#                         n_clicks=0,
#                         style={
#                             "backgroundColor": "#0074D9",
#                             "color": "white",
#                             "border": "none",
#                             "borderRadius": "8px",
#                             "padding": "6px 14px",
#                             "cursor": "pointer",
#                             "fontWeight": "500",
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
#             },
#         ),

#         # ======== Tabs chọn trục =========
#         dbc.Row(
#             [
#                 dbc.Col(
#                     dcc.Tabs(
#                         id="rms-axis-tabs",
#                         value="X",
#                         children=[
#                             dcc.Tab(label="Trục X", value="X"),
#                             dcc.Tab(label="Trục Y", value="Y"),
#                             dcc.Tab(label="Trục Z", value="Z"),
#                         ],
#                         style={
#                             "backgroundColor": "#F8FAFD",
#                             "borderRadius": "8px",
#                         },
#                     ),
#                     width=12,
#                     style={"marginBottom": "10px"},
#                 ),

#                 # Biểu đồ
#                 dbc.Col(
#                     dcc.Graph(id="rms-plot", style={"height": "500px"}),
#                     width=12,
#                 ),
#             ],
#             className="mt-2",
#             style={
#                 "backgroundColor": "#F8FAFD",
#                 "padding": "15px",
#                 "borderRadius": "10px",
#             },
#         ),

#         dcc.Download(id="rms-download-data"),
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

# # ==============================================================
# # 🔁 CALLBACKS
# # ==============================================================

# @dash.callback(
#     Output("rms-plot", "figure"),
#     Output("rms-chart-title", "children"),
#     Input("rms-axis-tabs", "value"),
#     Input("rms-date-range", "start_date"),
#     Input("rms-date-range", "end_date"),
#     Input("unit-dropdown", "value"),
#     Input("position-dropdown", "value"),
# )
# def update_rms_plot(axis, start_date, end_date, unit, position):
#     # Load dữ liệu dựa trên vị trí
#     df = load_rms_data(unit=unit, position=position)

#     # Filter by date range
#     if not start_date or not end_date:
#         start_date = df["Timestamp"].min()
#         end_date = df["Timestamp"].max()
#     dff = df[(df["Timestamp"] >= start_date) & (df["Timestamp"] <= end_date)]

#     # Create Plotly figure
#     fig = go.Figure()
#     fig.add_trace(go.Scatter(
#         x=dff["Timestamp"],
#         y=dff[axis],
#         mode="lines+markers",
#         name=f"{position.capitalize()} - Trục {axis}",
#         line=dict(color="#3C8B3E"),
#         hovertemplate=
#         '<b>Thời gian</b>: %{x|%d/%m/%Y %H:%M:%S}<br>'+
#         '<b>Giá trị RMS</b>: %{y:.2f} ' + unit + '<br>'+
#         '<extra></extra>'
#     ))

#     # Update layout with hover settings
#     fig.update_layout(
#         title=f"RMS theo thời gian - Trục {axis}",
#         xaxis_title="Thời gian",
#         yaxis_title=f"Giá trị RMS ({unit})",
#         plot_bgcolor="#F8FAFD",
#         paper_bgcolor="#F8FAFD",
#         font=dict(color="#003366"),
#         hovermode="x unified",  # Hiển thị tooltip khi hover
#         hoverlabel=dict(bgcolor="white", font_size=12, font_color="#003366")
#     )

#     chart_title = f"📊 Biểu đồ RMS - Trục {axis} ({unit})"
#     return fig, chart_title

# @dash.callback(
#     Output("rms-download-data", "data",allow_duplicate=True),
#     Input("rms-download-btn", "n_clicks"),
#     Input("unit-dropdown", "value"),
#     Input("position-dropdown", "value"),
#     prevent_initial_call=True,
# )
# def download_data(n_clicks, unit, position):
#     df = load_rms_data(unit=unit, position=position)
#     return dcc.send_data_frame(df.to_csv, f"RMS_data_{position}_{unit}.csv", index=False)