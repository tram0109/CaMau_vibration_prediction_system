# import dash
# from dash import html, dcc, Input, Output, State
# import plotly.graph_objects as go
# import pandas as pd
# import dash_bootstrap_components as dbc
# from components.sound_interface import get_sound_layout
# from backend.utils.data_loader import load_sound_rms


# dash.register_page(__name__, path="/sound/rms")

# layout = html.Div(
#     [
#         get_sound_layout(),  # sidebar + dropdown position

#         # Store dữ liệu sound rms
#         dcc.Store(id="sound-rms-data", storage_type="memory"),

#         # ===== Header (Date + Title + Download) =====
#         dbc.Row(
#             [
#                 dbc.Col(
#                     html.Div([
#                         html.Label("DATE RANGE", className="fw-bold text-secondary text-white mb-1"),
#                         dcc.DatePickerRange(
#                             id="sound-rms-date-range",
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
#                         id="sound-rms-chart-title",
#                         children="🔊 SOUND RMS",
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
#                         id="sound-rms-download-btn",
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
#                 dcc.Graph(id="sound-rms-plot", style={"height": "520px"}),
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

#         dcc.Download(id="sound-rms-download-data"),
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
#     Output("sound-rms-data", "data"),
#     Input("url", "pathname"),
#     Input("position-dropdown", "value"),
# )
# def load_sound_rms_on_page_open(pathname, position):
#     """
#     Load dữ liệu Sound RMS khi:
#     - Mở trang /sound/rms
#     - Chọn Position (Inboard/Outboard)
#     """
#     if pathname != "/sound/rms":
#         return dash.no_update

#     if not position:
#         position = "Inboard"

#     try:
#         df = load_sound_rms(position)
        
#         if df is None or df.empty:
#             print(f"⚠️ Không có dữ liệu Sound RMS cho {position}")
#             return []

#         # Convert Timestamp to datetime
#         if "Timestamp" in df.columns:
#             df["Timestamp"] = pd.to_datetime(df["Timestamp"])

#         print(f"✅ Load Sound RMS {len(df)} dòng - {position}")
#         return df.to_dict("records")

#     except Exception as e:
#         print(f"❌ Lỗi load Sound RMS: {e}")
#         return []


# # 2️⃣ Set mặc định DatePickerRange = 1 tháng cuối dữ liệu
# @dash.callback(
#     Output("sound-rms-date-range", "start_date"),
#     Output("sound-rms-date-range", "end_date"),
#     Input("sound-rms-data", "data")
# )
# def set_default_date_range(data):
#     """
#     Tự động set date range = 1 tháng cuối cùng của dữ liệu
#     """
#     if not data:
#         return dash.no_update, dash.no_update

#     try:
#         df = pd.DataFrame(data)
#         df["Timestamp"] = pd.to_datetime(df["Timestamp"])
        
#         end_date = df["Timestamp"].max()
#         start_date = end_date - pd.DateOffset(months=1)
        
#         return start_date.date(), end_date.date()

#     except Exception as e:
#         print(f"❌ Lỗi set date range: {e}")
#         return dash.no_update, dash.no_update


# # 3️⃣ Vẽ biểu đồ Sound RMS (CẬP NHẬT X-AXIS)
# @dash.callback(
#     Output("sound-rms-plot", "figure"),
#     Output("sound-rms-chart-title", "children"),
#     Input("sound-rms-date-range", "start_date"),
#     Input("sound-rms-date-range", "end_date"),
#     Input("sound-rms-data", "data"),
#     State("position-dropdown", "value"),
# )
# def update_sound_rms_plot(start_date, end_date, data, position):
#     """
#     Vẽ biểu đồ Sound RMS theo thời gian
#     - X-axis: Lấy từ dữ liệu thực tế (không dùng freq="1D")
#     - Y-axis: Sound RMS (dB)
#     """
#     if not data:
#         return go.Figure(), "🔊 SOUND RMS"

#     try:
#         df = pd.DataFrame(data)
        
#         if df.empty or "Timestamp" not in df.columns:
#             return go.Figure(), "⚠️ Không có dữ liệu"

#         df["Timestamp"] = pd.to_datetime(df["Timestamp"])

#         # Set mặc định date range nếu không có
#         if not start_date or not end_date:
#             start_date = df["Timestamp"].min().date()
#             end_date = df["Timestamp"].max().date()
#         else:
#             start_date = pd.to_datetime(start_date)
#             end_date = pd.to_datetime(end_date)

#         if not position:
#             position = "Inboard"

#         # Lọc dữ liệu trong phạm vi ngày
#         mask = (df["Timestamp"] >= start_date) & (df["Timestamp"] <= end_date)
#         df_plot = df.loc[mask].copy()

#         if df_plot.empty:
#             return go.Figure(), f"⚠️ Không có dữ liệu trong khoảng này - {position}"

#         # Xác định cột Sound_RMS
#         if "Sound_RMS" not in df_plot.columns and len(df_plot.columns) > 1:
#             # Giả sử cột thứ 2 là Sound_RMS
#             df_plot["Sound_RMS"] = df_plot.iloc[:, 1].astype(float)

#         # Fill NaN values
#         df_plot["Sound_RMS"] = df_plot["Sound_RMS"].fillna(method='ffill')

#         # ===== LẤYTICKVALS TỪ DỮ LIỆU THỰC TẾ (FIX X-AXIS) =====
#         df_plot["Date"] = df_plot["Timestamp"].dt.date
#         unique_dates = sorted(df_plot["Date"].unique())
        
#         tickvals = []
#         ticktext = []
        
#         for date in unique_dates:
#             # Lấy timestamp đầu tiên của mỗi ngày
#             first_ts = df_plot[df_plot["Date"] == date]["Timestamp"].iloc[0]
#             tickvals.append(first_ts)
#             # Label: Ngày thực tế dữ liệu bắt đầu
#             ticktext.append(first_ts.strftime("%d-%b-%Y -%H:%M"))

#         # ===== VẼ BIỂU ĐỒ =====
#         fig = go.Figure()
#         fig.add_trace(go.Scatter(
#             x=df_plot["Timestamp"],
#             y=df_plot["Sound_RMS"],
#             mode="lines+markers",
#             name=f"Sound RMS - {position}",
#             line=dict(color="#E74C3C", width=2),
#             marker=dict(size=4),
#             hovertemplate='<b>Thời gian:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
#                           '<b>Sound RMS:</b> %{y:.2f} dB<extra></extra>'
#         ))

#         # Tính Y-axis range
#         max_y = df_plot["Sound_RMS"].max()
#         min_y = df_plot["Sound_RMS"].min()
#         buffer = (max_y - min_y) * 0.1 if (max_y - min_y) > 0 else max_y * 0.1

#         # ===== CẬP NHẬT AXES =====
#         fig.update_yaxes(
#             range=[max(0, min_y - buffer), max_y + buffer],
#             tickformat=".2f",
#             gridcolor="#E0E0E0",
#         )

#         # X-AXIS: Dùng tickvals từ dữ liệu thực tế
#         fig.update_xaxes(
#             tickvals=tickvals,      # ✅ Tick từ dữ liệu thực tế
#             ticktext=ticktext,      # ✅ Label ngày
#             tickangle=-90,
#             showgrid=True,
#             showline=True,
#             ticklabelmode="instant",
#             ticks="outside",        
#             showticklabels=True,      
#             tickfont=dict(size=10, color="black"),
#             linecolor="black",       
#         )

#         # Update layout
#         fig.update_layout(
#             title=f"Sound RMS theo thời gian - {position}",
#             xaxis_title="Thời gian",
#             yaxis_title="Sound RMS (dB)",
#             plot_bgcolor="#FFFFFF",
#             paper_bgcolor="#FFFFFF",
#             font=dict(color="#003366"),
#             hovermode="x unified",
#             margin=dict(l=40, r=20, t=40, b=100)  # Tăng bottom margin cho x-axis labels
#         )

#         return fig, f"🔊 Biểu đồ SOUND RMS - {position}"

#     except Exception as e:
#         print(f"❌ Lỗi vẽ biểu đồ: {e}")
#         return go.Figure(), "⚠️ Lỗi vẽ biểu đồ"


# # 4️⃣ Tải CSV
# @dash.callback(
#     Output("sound-rms-download-data", "data", allow_duplicate=True),
#     Input("sound-rms-download-btn", "n_clicks"),
#     State("sound-rms-data", "data"),
#     State("position-dropdown", "value"),
#     prevent_initial_call=True,
# )
# def download_sound_rms_data(n_clicks, data, position):
#     """
#     Download dữ liệu Sound RMS thành CSV
#     """
#     if not data:
#         return None
    
#     try:
#         df = pd.DataFrame(data)
#         filename = f"Sound_RMS_{position}.csv"
#         return dcc.send_data_frame(df.to_csv, filename, index=False)
    
#     except Exception as e:
#         print(f"❌ Lỗi download: {e}")
#         return None





# import dash
# from dash import html, dcc, Input, Output, State, no_update, callback_context
# import plotly.graph_objects as go
# import pandas as pd
# import dash_bootstrap_components as dbc
# from datetime import datetime, date, timedelta
# import sys
# from pathlib import Path

# # --- Thêm đường dẫn Backend ---
# sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

