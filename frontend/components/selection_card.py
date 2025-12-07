import dash
from dash import dcc, html, Input, Output, State, no_update, callback_context
import dash_bootstrap_components as dbc
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))
from backend.database.query import (
    get_all_equipment, 
    get_components_by_equipment, 
    get_default_selection
)

def create_layout(show_component_dropdown: bool = True):
    """
    Trả về layout Card Lựa chọn.
    Nếu show_component_dropdown=False, nó sẽ ẩn dropdown component.
    """
    component_col_style = {} if show_component_dropdown else {"display": "none"}
    
    return dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("Select Equipment", className="fw-bold mb-2"),
                    dcc.Dropdown(
                        id="global-equipment-dropdown",
                        placeholder="Choose equipment..."
                    )
                ], width=4),
                dbc.Col([
                    html.Label("Select Component", className="fw-bold mb-2"),
                    dcc.Dropdown(
                        id="global-component-dropdown",
                        placeholder="Choose component...",
                        disabled=True 
                    )
                ], width=4, style=component_col_style) 
            ], className="g-3")
        ], className="p-3")
    ], className="card-shadow mb-3", style={"backgroundColor": "#F8FAFD", "borderRadius": "10px"})


def register_callbacks(app):
    
    # Callback 1: Tải options equipment
    @app.callback(
        Output('global-equipment-dropdown', 'options'),
        Input('global-equipment-dropdown', 'id'),
    )
    def load_equipment_options(_):
        try:
            equipment_list = get_all_equipment()
            print(f" Loaded equipment: {equipment_list}")
            options = [{"label": eq["name"], "value": eq["id"]} for eq in equipment_list]
            print(f"Equipment options: {options}")
            return options
        except Exception as e:
            print(f"❌ Error loading equipment: {e}")
            return []



    # Callback 3: Khởi tạo giá trị equipment sau khi options được tải
    @app.callback(
        Output('global-equipment-dropdown', 'value'),
        Input('global-equipment-dropdown', 'options'),
        State('global-equipment-dropdown', 'value'),
        prevent_initial_call=False
    )
    def initialize_equipment_value(options, current_value):
        print(f"initialize_equipment_value - options: {options}, current_value: {current_value}")
        
        # Nếu dropdown đã có value rồi, không cần khởi tạo
        if current_value:
            print(f"Value already set: {current_value}")
            return no_update
        
        # Nếu options rỗng, không làm gì
        if not options:
            print("No options available")
            return no_update
        
        # Lấy giá trị mặc định từ database
        try:
            default = get_default_selection()
            if default and default.get("equipment"):
                eq_id = default["equipment"]["id"]
                print(f" Setting equipment to default from DB: {eq_id}")
                return eq_id
        except Exception as e:
            print(f" Error getting default selection: {e}")
        
        # Fallback: Lấy giá trị đầu tiên từ options nếu không có default
        if options and len(options) > 0:
            first_value = options[0]["value"]
            print(f"Fallback: Setting equipment to first option: {first_value}")
            return first_value
        
        return no_update

    # Callback 4: Cập nhật component options khi equipment thay đổi
    @app.callback(
        Output('global-component-dropdown', 'options'),
        Output('global-component-dropdown', 'value'),
        Output('global-component-dropdown', 'disabled'),
        Input('global-equipment-dropdown', 'value'),
        prevent_initial_call=False
    )
    def update_component_options_new(equipment_id):
        print(f" update_component_options - equipment_id: {equipment_id}")
        if not equipment_id:
            print("⚠️ No equipment selected")
            return [], None, True 
        
        components = get_components_by_equipment(equipment_id)
        options = [{"label": c["name"], "value": c["id"]} for c in components]
        print(f" Component options: {options}")
        
        # Lấy component mặc định từ database
        first_component_value = None
        try:
            default = get_default_selection()
            if default and default.get("component"):
                first_component_value = default["component"]["id"]
                print(f"Setting component to default from DB: {first_component_value}")
            else:
                # Fallback: Lấy component đầu tiên
                first_component_value = options[0]["value"] if options else None
                print(f" Fallback: Setting first component as default: {first_component_value}")
        except Exception as e:
            print(f"⚠️ Error getting default component: {e}")
            # Fallback: Lấy component đầu tiên
            first_component_value = options[0]["value"] if options else None
            print(f"Fallback: Setting first component as default: {first_component_value}")
        
        return options, first_component_value, False

    # Callback 5: Cập nhật Store equipment từ UI
    @app.callback(
        Output('selected-equipment-store', 'data'),
        Input('global-equipment-dropdown', 'value'),
        prevent_initial_call=False
    )
    def update_equipment_store(eq_id):
        print(f"update_equipment_store - eq_id: {eq_id}")
        if eq_id:
            print(f" Equipment store updated: {eq_id}")
            return eq_id
        return no_update

    # Callback 6: Cập nhật Store component từ UI
    @app.callback(
        Output('selected-component-store', 'data'),
        Input('global-component-dropdown', 'value'),
        prevent_initial_call=False
    )
    def update_component_store(comp_id):
        print(f"update_component_store - comp_id: {comp_id}")
        if comp_id:
            print(f"Component store updated: {comp_id}")
            return comp_id
        return no_update