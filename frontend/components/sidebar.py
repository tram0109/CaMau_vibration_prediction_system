import dash_bootstrap_components as dbc
from dash import html, callback, Input, Output
from dash_iconify import DashIconify

def get_sidebar():
    sidebar = dbc.Col(
        [
            html.H5("EQUIPMENT", className="text-white fw-bold mb-3 text-center"),

            # ===== Health Summary =====
            sidebar_item("mdi:heart-pulse", "Health Summary", "/health-summary", "health-summary-btn"),

            # ===== Speed =====
            sidebar_item("mdi:speedometer", "Speed", "/speed", "speed-btn"),

            # ===== Vibration =====
            dbc.Accordion(
                [
                    dbc.AccordionItem(
                        [
                            sidebar_item("mdi:chart-bar", "RMS", "/vibration/rms", "rms-btn"),
                            sidebar_item("mdi:chart-line", "Peak", "/vibration/peak", "peak-btn"),
                            sidebar_item("mdi:chart-bell-curve", "Kurtosis", "/vibration/kurtosis", "kurtosis-btn"),
                            sidebar_item("mdi:chart-areaspline", "Overall RMS", "/vibration/overall-rms", "overall-rms-btn"),
                            sidebar_item("mdi:chart-histogram", "Amplitude", "/vibration/amplitude", "amplitude-btn"),
                            sidebar_item("mdi:waveform", "Spectrum", "/vibration/spectrum", "spectrum-btn"),
                            sidebar_item("mdi:water", "Waterfall", "/vibration/waterfall", "waterfall-btn"),
                            sidebar_item("mdi:sine-wave", "Waveform", "/vibration/waveform", "waveform-btn"),
                            sidebar_item("mdi:orbit", "Orbit", "/vibration/orbit", "orbit-btn"),
                        ],
                        title=html.Span([
                            DashIconify(icon="mdi:vibrate", width=20, color="#FFA500"),
                            html.Span(" Vibration", className="ms-2 fw-semibold text-white")
                        ]),
                    ),
                ],
                start_collapsed=True,
                className="sidebar-accordion mb-2",
            ),

            # ===== Sound =====
            dbc.Accordion(
                [
                    dbc.AccordionItem(
                        [
                            sidebar_item("mdi:chart-bar", "RMS", "/sound/rms", "sound-rms-btn"),
                            sidebar_item("mdi:chart-line", "Frequency Spectrum", "/sound/spectrum", "sound-spectrum-btn"),
                            sidebar_item("mdi:chart-bell-curve", "Waterfall", "/sound/waterfall", "sound-waterfall-btn"),
                            sidebar_item("mdi:chart-areaspline", "Time Waveform", "/sound/waveform", "sound-waveform-btn"),
                        ],
                        title=html.Span([
                            DashIconify(icon="mdi:volume-high", width=20, color="#FFA500"),
                            html.Span(" Sound", className="ms-2 fw-semibold text-white")
                        ]),
                    ),
                ],
                start_collapsed=True,
                className="sidebar-accordion mb-2",
            ),

            # ===== Flux =====
            sidebar_item("mdi:cube-outline", "Flux", "/flux", "flux-btn"),

            # ===== Temperature =====
            sidebar_item("mdi:thermometer", "Temperature", "/temperature", "temperature-btn"),

            # ===== Humidity =====
            sidebar_item("mdi:water-percent", "Humidity", "/humidity", "humidity-btn"),
        ],
        width=2,
        className="sidebar"
    )
    return sidebar


def sidebar_item(icon, label, link, btn_id):
    """Tạo item sidebar với ID để nhận biết trang active"""
    return dbc.Button(
        [
            DashIconify(icon=icon, width=18, color="#FFA500"),
            html.Span(f" {label}", className="ms-2 text-white fw-semibold")
        ],
        color="link",
        className="text-start w-100 sidebar-btn",
        href=link,
        id=btn_id,
    )


# ======================================
# 🔁 Callback highlight active button
# ======================================
@callback(
    Output("health-summary-btn", "className"),
    Output("speed-btn", "className"),
    Output("rms-btn", "className"),
    Output("peak-btn", "className"),
    Output("kurtosis-btn", "className"),
    Output("overall-rms-btn", "className"),
    Output("amplitude-btn", "className"),
    Output("spectrum-btn", "className"),
    Output("waterfall-btn", "className"),
    Output("waveform-btn", "className"),
    Output("orbit-btn", "className"),
    Output("sound-rms-btn", "className"),
    Output("sound-spectrum-btn", "className"),
    Output("sound-waterfall-btn", "className"),
    Output("sound-waveform-btn", "className"),
    Output("flux-btn", "className"),
    Output("temperature-btn", "className"),
    Output("humidity-btn", "className"),
    Input("url", "pathname"),
)
def update_sidebar_active(pathname):
    """Update className của button dựa trên URL hiện tại"""
    
    # Định nghĩa URL cho mỗi button
    button_paths = {
        "health-summary-btn": "/health-summary",
        "speed-btn": "/speed",
        "rms-btn": "/vibration/rms",
        "peak-btn": "/vibration/peak",
        "kurtosis-btn": "/vibration/kurtosis",
        "overall-rms-btn": "/vibration/overall-rms",
        "amplitude-btn": "/vibration/amplitude",
        "spectrum-btn": "/vibration/spectrum",
        "waterfall-btn": "/vibration/waterfall",
        "waveform-btn": "/vibration/waveform",
        "orbit-btn": "/vibration/orbit",
        "sound-rms-btn": "/sound/rms",
        "sound-spectrum-btn": "/sound/spectrum",
        "sound-waterfall-btn": "/sound/waterfall",
        "sound-waveform-btn": "/sound/waveform",
        "flux-btn": "/flux",
        "temperature-btn": "/temperature",
        "humidity-btn": "/humidity",
    }
    
    # Tạo list className cho tất cả buttons
    classes = []
    for btn_id, btn_path in button_paths.items():
        if pathname == btn_path:
            classes.append("text-start w-100 sidebar-btn sidebar-btn-active")
        else:
            classes.append("text-start w-100 sidebar-btn")
    
    return tuple(classes)