# # --- 1. IMPORT HÀM QUERY TỪ DATABASE ---
# try:
#     from backend.database.query import (
#         get_sound_rms_data,
#         get_equipment_info, 
#         get_component_info,
#     )
# except ImportError:
#     print("WARNING: Không thể import các hàm query. Sử dụng dữ liệu/hàm giả.")
#     def get_sound_rms_data(eq_name, comp_name, start, end):
#         return pd.DataFrame()
#     def get_equipment_info(id):
#         return {"name": "Demo Equipment"}
#     def get_component_info(id):
#         return {"name": "Demo Component"}

# dash.register_page(__name__, path="/sound/rms")

# # ======================================================
# # 📋 LAYOUT CỦA TRANG
# # ======================================================
# layout = html.Div(
#     [
#         # Stores
#         dcc.Store(id="sound-rms-full-data-store", storage_type="memory"),
#         dcc.Store(id="sound-rms-filtered-data-store", storage_type="memory"),
#         dcc.Store(id="sound-rms-legend-visibility", storage_type="memory", data={
#             "Sound": True,
#             "Smooth Sound": True,
#             "Non Running Sound": True
#         }),
#         dcc.Store(id="sound-rms-available-dates", storage_type="memory", data=[]),

#         # 1. CARD FILTER
#         dbc.Card(
#             dbc.CardBody(
#                 dbc.Row(
#                     [
#                         # --- CỘT 1: EQUIPMENT ---
#                         dbc.Col([
#                             html.Label("EQUIPMENT", className="fw-bold text-secondary mb-1"),
#                             dcc.Dropdown(
#                                 id="global-equipment-dropdown",
#                                 placeholder="Select Equipment...",
#                                 className="shadow-sm"
#                             )
#                         ], width=6),
                        
#                         # --- CỘT 2: COMPONENT ---
#                         dbc.Col([
#                             html.Label("COMPONENT", className="fw-bold text-secondary mb-1"),
#                             dcc.Dropdown(
#                                 id="global-component-dropdown",
#                                 placeholder="Select Component...",
#                                 className="shadow-sm"
#                             )
#                         ], width=6),
#                     ],
#                     align="center", 
#                     className="g-2"
#                 )
#             ),
#             className="card-shadow mb-3"
#         ),

#         # 2. Biểu đồ (Output)
#         dbc.Card([
#             dbc.CardHeader(
#                 dbc.Row(
#                     [
#                         # --- CỘT 1: DATE SELECT ---
#                         dbc.Col(
#                             dcc.Dropdown(
#                                 id="sound-rms-date-select",
#                                 placeholder="Select Date...",
#                                 className="shadow-sm",
#                                 style={"width": "100%"}
#                             ),
#                             width=3,
#                         ),

#                         # --- CỘT 2: TITLE (CENTER) ---
#                         dbc.Col(
#                             html.H4(
#                                 id="sound-rms-chart-title",
#                                 children="🔊 SOUND RMS",
#                                 style={
#                                     "textAlign": "center",
#                                     "fontWeight": "600",
#                                     "color": "#003366",
#                                     "margin": "0",
#                                     "fontSize": "20px",
#                                 },
#                             ),
#                             width="auto",
#                             style={"display": "flex", "alignItems": "center", "justifyContent": "center", "flex": "1"},
#                         ),

#                         # --- CỘT 3: DOWNLOAD BUTTON ---
#                         dbc.Col([
#                             dbc.Button(
#                                 [html.I(className="fas fa-download me-2"), "CSV"],
#                                 id="btn-download-sound-rms-csv",
#                                 color="primary",
#                                 className="fw-bold",
#                             ),
#                             dcc.Download(id="download-sound-rms-csv"),
#                         ], width="auto"),
#                     ],
#                     align="center",
#                     className="g-2"
#                 ),
#                 style={"backgroundColor": "#F8F9FA", "borderBottom": "2px solid #E0E0E0"}
#             ),
#             dbc.CardBody(
#                 [
#                     dcc.Loading(
#                         dcc.Graph(
#                             id="sound-rms-chart-output",
#                             style={"height": "60vh"},
#                             config={"responsive": True, "displayModeBar": True}
#                         )
#                     ),
#                 ]
#             )]
#         )
#     ],
#     style={"padding": "20px"}
# )

# # ======================================================
# # 🔄 CALLBACKS
# # ======================================================

# # Callback 1: Tải TOÀN BỘ dữ liệu khi Equipment/Component thay đổi
# @dash.callback(
#     Output("sound-rms-full-data-store", "data"),
#     Output("sound-rms-available-dates", "data"),
#     Input("global-equipment-dropdown", "value"),
#     Input("global-component-dropdown", "value"),
#     prevent_initial_call=True
# )
# def load_full_sound_rms_data_to_store(equipment_id, component_id):
#     print(f"\n✅ Callback 1: Load data - Equipment: {equipment_id}, Component: {component_id}")
    
#     if not all([equipment_id, component_id]):
#         return no_update, []

#     try:
#         eq_info = get_equipment_info(equipment_id)
#         comp_info = get_component_info(component_id)
        
#         if not eq_info or not comp_info:
#             raise Exception("Không thể tìm thấy thông tin Eq/Comp từ ID")
             
#         equipment_name = eq_info['name']
#         component_name = comp_info['name']

#         df = get_sound_rms_data(equipment_name, component_name, None, None)
        
#         if df is None or df.empty:
#             print(f"❌ Không có dữ liệu Sound RMS cho {equipment_name} / {component_name}")
#             return None, []
        
#         # ✅ Lấy danh sách ngày từ dữ liệu
#         df['timestamp'] = pd.to_datetime(df['timestamp'])
#         df['date'] = df['timestamp'].dt.date
#         available_dates = sorted(df['date'].unique().tolist(), reverse=True)
#         available_dates_str = [str(d) for d in available_dates]
        
#         print(f"✅ Đã tải {len(df)} dòng, {len(available_dates)} ngày")
#         print(f"   Dates: {available_dates_str[:5]}... (hiển thị 5 ngày đầu)")
        
#         return df.to_dict('records'), available_dates_str

#     except Exception as e:
#         print(f"❌ Lỗi khi tải full data: {e}")
#         import traceback
#         traceback.print_exc()
#         return None, []

# # Thay 2 callback này:

# # Callback 2: Populate date select dropdown
# @dash.callback(
#     Output("sound-rms-date-select", "options"),
#     Output("sound-rms-date-select", "value"),
#     Input("sound-rms-available-dates", "data"),
#     prevent_initial_call=True
# )
# def populate_date_select(available_timestamps):
#     print(f"\n✅ Callback 2: Populate date select - {len(available_timestamps)} timestamps")
    
#     if not available_timestamps:
#         return [], None
    
#     # ✅ Tạo options từ danh sách timestamp (hiển thị cả ngày + giờ:phút, tiếng Anh)
#     options = []
#     for ts_str in available_timestamps:
#         dt = pd.to_datetime(ts_str)
#         # Format: "Oct 15 2025 14:30:45"
#         label = dt.strftime("%b %d %Y %H:%M:%S")
#         options.append({"label": label, "value": ts_str})
    
#     default_value = available_timestamps[0]  # Chọn timestamp mới nhất
    
#     print(f"🐞 Options sample: {options[0]['label']}")
#     print(f"🐞 Default: {default_value}")
#     return options, default_value


# # Callback 3: Vẽ biểu đồ khi chọn ngày
# @dash.callback(
#     Output("sound-rms-chart-output", "figure"),
#     Output("sound-rms-filtered-data-store", "data"),
#     Output("sound-rms-chart-title", "children"),
#     [
#         Input("sound-rms-full-data-store", "data"),
#         Input("sound-rms-date-select", "value"),
#         Input("sound-rms-legend-visibility", "data"),
#     ],
#     prevent_initial_call=True
# )
# def draw_sound_rms_chart(full_data, selected_date, legend_visibility):
#     print(f"\n✅ Callback 3: Draw chart - Selected date: {selected_date}")
    
#     if not full_data or not selected_date:
#         print("❌ No data or date selected")
#         return go.Figure(), None, "🔊 SOUND RMS"

#     df_full = pd.DataFrame(full_data)
#     df_full['timestamp'] = pd.to_datetime(df_full['timestamp'])
    
#     # ✅ Lọc dữ liệu: 5 tháng với timestamp được chọn ở giữa (2.5 tháng trước + 2.5 tháng sau)
#     selected_dt = pd.to_datetime(selected_date)
    
#     # Tính 2.5 tháng trước và sau (75 ngày mỗi bên)
#     filter_start_dt = selected_dt - pd.Timedelta(days=75)
#     filter_end_dt = selected_dt + pd.Timedelta(days=75)
    
#     df_filtered = df_full[
#         (df_full['timestamp'] >= filter_start_dt) &
#         (df_full['timestamp'] <= filter_end_dt)
#     ].copy()
    
#     print(f"🐞 Filtered data (5 months): {len(df_filtered)} points")
#     print(f"🐞 Range: {filter_start_dt} to {filter_end_dt}")
#     print(f"🐞 Selected timestamp (center): {selected_dt}")
    
#     if df_filtered.empty:
#         print("❌ No data for selected date")
#         return go.Figure(), None, f"🔊 SOUND RMS - {selected_date} (No data)"
    
#     sound_col = "Sound_dB"
#     if sound_col not in df_filtered.columns:
#         print(f"❌ Column '{sound_col}' not found")
#         return go.Figure(), None, "SOUND RMS"
    
#     # ======================================================
#     # VẼ BIỂU ĐỒ
#     # ======================================================
#     fig = go.Figure()
    
