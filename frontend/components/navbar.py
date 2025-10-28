import dash_bootstrap_components as dbc
from dash import html, dcc
from dash_iconify import DashIconify

def get_navbar():
    return dbc.Navbar(
        dbc.Container([
            # ======= BÊN TRÁI =======
            dbc.Row([
                # Tên thiết bị
                dbc.Col(
                    html.H5("Blower H-1781", className="text-white fw-bold m-0"),
                    width="auto", className="me-3"
                ),

                # Ô tên công ty
                dbc.Col(
                    dbc.Input(
                        placeholder="PVGas Vietnam",
                        type="text",
                        className="company-input"
                    ),
                    width="auto", className="me-3"
                ),

                # Dropdown chọn ngôn ngữ
                dbc.Col(
                    dcc.Dropdown(
                        id="lang-select",
                        options=[
                            {"label": "🇻🇳 Tiếng Việt", "value": "vi"},
                            {"label": "🇬🇧 English", "value": "en"},
                        ],
                        value="vi",
                        clearable=False,
                        className="lang-dropdown"
                    ),
                    width="auto"
                ),
            ], align="center", className="me-3"),

            # ======= BÊN PHẢI =======
            dbc.Row([
                # Icon cảnh báo
                dbc.Col(html.Div(
                    DashIconify(icon="mdi:alert-outline", width=24, color="#FFA500"),
                    className="navbar-icon"
                ), width="auto"),

                # Icon trợ giúp
                dbc.Col(html.Div(
                    DashIconify(icon="mdi:help-circle-outline", width=24, color="#E0E6ED"),
                    className="navbar-icon"
                ), width="auto"),

                # Avatar + Dropdown
                dbc.Col(
                    dbc.DropdownMenu(
                        children=[
                            dbc.DropdownMenuItem("👤 Thông tin người dùng", href="/user-info"),
                            dbc.DropdownMenuItem(divider=True),
                            dbc.DropdownMenuItem("🚪 Đăng xuất", href="/logout", className="text-danger"),
                        ],
                        label=html.Img(
                            src="https://i.imgur.com/7XqZ2kU.png",  # avatar mẫu
                            height="35px", className="rounded-circle"
                        ),
                        direction="down",
                        align_end=True,
                        menu_variant="dark",
                        className="avatar-dropdown"
                    ),
                    width="auto"
                ),
            ], align="center", className="g-2"),
        ], fluid=True),

        color="#0A1929", className="shadow-sm px-4 py-2 navbar-custom"
    )
