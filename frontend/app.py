import sys
import os

# ======================================
# 🧭 Thêm đường dẫn đến thư mục gốc dự án
# ======================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

print(f"✅ BASE_DIR added to sys.path: {BASE_DIR}")

# ======================================
# 📦 Import Dash và các thành phần cần thiết
# ======================================
import dash
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc
import importlib, pkgutil

from components.navbar import get_navbar
from components.sidebar import get_sidebar

# ======================================
# 🚀 Khởi tạo ứng dụng Dash
# ======================================
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    use_pages=True,
    suppress_callback_exceptions=True
)

# ======================================
# 🧩 Tự động load tất cả các trang Dash trong thư mục pages
# ======================================
def register_all_pages(package_name="pages"):
    package = importlib.import_module(package_name)
    for loader, name, is_pkg in pkgutil.walk_packages(package.__path__, package.__name__ + "."):
        importlib.import_module(name)

register_all_pages("pages")

print("\n📄 Các trang Dash đã load:")
for path, page in dash.page_registry.items():
    print(f" - {page['path']} => {page['module']}")
print()

# ======================================
# 🖼️ Layout chính
# ======================================
app.layout = html.Div(
    [
        get_navbar(),
        dcc.Location(id='url', refresh=False),
        dbc.Row(
            [
                get_sidebar(),
                dbc.Col(
                    [
                        html.Div(id="page-content"),
                        dcc.Loading(id="loading-content", type="default"),
                    ],
                    width=10
                ),
            ],
            className="g-0",
        ),
    ],
    style={"backgroundColor": "#FFFFFF", "minHeight": "100vh"},
)

# ======================================
# 🔁 Callback chuyển trang
# ======================================
@app.callback(
    Output("url", "pathname"),
    Input("url", "pathname"),
    prevent_initial_call=False,
)
def redirect_to_health_summary(pathname):
    # Nếu truy cập "/", tự động chuyển sang "/health-summary"
    if pathname == "/":
        return "/health-summary"
    return pathname


@app.callback(
    Output("page-content", "children"),
    Input("url", "pathname")
)
def display_page(pathname):
    # Nếu trang tồn tại, hiển thị
    if pathname in [p["path"] for p in dash.page_registry.values()]:
        for page in dash.page_registry.values():
            if page["path"] == pathname:
                return page["layout"]
    
    # Mặc định: nếu không tìm thấy, hiển thị health_summary
    for page in dash.page_registry.values():
        if "health_summary" in page["module"].lower() or page["path"] == "/health-summary":
            # return page["layout"]
            html.Div("❌ Trang không tồn tại", className="p-4 text-danger fw-bold")
    
    # Trang không tồn tại
    return html.Div("❌ Trang không tồn tại", className="p-4 text-danger fw-bold")

# ======================================
# 🏁 Chạy ứng dụng
# ======================================
if __name__ == "__main__":
    app.run(debug=True, port=8050)