#     # ✅ Trace 1: Sound RMS
#     print(f"🐞 Adding Sound trace with {len(df_filtered)} points")
#     fig.add_trace(go.Scatter(
#         x=df_filtered["timestamp"],
#         y=df_filtered[sound_col],
#         mode="markers",
#         name="Sound",
#         marker=dict(color="#3498DB", size=5),
#         visible=legend_visibility.get("Sound", True),
#         hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
#                       '<b>Sound RMS:</b> %{y:.2f} dB<extra></extra>'
#     ))
    
#     # ✅ Trace 2: Smooth Sound RMS
#     if len(df_filtered) > 1:
#         print(f"🐞 Adding Smooth Sound trace")
#         span = max(3, len(df_filtered) // 100)
#         df_filtered['smooth_sound_rms'] = df_filtered[sound_col].ewm(span=span, adjust=False).mean()
#         fig.add_trace(go.Scatter(
#             x=df_filtered["timestamp"],
#             y=df_filtered['smooth_sound_rms'],
#             mode="lines",
#             name="Smooth Sound",
#             line=dict(color="#F39C12", width=2.5),
#             visible=legend_visibility.get("Smooth Sound", True),
#             hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
#                           '<b>Smooth:</b> %{y:.2f} dB<extra></extra>'
#         ))
    
#     # ✅ Trace 3: Non Running (gaps > 1 hour)
#     try:
#         if not df_filtered.empty and legend_visibility.get("Non Running Sound", True):
#             df_sorted = df_filtered.sort_values('timestamp').reset_index(drop=True)
#             time_diffs = df_sorted['timestamp'].diff().dt.total_seconds()
#             gap_indices = time_diffs[time_diffs > 3600].index.tolist()
            
#             print(f"🐞 Non-running gaps: {len(gap_indices)}")
            
#             if gap_indices:
#                 for gap_idx in gap_indices:
#                     prev_row = df_sorted.iloc[gap_idx - 1]
#                     curr_row = df_sorted.iloc[gap_idx]
                    
#                     fig.add_vrect(
#                         x0=prev_row['timestamp'],
#                         x1=curr_row['timestamp'],
#                         fillcolor="#D3D3D3",
#                         opacity=0.2,
#                         line_width=1,
#                         line_dash="dash",
#                         line_color="#999999",
#                         layer="below"
#                     )
                
#                 # Trace legend
#                 fig.add_trace(go.Scatter(
#                     x=[None], y=[None],
#                     mode="lines",
#                     name="Non Running Sound",
#                     line=dict(color="#D3D3D3", width=2, dash="dot"),
#                     visible=legend_visibility.get("Non Running Sound", True),
#                     showlegend=True,
#                     hoverinfo="skip"
#                 ))
#     except Exception as e:
#         print(f"⚠️ Error in non-running: {e}")
    
#     # ======================================================
#     # UPDATE AXES
#     # ======================================================
#     max_y = df_filtered[sound_col].max() if not df_filtered.empty else 100
#     min_y = df_filtered[sound_col].min() if not df_filtered.empty else 0
#     buffer = (max_y - min_y) * 0.15 if (max_y - min_y) > 0 else 10

#     fig.update_yaxes(
#         range=[min_y - buffer, max_y + buffer],
#         title_text="Sound RMS (dB)",
#         tickformat=".0f",
#         gridcolor="#E0E0E0",
#         showgrid=True,
#         showline=True,
#     )

#     # ✅ X-AXIS: Hiển thị các timestamp thực tế từ dữ liệu
#     # Lấy tất cả timestamps và tạo tickvals/ticktext từ đó
#     unique_timestamps = sorted(df_filtered['timestamp'].unique())
    
#     # Giảm số lượng ticks nếu quá nhiều (hiển thị ~15-20 ticks)
#     if len(unique_timestamps) > 20:
#         # Lấy mỗi n-th timestamp
#         n = len(unique_timestamps) // 15
#         tick_timestamps = unique_timestamps[::n]
#     else:
#         tick_timestamps = unique_timestamps
    
#     print(f"🐞 X-axis ticks: {len(tick_timestamps)} timestamps")
    
#     fig.update_xaxes(
#         title_text="Time",
#         type='date',
#         tickvals=tick_timestamps,
#         ticktext=[ts.strftime("%d-%b %H:%M") for ts in tick_timestamps],
#         showgrid=True,
#         showline=True,
#         tickangle=-90,
#         tickfont=dict(size=9, color="black"),
#         linecolor="black",
#     )

#     # Format title với tiếng Anh đầy đủ (ngày + giờ:phút)
#     selected_date_fmt = pd.to_datetime(selected_date).strftime("%b %d %Y %H:%M:%S")
    
#     fig.update_layout(
#         title=f"Sound RMS - {selected_date_fmt}",
#         xaxis_title="Time",
#         yaxis_title="Sound RMS (dB)",
#         plot_bgcolor="#FFFFFF",
#         paper_bgcolor="#FFFFFF",
#         font=dict(color="#003366", size=11),
#         hovermode="x unified",
#         margin=dict(l=50, r=20, t=60, b=80),
#         legend=dict(
#             x=0, 
#             y=1.08, 
#             bgcolor="rgba(255, 255, 255, 0.9)",
#             bordercolor="#E0E0E0",
#             borderwidth=1,
#             orientation="h",
#             yanchor="bottom",
#             xanchor="left"
#         ),
#         clickmode='event+select',
#         height=600
#     )
    
#     print(f"🐞 Figure created with {len(fig.data)} traces")
    
#     return fig, df_filtered.to_dict('records'), f"🔊 SOUND RMS - {selected_date_fmt}"


# # Callback 4: Cập nhật legend visibility khi click vào legend
# @dash.callback(
#     Output("sound-rms-legend-visibility", "data"),
#     Input("sound-rms-chart-output", "clickData"),
#     State("sound-rms-chart-output", "figure"),
#     State("sound-rms-legend-visibility", "data"),
#     prevent_initial_call=True
# )
# def toggle_sound_rms_legend_visibility(click_data, figure, current_visibility):
#     if click_data is None or figure is None:
#         return current_visibility
    
#     try:
#         curve_number = click_data.get("points", [{}])[0].get("curveNumber")
#         if curve_number is None:
#             return current_visibility
        
#         traces = figure.get("data", [])
#         if curve_number >= len(traces):
#             return current_visibility
        
#         trace_name = traces[curve_number].get("name")
        
#         if trace_name and trace_name in current_visibility:
#             current_visibility[trace_name] = not current_visibility[trace_name]
    
#     except Exception as e:
#         print(f"Lỗi khi xử lý click legend: {e}")
    
#     return current_visibility


# # Callback 5: Download CSV
# @dash.callback(
#     Output("download-sound-rms-csv", "data"),
#     Input("btn-download-sound-rms-csv", "n_clicks"),
#     State("sound-rms-filtered-data-store", "data"),
#     prevent_initial_call=True,
# )
# def download_sound_rms_csv(n_clicks, filtered_data):
#     if filtered_data is None:
#         return no_update
#     df = pd.DataFrame(filtered_data)
#     return dcc.send_data_frame(df.to_csv, "sound_rms_data_filtered.csv", index=False)


#ổn
# import dash
# from dash import html, dcc, Input, Output, State, no_update, callback_context
# import plotly.graph_objects as go
# import pandas as pd
# import dash_bootstrap_components as dbc
# from datetime import datetime, date, timedelta
# import sys
# from pathlib import Path

# # --- Thêm đường dẫn Backend ---
# sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

# # --- 1. IMPORT HÀM QUERY TỪ DATABASE ---
# try:
#     from backend.database.query import (
#         get_sound_rms_data,
#         get_equipment_info, 
#         get_component_info,
#     )
# except ImportError:
#     print("WARNING: Không thể import các hàm query. Sử dụng dữ liệu/hàm giả.")
#     def get_sound_rms_data(eq_name, comp_name, start, end):
#         return pd.DataFrame()
#     def get_equipment_info(id):
#         return {"name": "Demo Equipment"}
#     def get_component_info(id):
#         return {"name": "Demo Component"}

# dash.register_page(__name__, path="/sound/rms")

# # ======================================================
# # 📋 LAYOUT CỦA TRANG
# # ======================================================
# layout = html.Div(
#     [
#         # Stores
#         dcc.Store(id="sound-rms-full-data-store", storage_type="memory"),
#         dcc.Store(id="sound-rms-filtered-data-store", storage_type="memory"),
#         dcc.Store(id="sound-rms-legend-visibility", storage_type="memory", data={
#             "Sound": True,
#             "Smooth Sound": True,
#             "Non Running Sound": True
#         }),

#         # 1. CARD FILTER
#         dbc.Card(
#             dbc.CardBody(
#                 dbc.Row(
#                     [
#                         # --- CỘT 1: EQUIPMENT ---
#                         dbc.Col([
#                             html.Label("EQUIPMENT", className="fw-bold text-secondary mb-1"),
#                             dcc.Dropdown(
#                                 id="global-equipment-dropdown",
#                                 placeholder="Select Equipment...",
#                                 className="shadow-sm"
#                             )
#                         ], width=6),
                        
#                         # --- CỘT 2: COMPONENT ---
#                         dbc.Col([
#                             html.Label("COMPONENT", className="fw-bold text-secondary mb-1"),
#                             dcc.Dropdown(
#                                 id="global-component-dropdown",
#                                 placeholder="Select Component...",
#                                 className="shadow-sm"
#                             )
#                         ], width=6),
#                     ],
#                     align="center", 
#                     className="g-2"
#                 )
#             ),
#             className="card-shadow mb-3"
#         ),

