import dash
from dash import dcc

# Đăng ký file này là trang chủ (path='/')
dash.register_page(__name__, path='/')

# Layout của trang này là một component dcc.Location.
# Khi trang "/" được tải, component này sẽ ngay lập tức
# cập nhật URL của trình duyệt thành "/health-summary".
# dash.page_container sẽ phát hiện sự thay đổi URL này và tải trang health-summary.
layout = dcc.Location(
    id='home-redirect', 
    pathname='/health-summary', 
    refresh=True  # Đặt là False để chuyển trang mượt mà (Client-side)
)