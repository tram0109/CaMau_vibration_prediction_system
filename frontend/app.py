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
# import importlib, pkgutil  <-- Không cần nữa
from components import selection_card

from components.navbar import get_navbar
from components.sidebar import get_sidebar

# ======================================
# 🚀 Khởi tạo ứng dụng Dash
# ======================================

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css'],
    use_pages=True,  # <-- Thằng này đã tự động load thư mục 'pages'
    suppress_callback_exceptions=True
)

# ======================================
# 🧩 Tự động load tất cả các trang Dash trong thư mục pages
# ======================================

# XÓA BỎ HOÀN TOÀN KHỐI NÀY
# (Vì 'use_pages=True' đã tự động làm việc này)

# def register_all_pages(package_name="pages"):
#     package = importlib.import_module(package_name)
#     for loader, name, is_pkg in pkgutil.walk_packages(package.__path__, package.__name__ + "."):
#         importlib.import_module(name)
#
# register_all_pages("pages")
# print("\n📄 Các trang Dash đã load:")
# for path, page in dash.page_registry.items():
#     print(f" - {page['path']} => {page['module']}")
# print()

# ======================================
# 🖼️ Layout chính
# ======================================
app.layout = html.Div(
    [
        # Các Store toàn cục (Đã đúng vị trí)
        dcc.Store(id='selected-equipment-store', storage_type='session'),
        dcc.Store(id='selected-component-store', storage_type='session'),

        get_navbar(),
        dcc.Location(id='url', refresh=False),
        dbc.Row(
            [
                get_sidebar(),
                dbc.Col(
                    [
                        # SỬA 1: Sử dụng dash.page_container và bọc nó bằng dcc.Loading
                        dcc.Loading(
                            id="loading-content",
                            type="default",
                            children=dash.page_container  # Thay thế html.Div(id="page-content")
                        ),
                    ],
                    width=10
                ),
            ],
            className="g-0",
        ),
    ],
    style={"backgroundColor": "#FFFFFF", "minHeight": "100vh"},
)
selection_card.register_callbacks(app)

# ======================================
# 🏁 Chạy ứng dụng
# ======================================
if __name__ == "__main__":
    app.run(debug=True, port=8051)