#         # 2. Biểu đồ (Output)
#         dbc.Card([
#             dbc.CardHeader(
#                 dbc.Row(
#                     [
#                         # --- CỘT 1: PRESETS ---
#                         dbc.Col(
#                             dbc.DropdownMenu(
#                                 label="Presets",
#                                 children=[
#                                     dbc.DropdownMenuItem("Today", id="sound-rms-preset-today"),
#                                     dbc.DropdownMenuItem("Yesterday", id="sound-rms-preset-yesterday"),
#                                     dbc.DropdownMenuItem("Week", id="sound-rms-preset-week"),
#                                     dbc.DropdownMenuItem("Month", id="sound-rms-preset-month"),
#                                     dbc.DropdownMenuItem("3 Months", id="sound-rms-preset-3months"),
#                                     dbc.DropdownMenuItem("6 Months", id="sound-rms-preset-6months"),
#                                     dbc.DropdownMenuItem("Year", id="sound-rms-preset-year"),
#                                 ],
#                                 color="light", 
#                                 size="sm",
#                                 toggle_style={"borderRadius": "6px"}
#                             ),
#                             width="auto", 
#                         ),

#                         # --- CỘT 2: DATE PICKER ---
#                         dbc.Col(
#                             dbc.InputGroup(
#                                 [
#                                     dbc.InputGroupText(html.I(className="fas fa-calendar-alt")),
#                                     dcc.DatePickerRange(
#                                         id="sound-rms-date-range",
#                                         display_format="DD MMM, YYYY",
#                                         start_date=None,
#                                         end_date=None,
#                                         with_portal=False,
#                                         month_format="MMMM YYYY",
#                                         show_outside_days=True,
#                                         number_of_months_shown=2,
#                                         className="form-control",
#                                         style={"fontSize": "0.875rem"}
#                                     ),
#                                 ],
#                                 size="sm"
#                             ),
#                             width="auto",
#                         ),

#                         # --- CỘT 3: TITLE (CENTER) ---
#                         dbc.Col(
#                             html.H4(
#                                 id="sound-rms-chart-title",
#                                 children="🔊 SOUND RMS",
#                                 style={
#                                     "textAlign": "center",
#                                     "fontWeight": "600",
#                                     "color": "#003366",
#                                     "margin": "0",
#                                     "fontSize": "20px",
#                                 },
#                             ),
#                             width="auto",
#                             style={"display": "flex", "alignItems": "center", "justifyContent": "center", "flex": "1"},
#                         ),

#                         # --- CỘT 4: DOWNLOAD BUTTON ---
#                         dbc.Col([
#                             dbc.Button(
#                                 [html.I(className="fas fa-download me-2"), "CSV"],
#                                 id="btn-download-sound-rms-csv",
#                                 color="primary",
#                                 className="fw-bold",
#                             ),
#                             dcc.Download(id="download-sound-rms-csv"),
#                         ], width="auto"),
#                     ],
#                     align="center",
#                     className="g-2"
#                 ),
#                 style={"backgroundColor": "#F8F9FA", "borderBottom": "2px solid #E0E0E0"}
#             ),
#             dbc.CardBody(
#                 [
#                     dcc.Loading(
#                         dcc.Graph(
#                             id="sound-rms-chart-output",
#                             style={"height": "60vh"},
#                             config={"responsive": True, "displayModeBar": True}
#                         )
#                     ),
#                 ]
#             )]
#         )
#     ],
#     style={"padding": "20px"}
# )

# # ======================================================
# # 🔄 CALLBACKS
# # ======================================================

# # Callback 1: Tải TOÀN BỘ dữ liệu khi Equipment/Component thay đổi
# @dash.callback(
#     Output("sound-rms-full-data-store", "data"),
#     Input("global-equipment-dropdown", "value"),
#     Input("global-component-dropdown", "value"),
#     prevent_initial_call=True
# )
# def load_full_sound_rms_data_to_store(equipment_id, component_id):
#     print(f"\n✅ Callback 1: Load data - Equipment: {equipment_id}, Component: {component_id}")
    
#     if not all([equipment_id, component_id]):
#         return no_update

#     try:
#         eq_info = get_equipment_info(equipment_id)
#         comp_info = get_component_info(component_id)
        
#         if not eq_info or not comp_info:
#             raise Exception("Không thể tìm thấy thông tin Eq/Comp từ ID")
             
#         equipment_name = eq_info['name']
#         component_name = comp_info['name']

#         df = get_sound_rms_data(equipment_name, component_name, None, None)
        
#         if df is None or df.empty:
#             print(f"❌ Không có dữ liệu Sound RMS cho {equipment_name} / {component_name}")
#             return None
        
#         df['timestamp'] = pd.to_datetime(df['timestamp'])
#         print(f"✅ Đã tải {len(df)} dòng (Full) vào Store")
#         print(f"   Range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
#         return df.to_dict('records')

#     except Exception as e:
#         print(f"❌ Lỗi khi tải full data: {e}")
#         import traceback
#         traceback.print_exc()
#         return None


# # Callback 2: Set ngày mặc định + Vẽ biểu đồ
# @dash.callback(
#     Output("sound-rms-date-range", "start_date"),
#     Output("sound-rms-date-range", "end_date"),
#     Output("sound-rms-chart-output", "figure"),
#     Output("sound-rms-filtered-data-store", "data"),
#     Output("sound-rms-chart-title", "children"),
#     [
#         Input("sound-rms-full-data-store", "data"),
#         Input("sound-rms-date-range", "start_date"),
#         Input("sound-rms-date-range", "end_date"),
#         Input("global-equipment-dropdown", "value"),
#         Input("global-component-dropdown", "value"),
#         Input("sound-rms-preset-today", "n_clicks"),
#         Input("sound-rms-preset-yesterday", "n_clicks"),
#         Input("sound-rms-preset-week", "n_clicks"),
#         Input("sound-rms-preset-month", "n_clicks"),
#         Input("sound-rms-preset-3months", "n_clicks"),
#         Input("sound-rms-preset-6months", "n_clicks"),
#         Input("sound-rms-preset-year", "n_clicks"),
#         Input("sound-rms-legend-visibility", "data"),
#     ],
#     prevent_initial_call=True
# )
# def filter_and_draw_sound_rms_graph(
#     trigger_data_store, 
#     trigger_start_date, 
#     trigger_end_date, 
#     equipment_id,
#     component_id,
#     n_today, n_yesterday, n_week, n_month, n_3months, n_6months, n_year,
#     legend_visibility
# ):
#     print("\n" + "="*70)
#     print("✅ CALLBACK 2 ĐƯỢC TRIGGER (Sound RMS)")
#     print("="*70)
    
#     ctx = callback_context
#     triggered_id = ctx.triggered[0]["prop_id"].split(".")[0] if ctx.triggered else None
#     print(f"🐞 Triggered by: {triggered_id}")
#     print(f"🐞 Store data length: {len(trigger_data_store) if trigger_data_store else 0}")
    
#     if not trigger_data_store:
#         print("❌ trigger_data_store is None")
#         return no_update, no_update, go.Figure(), None, " SOUND RMS"

#     df_full = pd.DataFrame(trigger_data_store)
#     if df_full.empty:
#         print("❌ df_full is empty")
#         return no_update, no_update, go.Figure(), None, " SOUND RMS"

#     df_full['timestamp'] = pd.to_datetime(df_full['timestamp'])
    
#     # ======================================================
#     # SET NGÀY THÁNG LOGIC
#     # ======================================================
#     now = date.today()
    
#     if triggered_id == "sound-rms-full-data-store":
#         start_date = df_full['timestamp'].min().date()
#         end_date = df_full['timestamp'].max().date()
#     elif triggered_id == "sound-rms-preset-today":
#         start_date = end_date = now
#     elif triggered_id == "sound-rms-preset-yesterday":
#         start_date = end_date = (now - timedelta(days=1))
#     elif triggered_id == "sound-rms-preset-week":
#         start_date = (now - timedelta(days=7))
#         end_date = now
#     elif triggered_id == "sound-rms-preset-month":
#         start_date = (now - timedelta(days=30))
#         end_date = now
#     elif triggered_id == "sound-rms-preset-3months":
#         start_date = (now - timedelta(days=90))
#         end_date = now
#     elif triggered_id == "sound-rms-preset-6months":
#         start_date = (now - timedelta(days=180))
#         end_date = now
#     elif triggered_id == "sound-rms-preset-year":
#         start_date = (now - timedelta(days=365))
#         end_date = now
#     else:
#         start_date = trigger_start_date
#         end_date = trigger_end_date
    
#     if start_date is None:
#         start_date = df_full['timestamp'].min().date()
#     if end_date is None:
#         end_date = df_full['timestamp'].max().date()
    
#     print(f"🐞 Date range: {start_date} to {end_date}")

#     # ======================================================
#     # LỌC DỮ LIỆU
#     # ======================================================
#     filter_start_dt = pd.to_datetime(start_date)
#     filter_end_dt = (pd.to_datetime(end_date) + pd.Timedelta(days=1))

#     df_filtered = df_full[
#         (df_full['timestamp'] >= filter_start_dt) &
#         (df_full['timestamp'] < filter_end_dt)
#     ].copy()

#     print(f"🐞 df_filtered shape: {df_filtered.shape}")

#     sound_col = "Sound_dB"
    
#     if sound_col not in df_filtered.columns:
#         print(f"❌ Column '{sound_col}' not found")
#         return no_update, no_update, go.Figure(), None, "SOUND RMS"
        

#     # ======================================================
#     # VẼ BIỂU ĐỒ
#     # ======================================================
#     fig = go.Figure()
    
#     # ✅ Trace 1: Sound RMS
#     print(f"🐞 Adding Sound trace with {len(df_filtered)} points")
#     fig.add_trace(go.Scatter(
#         x=df_filtered["timestamp"],
#         y=df_filtered[sound_col],
#         mode="markers",
#         name="Sound",
#         marker=dict(color="#3498DB", size=5),
#         visible=legend_visibility.get("Sound", True),
#         hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
#                       '<b>Sound RMS:</b> %{y:.2f} dB<extra></extra>'
#     ))
    
#     # ✅ Trace 2: Smooth Sound RMS
#     if len(df_filtered) > 1:
#         print(f"🐞 Adding Smooth Sound trace")
#         span = max(3, len(df_filtered) // 100)
#         df_filtered['smooth_sound_rms'] = df_filtered[sound_col].ewm(span=span, adjust=False).mean()
#         fig.add_trace(go.Scatter(
#             x=df_filtered["timestamp"],
#             y=df_filtered['smooth_sound_rms'],
#             mode="lines",
#             name="Smooth Sound",
#             line=dict(color="#F39C12", width=2.5),
#             visible=legend_visibility.get("Smooth Sound", True),
#             hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
#                           '<b>Smooth:</b> %{y:.2f} dB<extra></extra>'
#         ))
    
#     # ✅ Trace 3: Non Running (gaps > 1 hour)
#     try:
#         if not df_filtered.empty and legend_visibility.get("Non Running Sound", True):
#             df_sorted = df_filtered.sort_values('timestamp').reset_index(drop=True)
#             time_diffs = df_sorted['timestamp'].diff().dt.total_seconds()
#             gap_indices = time_diffs[time_diffs > 3600].index.tolist()
            
#             print(f"🐞 Non-running gaps: {len(gap_indices)}")
            
#             if gap_indices:
#                 for gap_idx in gap_indices:
#                     prev_row = df_sorted.iloc[gap_idx - 1]
#                     curr_row = df_sorted.iloc[gap_idx]
                    
#                     fig.add_vrect(
#                         x0=prev_row['timestamp'],
#                         x1=curr_row['timestamp'],
#                         fillcolor="#D3D3D3",
#                         opacity=0.2,
#                         line_width=1,
#                         line_dash="dash",
#                         line_color="#999999",
#                         layer="below"
#                     )
                
#                 # Trace legend
#                 fig.add_trace(go.Scatter(
#                     x=[None], y=[None],
#                     mode="lines",
#                     name="Non Running Sound",
#                     line=dict(color="#D3D3D3", width=2, dash="dot"),
#                     visible=legend_visibility.get("Non Running Sound", True),
#                     showlegend=True,
#                     hoverinfo="skip"
#                 ))
#     except Exception as e:
#         print(f"⚠️ Error in non-running: {e}")

#     # ======================================================
#     # UPDATE AXES
#     # ======================================================
#     max_y = df_filtered[sound_col].max() if not df_filtered.empty else 100
#     min_y = df_filtered[sound_col].min() if not df_filtered.empty else 0
#     buffer = (max_y - min_y) * 0.15 if (max_y - min_y) > 0 else 10

#     fig.update_yaxes(
#         range=[min_y - buffer, max_y + buffer],
#         title_text="Sound RMS (dB)",
#         tickformat=".0f",
#         gridcolor="#E0E0E0",
#         showgrid=True,
#         showline=True,
#     )

#     # Lấy timestamps thực tế từ dữ liệu
#     if not df_filtered.empty:
#         unique_timestamps = sorted(df_filtered['timestamp'].unique())
        
#         # Giảm số ticks nếu quá nhiều
#         if len(unique_timestamps) > 20:
#             n = len(unique_timestamps) // 15
#             tick_timestamps = unique_timestamps[::n]
#         else:
#             tick_timestamps = unique_timestamps
#     else:
#         tick_timestamps = []

#     fig.update_xaxes(
#         title_text="Time",
#         type='date',
#         tickvals=tick_timestamps,
#         ticktext=[ts.strftime("%d-%b %H:%M") for ts in tick_timestamps],
#         showgrid=True,
#         showline=True,
#         tickangle=-45,
#         tickfont=dict(size=9, color="black"),
#         linecolor="black",
#     )

#     fig.update_layout(
#         title=f"Sound RMS - {start_date} to {end_date}",
#         xaxis_title="Time",
#         yaxis_title="Sound RMS (dB)",
#         plot_bgcolor="#FFFFFF",
#         paper_bgcolor="#FFFFFF",
#         font=dict(color="#003366", size=11),
#         hovermode="x unified",
#         margin=dict(l=50, r=20, t=100, b=80),
#         legend=dict(
#             x=0, 
#             y=1.08, 
#             bgcolor="rgba(255, 255, 255, 0.9)",
#             bordercolor="#E0E0E0",
#             borderwidth=1,
#             orientation="h",
#             yanchor="bottom",
#             xanchor="left"
#         ),
#         clickmode='event+select',
#         height=600
#     )
    
#     print(f"🐞 Figure created with {len(fig.data)} traces")
    
#     return start_date, end_date, fig, df_filtered.to_dict('records'), f"🔊 SOUND RMS"


# # Callback 3: Cập nhật legend visibility khi click vào legend
# @dash.callback(
#     Output("sound-rms-legend-visibility", "data"),
#     Input("sound-rms-chart-output", "clickData"),
#     State("sound-rms-chart-output", "figure"),
#     State("sound-rms-legend-visibility", "data"),
#     prevent_initial_call=True
# )
# def toggle_sound_rms_legend_visibility(click_data, figure, current_visibility):
#     if click_data is None or figure is None:
#         return current_visibility
    
#     try:
#         curve_number = click_data.get("points", [{}])[0].get("curveNumber")
#         if curve_number is None:
#             return current_visibility
        
#         traces = figure.get("data", [])
#         if curve_number >= len(traces):
#             return current_visibility
        
#         trace_name = traces[curve_number].get("name")
        
#         if trace_name and trace_name in current_visibility:
#             current_visibility[trace_name] = not current_visibility[trace_name]
    
#     except Exception as e:
#         print(f"Lỗi khi xử lý click legend: {e}")
    
#     return current_visibility


# # Callback 4: Download CSV
# @dash.callback(
#     Output("download-sound-rms-csv", "data"),
#     Input("btn-download-sound-rms-csv", "n_clicks"),
#     State("sound-rms-filtered-data-store", "data"),
#     prevent_initial_call=True,
# )
# def download_sound_rms_csv(n_clicks, filtered_data):
#     if filtered_data is None:
#         return no_update
#     df = pd.DataFrame(filtered_data)
#     return dcc.send_data_frame(df.to_csv, "sound_rms_data_filtered.csv", index=False)


import dash
from dash import html, dcc, Input, Output, State, no_update, callback_context
import plotly.graph_objects as go
import pandas as pd
import dash_bootstrap_components as dbc
from datetime import datetime, date, timedelta
import sys
from pathlib import Path
import numpy as np
from scipy import stats

# --- Thêm đường dẫn Backend ---
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

# --- 1. IMPORT HÀM QUERY TỪ DATABASE ---
try:
    from backend.database.query import (
        get_sound_rms_data,
        get_equipment_info, 
        get_component_info,
    )
except ImportError:
    print("WARNING: Không thể import các hàm query. Sử dụng dữ liệu/hàm giả.")
    def get_sound_rms_data(eq_name, comp_name, start, end):
        return pd.DataFrame()
    def get_equipment_info(id):
        return {"name": "Demo Equipment"}
    def get_component_info(id):
        return {"name": "Demo Component"}

dash.register_page(__name__, path="/sound/rms")

# ======================================================
# 🎯 HÀM TÍNH NANOAI THRESHOLD
# ======================================================

def calculate_nanoai_threshold(df_full, sound_col="Sound_dB"):
    """
    Tính NanoAI Sound Threshold theo flowchart.
    
    Args:
        df_full: DataFrame toàn bộ dữ liệu
        sound_col: Cột Sound RMS
    
    Returns:
        float: Threshold value, hoặc None nếu không thể tính
    """
    try:
        if df_full.empty:
            return None
            
        # Bước 1: Lấy dữ liệu 1 tháng cuối
        latest_date = df_full['timestamp'].max()
        one_month_ago = latest_date - pd.Timedelta(days=30)
        
        df_last_month = df_full[
            (df_full['timestamp'] >= one_month_ago) &
            (df_full['timestamp'] <= latest_date)
        ].copy()
        
        print(f"🐞 NanoAI: Last month data: {len(df_last_month)} points")
        
        # Bước 2: Kiểm tra data length < 30
        if len(df_last_month) < 30:
            print(f"⚠️ NanoAI: Data < 30, return None (insufficient data)")
            return None
        
        # Bước 3: Kiểm tra trend có flat không (dùng linear regression)
        x = np.arange(len(df_last_month))
        y = df_last_month[sound_col].values
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        
        # Nếu slope gần 0 (~< 0.01) → trend flat
        is_flat = abs(slope) < 0.01
        
        print(f"🐞 NanoAI: Slope = {slope:.6f}, Is Flat = {is_flat}")
        
        # Bước 4: Nếu trend flat → tính threshold
        if is_flat:
            # Normalize dữ liệu (0-1)
            y_min = y.min()
            y_max = y.max()
            y_normalized = (y - y_min) / (y_max - y_min + 1e-6)
            
            # Tính EMA (Exponential Moving Average) - "ema curve"
            ema = pd.Series(y_normalized).ewm(span=max(3, len(df_last_month)//10), adjust=False).mean()
            
            # Threshold = -16 dB + max(ema curve) * mean(normalized ema)
            max_ema = ema.max()
            mean_ema = ema.mean()
            
            threshold = -16 + max_ema * mean_ema
            
            print(f"🐞 NanoAI: Max EMA = {max_ema:.4f}, Mean EMA = {mean_ema:.4f}")
            print(f"✅ NanoAI Threshold = {threshold:.4f} dB")
            
            return threshold
        else:
            print(f"⚠️ NanoAI: Trend not flat, no new threshold")
            return None
            
    except Exception as e:
        print(f"❌ Lỗi tính NanoAI threshold: {e}")
        import traceback
        traceback.print_exc()
        return None

# ======================================================
# 📋 LAYOUT CỦA TRANG
# ======================================================
layout = html.Div(
    [
        # Stores
        dcc.Store(id="sound-rms-full-data-store", storage_type="memory"),
        dcc.Store(id="sound-rms-filtered-data-store", storage_type="memory"),
        dcc.Store(id="sound-rms-legend-visibility", storage_type="memory", data={
            "Sound": True,
            "Smooth Sound": True,
            "Non Running Sound": True,
            "NanoAI Threshold": True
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
                        ], width=6),
                        
                        # --- CỘT 2: COMPONENT ---
                        dbc.Col([
                            html.Label("COMPONENT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="global-component-dropdown",
                                placeholder="Select Component...",
                                className="shadow-sm"
                            )
                        ], width=6),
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
                                    dbc.DropdownMenuItem("Today", id="sound-rms-preset-today"),
                                    dbc.DropdownMenuItem("Yesterday", id="sound-rms-preset-yesterday"),
                                    dbc.DropdownMenuItem("Week", id="sound-rms-preset-week"),
                                    dbc.DropdownMenuItem("Month", id="sound-rms-preset-month"),
                                    dbc.DropdownMenuItem("3 Months", id="sound-rms-preset-3months"),
                                    dbc.DropdownMenuItem("6 Months", id="sound-rms-preset-6months"),
                                    dbc.DropdownMenuItem("Year", id="sound-rms-preset-year"),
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
                                        id="sound-rms-date-range",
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
                                id="sound-rms-chart-title",
                                children="🔊 SOUND RMS",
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
                                id="btn-download-sound-rms-csv",
                                color="primary",
                                className="fw-bold",
                            ),
                            dcc.Download(id="download-sound-rms-csv"),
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
                            id="sound-rms-chart-output",
                            style={"height": "60vh"},
                            config={"responsive": True, "displayModeBar": True}
                        )
                    ),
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
    Output("sound-rms-full-data-store", "data", allow_duplicate=True),
    Input("global-equipment-dropdown", "value"),
    Input("global-component-dropdown", "value"),
    prevent_initial_call=True
)
def load_full_sound_rms_data_to_store(equipment_id, component_id):
    print(f"\n✅ Callback 1: Load data - Equipment: {equipment_id}, Component: {component_id}")
    
    if not all([equipment_id, component_id]):
        return no_update

    try:
        eq_info = get_equipment_info(equipment_id)
        comp_info = get_component_info(component_id)
        
        if not eq_info or not comp_info:
            raise Exception("Không thể tìm thấy thông tin Eq/Comp từ ID")
             
        equipment_name = eq_info['name']
        component_name = comp_info['name']

        df = get_sound_rms_data(equipment_name, component_name, None, None)
        
        if df is None or df.empty:
            print(f"❌ Không có dữ liệu Sound RMS cho {equipment_name} / {component_name}")
            return None
        
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        print(f"✅ Đã tải {len(df)} dòng (Full) vào Store")
        print(f"   Range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
        return df.to_dict('records')

    except Exception as e:
        print(f"❌ Lỗi khi tải full data: {e}")
        import traceback
        traceback.print_exc()
        return None


# Callback 2: Set ngày mặc định + Vẽ biểu đồ
@dash.callback(
    Output("sound-rms-date-range", "start_date", allow_duplicate=True),
    Output("sound-rms-date-range", "end_date", allow_duplicate=True),
    Output("sound-rms-chart-output", "figure", allow_duplicate=True),
    Output("sound-rms-filtered-data-store", "data", allow_duplicate=True),
    Output("sound-rms-chart-title", "children", allow_duplicate=True),
    [
        Input("sound-rms-full-data-store", "data"),
        Input("sound-rms-date-range", "start_date"),
        Input("sound-rms-date-range", "end_date"),
        Input("global-equipment-dropdown", "value"),
        Input("global-component-dropdown", "value"),
        Input("sound-rms-preset-today", "n_clicks"),
        Input("sound-rms-preset-yesterday", "n_clicks"),
        Input("sound-rms-preset-week", "n_clicks"),
        Input("sound-rms-preset-month", "n_clicks"),
        Input("sound-rms-preset-3months", "n_clicks"),
        Input("sound-rms-preset-6months", "n_clicks"),
        Input("sound-rms-preset-year", "n_clicks"),
        Input("sound-rms-legend-visibility", "data"),
    ],
    prevent_initial_call=True
)
def filter_and_draw_sound_rms_graph(
    trigger_data_store, 
    trigger_start_date, 
    trigger_end_date, 
    equipment_id,
    component_id,
    n_today, n_yesterday, n_week, n_month, n_3months, n_6months, n_year,
    legend_visibility
):
    print("\n" + "="*70)
    print("✅ CALLBACK 2 ĐƯỢC TRIGGER (Sound RMS)")
    print("="*70)
    
    ctx = callback_context
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0] if ctx.triggered else None
    print(f"🐞 Triggered by: {triggered_id}")
    print(f"🐞 Store data length: {len(trigger_data_store) if trigger_data_store else 0}")
    
    if not trigger_data_store:
        print("❌ trigger_data_store is None")
        return no_update, no_update, go.Figure(), None, " SOUND RMS"

    df_full = pd.DataFrame(trigger_data_store)
    if df_full.empty:
        print("❌ df_full is empty")
        return no_update, no_update, go.Figure(), None, " SOUND RMS"

    df_full['timestamp'] = pd.to_datetime(df_full['timestamp'])
    
    # ======================================================
    # SET NGÀY THÁNG LOGIC
    # ======================================================
    now = date.today()
    
    if triggered_id == "sound-rms-full-data-store":
        start_date = df_full['timestamp'].min().date()
        end_date = df_full['timestamp'].max().date()
    elif triggered_id == "sound-rms-preset-today":
        start_date = end_date = now
    elif triggered_id == "sound-rms-preset-yesterday":
        start_date = end_date = (now - timedelta(days=1))
    elif triggered_id == "sound-rms-preset-week":
        start_date = (now - timedelta(days=7))
        end_date = now
    elif triggered_id == "sound-rms-preset-month":
        start_date = (now - timedelta(days=30))
        end_date = now
    elif triggered_id == "sound-rms-preset-3months":
        start_date = (now - timedelta(days=90))
        end_date = now
    elif triggered_id == "sound-rms-preset-6months":
        start_date = (now - timedelta(days=180))
        end_date = now
    elif triggered_id == "sound-rms-preset-year":
        start_date = (now - timedelta(days=365))
        end_date = now
    else:
        start_date = trigger_start_date
        end_date = trigger_end_date
    
    if start_date is None:
        start_date = df_full['timestamp'].min().date()
    if end_date is None:
        end_date = df_full['timestamp'].max().date()
    
    print(f"🐞 Date range: {start_date} to {end_date}")

    # ======================================================
    # LỌC DỮ LIỆU
    # ======================================================
    filter_start_dt = pd.to_datetime(start_date)
    filter_end_dt = (pd.to_datetime(end_date) + pd.Timedelta(days=1))

    df_filtered = df_full[
        (df_full['timestamp'] >= filter_start_dt) &
        (df_full['timestamp'] < filter_end_dt)
    ].copy()

    print(f"🐞 df_filtered shape: {df_filtered.shape}")

    sound_col = "Sound_dB"
    
    if sound_col not in df_filtered.columns:
        print(f"❌ Column '{sound_col}' not found")
        return no_update, no_update, go.Figure(), None, "SOUND RMS"
        

    # ======================================================
    # VẼ BIỂU ĐỒ
    # ======================================================
    fig = go.Figure()
    
    # ✅ Trace 1: Sound RMS
    print(f"🐞 Adding Sound trace with {len(df_filtered)} points")
    fig.add_trace(go.Scatter(
        x=df_filtered["timestamp"],
        y=df_filtered[sound_col],
        mode="markers",
        name="Sound",
        marker=dict(color="#3498DB", size=5),
        visible=legend_visibility.get("Sound", True),
        hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                      '<b>Sound RMS:</b> %{y:.2f} dB<extra></extra>'
    ))
    
    # ✅ Trace 2: Smooth Sound RMS
    if len(df_filtered) > 1:
        print(f"🐞 Adding Smooth Sound trace")
        span = max(3, len(df_filtered) // 100)
        df_filtered['smooth_sound_rms'] = df_filtered[sound_col].ewm(span=span, adjust=False).mean()
        fig.add_trace(go.Scatter(
            x=df_filtered["timestamp"],
            y=df_filtered['smooth_sound_rms'],
            mode="lines",
            name="Smooth Sound",
            line=dict(color="#F39C12", width=2.5),
            visible=legend_visibility.get("Smooth Sound", True),
            hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                          '<b>Smooth:</b> %{y:.2f} dB<extra></extra>'
        ))
    
    # ✅ Trace 3: Non Running (gaps > 1 hour)
    try:
        if not df_filtered.empty and legend_visibility.get("Non Running Sound", True):
            df_sorted = df_filtered.sort_values('timestamp').reset_index(drop=True)
            time_diffs = df_sorted['timestamp'].diff().dt.total_seconds()
            gap_indices = time_diffs[time_diffs > 3600].index.tolist()
            
            print(f"🐞 Non-running gaps: {len(gap_indices)}")
            
            if gap_indices:
                for gap_idx in gap_indices:
                    prev_row = df_sorted.iloc[gap_idx - 1]
                    curr_row = df_sorted.iloc[gap_idx]
                    
                    fig.add_vrect(
                        x0=prev_row['timestamp'],
                        x1=curr_row['timestamp'],
                        fillcolor="#D3D3D3",
                        opacity=0.2,
                        line_width=1,
                        line_dash="dash",
                        line_color="#999999",
                        layer="below"
                    )
                
                # Trace legend
                fig.add_trace(go.Scatter(
                    x=[None], y=[None],
                    mode="lines",
                    name="Non Running Sound",
                    line=dict(color="#D3D3D3", width=2, dash="dot"),
                    visible=legend_visibility.get("Non Running Sound", True),
                    showlegend=True,
                    hoverinfo="skip"
                ))
    except Exception as e:
        print(f"⚠️ Error in non-running: {e}")

    # ✅ THÊM: Tính NanoAI Threshold
    print(f"\n🐞 Calculating NanoAI Threshold...")
    nanoai_threshold = calculate_nanoai_threshold(df_full, sound_col)
    
    # ✅ THÊM: Vẽ Threshold line
    if nanoai_threshold is not None and legend_visibility.get("NanoAI Threshold", True):
        print(f"🐞 Adding NanoAI Threshold line: {nanoai_threshold:.4f} dB")
        
        # Thêm horizontal line
        fig.add_hline(
            y=nanoai_threshold,
            line_dash="dot",
            line_color="#EF0F0F",
            line_width=2,
            layer="below",
            annotation_text=f"Threshold: {nanoai_threshold:.2f}",
            annotation_position="right"
        )
        
        # Thêm trace legend
        fig.add_trace(go.Scatter(
            x=[None], y=[None],
            mode="lines",
            name="NanoAI Threshold",
            line=dict(color="#D3D3D3", width=2, dash="dot"),
            visible=legend_visibility.get("NanoAI Threshold", True),
            showlegend=True,
            hoverinfo="skip"
        ))
    else:
        print(f"⚠️ NanoAI Threshold not calculated")

    # ======================================================
    # UPDATE AXES
    # ======================================================
    max_y = df_filtered[sound_col].max() if not df_filtered.empty else 100
    min_y = df_filtered[sound_col].min() if not df_filtered.empty else 0
    buffer = (max_y - min_y) * 0.15 if (max_y - min_y) > 0 else 10

    fig.update_yaxes(
        range=[min_y - buffer, max_y + buffer],
        title_text="Sound RMS (dB)",
        tickformat=".0f",
        gridcolor="#E0E0E0",
        showgrid=True,
        showline=True,
    )

    # # Lấy timestamps thực tế từ dữ liệu
    # if not df_filtered.empty:
    #     unique_timestamps = sorted(df_filtered['timestamp'].unique())
        
    #     # Giảm số ticks nếu quá nhiều
    #     if len(unique_timestamps) > 20:
    #         n = len(unique_timestamps) // 15
    #         tick_timestamps = unique_timestamps[::n]
    #     else:
    #         tick_timestamps = unique_timestamps
    # else:
    #     tick_timestamps = []

    fig.update_xaxes(
        title_text="Time",
        type='date',
        # tickvals=tick_timestamps,
        # ticktext=[ts.strftime("%d-%b %H:%M") for ts in tick_timestamps],
        # 
        showgrid=True,
        showline=True,
        tickangle=-45,
        tickfont=dict(size=9, color="black"),
        linecolor="black",
        nticks=40
    )

    fig.update_layout(
        title=f"Sound RMS - {start_date} to {end_date}",
        xaxis_title="Time",
        yaxis_title="Sound RMS (dB)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#003366", size=11),
        hovermode="x unified",
        margin=dict(l=50, r=20, t=100, b=80),
        legend=dict(
            x=0, 
            y=1.08, 
            bgcolor="rgba(255, 255, 255, 0.9)",
            bordercolor="#E0E0E0",
            borderwidth=1,
            orientation="h",
            yanchor="bottom",
            xanchor="left"
        ),
        clickmode='event+select',
        height=600
    )
    
    print(f"🐞 Figure created with {len(fig.data)} traces")
    
    return start_date, end_date, fig, df_filtered.to_dict('records'), f"🔊 SOUND RMS"


# Callback 3: Cập nhật legend visibility khi click vào legend
@dash.callback(
    Output("sound-rms-legend-visibility", "data", allow_duplicate=True),
    Input("sound-rms-chart-output", "clickData"),
    State("sound-rms-chart-output", "figure"),
    State("sound-rms-legend-visibility", "data"),
    prevent_initial_call=True
)
def toggle_sound_rms_legend_visibility(click_data, figure, current_visibility):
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
    Output("download-sound-rms-csv", "data", allow_duplicate=True),
    Input("btn-download-sound-rms-csv", "n_clicks"),
    State("sound-rms-filtered-data-store", "data"),
    prevent_initial_call=True,
)
def download_sound_rms_csv(n_clicks, filtered_data):
    if filtered_data is None:
        return no_update
    df = pd.DataFrame(filtered_data)
    return dcc.send_data_frame(df.to_csv, "sound_rms_data_filtered.csv", index=False)

# ======================================================
# 📋 LAYOUT CỦA TRANG
# ======================================================
layout = html.Div(
    [
        # Stores
        dcc.Store(id="sound-rms-full-data-store", storage_type="memory"),
        dcc.Store(id="sound-rms-filtered-data-store", storage_type="memory"),
        dcc.Store(id="sound-rms-legend-visibility", storage_type="memory", data={
            "Sound": True,
            "Smooth Sound": True,
            "Non Running Sound": True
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
                        ], width=6),
                        
                        # --- CỘT 2: COMPONENT ---
                        dbc.Col([
                            html.Label("COMPONENT", className="fw-bold text-secondary mb-1"),
                            dcc.Dropdown(
                                id="global-component-dropdown",
                                placeholder="Select Component...",
                                className="shadow-sm"
                            )
                        ], width=6),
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
                                    dbc.DropdownMenuItem("Today", id="sound-rms-preset-today"),
                                    dbc.DropdownMenuItem("Yesterday", id="sound-rms-preset-yesterday"),
                                    dbc.DropdownMenuItem("Week", id="sound-rms-preset-week"),
                                    dbc.DropdownMenuItem("Month", id="sound-rms-preset-month"),
                                    dbc.DropdownMenuItem("3 Months", id="sound-rms-preset-3months"),
                                    dbc.DropdownMenuItem("6 Months", id="sound-rms-preset-6months"),
                                    dbc.DropdownMenuItem("Year", id="sound-rms-preset-year"),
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
                                        id="sound-rms-date-range",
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
                                id="sound-rms-chart-title",
                                children="🔊 SOUND RMS",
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
                                id="btn-download-sound-rms-csv",
                                color="primary",
                                className="fw-bold",
                            ),
                            dcc.Download(id="download-sound-rms-csv"),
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
                            id="sound-rms-chart-output",
                            style={"height": "60vh"},
                            config={"responsive": True, "displayModeBar": True}
                        )
                    ),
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
    Output("sound-rms-full-data-store", "data"),
    Input("global-equipment-dropdown", "value"),
    Input("global-component-dropdown", "value"),
    prevent_initial_call=True
)
def load_full_sound_rms_data_to_store(equipment_id, component_id):
    print(f"\n✅ Callback 1: Load data - Equipment: {equipment_id}, Component: {component_id}")
    
    if not all([equipment_id, component_id]):
        return no_update

    try:
        eq_info = get_equipment_info(equipment_id)
        comp_info = get_component_info(component_id)
        
        if not eq_info or not comp_info:
            raise Exception("Không thể tìm thấy thông tin Eq/Comp từ ID")
             
        equipment_name = eq_info['name']
        component_name = comp_info['name']

        df = get_sound_rms_data(equipment_name, component_name, None, None)
        
        if df is None or df.empty:
            print(f"❌ Không có dữ liệu Sound RMS cho {equipment_name} / {component_name}")
            return None
        
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        print(f"✅ Đã tải {len(df)} dòng (Full) vào Store")
        print(f"   Range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
        return df.to_dict('records')

    except Exception as e:
        print(f"❌ Lỗi khi tải full data: {e}")
        import traceback
        traceback.print_exc()
        return None


# Callback 2: Set ngày mặc định + Vẽ biểu đồ
@dash.callback(
    Output("sound-rms-date-range", "start_date"),
    Output("sound-rms-date-range", "end_date"),
    Output("sound-rms-chart-output", "figure"),
    Output("sound-rms-filtered-data-store", "data"),
    Output("sound-rms-chart-title", "children"),
    [
        Input("sound-rms-full-data-store", "data"),
        Input("sound-rms-date-range", "start_date"),
        Input("sound-rms-date-range", "end_date"),
        Input("global-equipment-dropdown", "value"),
        Input("global-component-dropdown", "value"),
        Input("sound-rms-preset-today", "n_clicks"),
        Input("sound-rms-preset-yesterday", "n_clicks"),
        Input("sound-rms-preset-week", "n_clicks"),
        Input("sound-rms-preset-month", "n_clicks"),
        Input("sound-rms-preset-3months", "n_clicks"),
        Input("sound-rms-preset-6months", "n_clicks"),
        Input("sound-rms-preset-year", "n_clicks"),
        Input("sound-rms-legend-visibility", "data"),
    ],
    prevent_initial_call=True
)
def filter_and_draw_sound_rms_graph(
    trigger_data_store, 
    trigger_start_date, 
    trigger_end_date, 
    equipment_id,
    component_id,
    n_today, n_yesterday, n_week, n_month, n_3months, n_6months, n_year,
    legend_visibility
):
    print("\n" + "="*70)
    print("✅ CALLBACK 2 ĐƯỢC TRIGGER (Sound RMS)")
    print("="*70)
    
    ctx = callback_context
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0] if ctx.triggered else None
    print(f"🐞 Triggered by: {triggered_id}")
    print(f"🐞 Store data length: {len(trigger_data_store) if trigger_data_store else 0}")
    
    if not trigger_data_store:
        print("❌ trigger_data_store is None")
        return no_update, no_update, go.Figure(), None, " SOUND RMS"

    df_full = pd.DataFrame(trigger_data_store)
    if df_full.empty:
        print("❌ df_full is empty")
        return no_update, no_update, go.Figure(), None, " SOUND RMS"

    df_full['timestamp'] = pd.to_datetime(df_full['timestamp'])
    
    # ======================================================
    # SET NGÀY THÁNG LOGIC
    # ======================================================
    now = date.today()
    
    if triggered_id == "sound-rms-full-data-store":
        start_date = df_full['timestamp'].min().date()
        end_date = df_full['timestamp'].max().date()
    elif triggered_id == "sound-rms-preset-today":
        start_date = end_date = now
    elif triggered_id == "sound-rms-preset-yesterday":
        start_date = end_date = (now - timedelta(days=1))
    elif triggered_id == "sound-rms-preset-week":
        start_date = (now - timedelta(days=7))
        end_date = now
    elif triggered_id == "sound-rms-preset-month":
        start_date = (now - timedelta(days=30))
        end_date = now
    elif triggered_id == "sound-rms-preset-3months":
        start_date = (now - timedelta(days=90))
        end_date = now
    elif triggered_id == "sound-rms-preset-6months":
        start_date = (now - timedelta(days=180))
        end_date = now
    elif triggered_id == "sound-rms-preset-year":
        start_date = (now - timedelta(days=365))
        end_date = now
    else:
        start_date = trigger_start_date
        end_date = trigger_end_date
    
    if start_date is None:
        start_date = df_full['timestamp'].min().date()
    if end_date is None:
        end_date = df_full['timestamp'].max().date()
    
    print(f"🐞 Date range: {start_date} to {end_date}")

    # ======================================================
    # LỌC DỮ LIỆU
    # ======================================================
    filter_start_dt = pd.to_datetime(start_date)
    filter_end_dt = (pd.to_datetime(end_date) + pd.Timedelta(days=1))

    df_filtered = df_full[
        (df_full['timestamp'] >= filter_start_dt) &
        (df_full['timestamp'] < filter_end_dt)
    ].copy()

    print(f"🐞 df_filtered shape: {df_filtered.shape}")

    sound_col = "Sound_dB"
    
    if sound_col not in df_filtered.columns:
        print(f"❌ Column '{sound_col}' not found")
        return no_update, no_update, go.Figure(), None, "SOUND RMS"

    # ======================================================
    # VẼ BIỂU ĐỒ
    # ======================================================
    fig = go.Figure()
    
    # ✅ Trace 1: Sound RMS
    print(f"🐞 Adding Sound trace with {len(df_filtered)} points")
    fig.add_trace(go.Scatter(
        x=df_filtered["timestamp"],
        y=df_filtered[sound_col],
        mode="markers",
        name="Sound",
        marker=dict(color="#3498DB", size=5),
        visible=legend_visibility.get("Sound", True),
        hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                      '<b>Sound RMS:</b> %{y:.2f} dB<extra></extra>'
    ))
    
    # ✅ Trace 2: Smooth Sound RMS
    if len(df_filtered) > 1:
        print(f"🐞 Adding Smooth Sound trace")
        span = max(3, len(df_filtered) // 100)
        df_filtered['smooth_sound_rms'] = df_filtered[sound_col].ewm(span=span, adjust=False).mean()
        fig.add_trace(go.Scatter(
            x=df_filtered["timestamp"],
            y=df_filtered['smooth_sound_rms'],
            mode="lines",
            name="Smooth Sound",
            line=dict(color="#F39C12", width=2.5),
            visible=legend_visibility.get("Smooth Sound", True),
            hovertemplate='<b>Time:</b> %{x|%Y-%m-%d %H:%M:%S}<br>'
                          '<b>Smooth:</b> %{y:.2f} dB<extra></extra>'
        ))
    
    # ✅ Trace 3: Non Running (gaps > 1 hour)
    try:
        if not df_filtered.empty and legend_visibility.get("Non Running Sound", True):
            df_sorted = df_filtered.sort_values('timestamp').reset_index(drop=True)
            time_diffs = df_sorted['timestamp'].diff().dt.total_seconds()
            gap_indices = time_diffs[time_diffs > 3600].index.tolist()
            
            print(f"🐞 Non-running gaps: {len(gap_indices)}")
            
            if gap_indices:
                for gap_idx in gap_indices:
                    prev_row = df_sorted.iloc[gap_idx - 1]
                    curr_row = df_sorted.iloc[gap_idx]
                    
                    fig.add_vrect(
                        x0=prev_row['timestamp'],
                        x1=curr_row['timestamp'],
                        fillcolor="#D3D3D3",
                        opacity=0.2,
                        line_width=1,
                        line_dash="dash",
                        line_color="#999999",
                        layer="below"
                    )
                
                # Trace legend
                fig.add_trace(go.Scatter(
                    x=[None], y=[None],
                    mode="lines",
                    name="Non Running Sound",
                    line=dict(color="#D3D3D3", width=2, dash="dot"),
                    visible=legend_visibility.get("Non Running Sound", True),
                    showlegend=True,
                    hoverinfo="skip"
                ))
    except Exception as e:
        print(f"⚠️ Error in non-running: {e}")

    # ======================================================
    # UPDATE AXES
    # ======================================================
    max_y = df_filtered[sound_col].max() if not df_filtered.empty else 100
    min_y = df_filtered[sound_col].min() if not df_filtered.empty else 0
    buffer = (max_y - min_y) * 0.15 if (max_y - min_y) > 0 else 10

    fig.update_yaxes(
        range=[min_y - buffer, max_y + buffer],
        title_text="Sound RMS (dB)",
        tickformat=".0f",
        gridcolor="#E0E0E0",
        showgrid=True,
        showline=True,
    )

    # Lấy timestamps thực tế từ dữ liệu
    if not df_filtered.empty:
        unique_timestamps = sorted(df_filtered['timestamp'].unique())
        
        # Giảm số ticks nếu quá nhiều
        if len(unique_timestamps) > 20:
            n = len(unique_timestamps) // 15
            tick_timestamps = unique_timestamps[::n]
        else:
            tick_timestamps = unique_timestamps
    else:
        tick_timestamps = []

    fig.update_xaxes(
        title_text="Time",
        type='date',
        tickvals=tick_timestamps,
        ticktext=[ts.strftime("%d-%b %H:%M") for ts in tick_timestamps],
        showgrid=True,
        showline=True,
        tickangle=-45,
        tickfont=dict(size=9, color="black"),
        linecolor="black",
    )

    fig.update_layout(
        title=f"Sound RMS - {start_date} to {end_date}",
        xaxis_title="Time",
        yaxis_title="Sound RMS (dB)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#003366", size=11),
        hovermode="x unified",
        margin=dict(l=50, r=20, t=100, b=80),
        legend=dict(
            x=0, 
            y=1.08, 
            bgcolor="rgba(255, 255, 255, 0.9)",
            bordercolor="#E0E0E0",
            borderwidth=1,
            orientation="h",
            yanchor="bottom",
            xanchor="left"
        ),
        clickmode='event+select',
        height=600
    )
    
    print(f"🐞 Figure created with {len(fig.data)} traces")
    
    return start_date, end_date, fig, df_filtered.to_dict('records'), f"🔊 SOUND RMS"


# Callback 3: Cập nhật legend visibility khi click vào legend
@dash.callback(
    Output("sound-rms-legend-visibility", "data"),
    Input("sound-rms-chart-output", "clickData"),
    State("sound-rms-chart-output", "figure"),
    State("sound-rms-legend-visibility", "data"),
    prevent_initial_call=True
)
def toggle_sound_rms_legend_visibility(click_data, figure, current_visibility):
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
    Output("download-sound-rms-csv", "data"),
    Input("btn-download-sound-rms-csv", "n_clicks"),
    State("sound-rms-filtered-data-store", "data"),
    prevent_initial_call=True,
)
def download_sound_rms_csv(n_clicks, filtered_data):
    if filtered_data is None:
        return no_update
    df = pd.DataFrame(filtered_data)
    return dcc.send_data_frame(df.to_csv, "sound_rms_data_filtered.csv", index=False)