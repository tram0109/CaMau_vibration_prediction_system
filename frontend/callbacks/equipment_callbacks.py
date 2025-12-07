
# ======================== frontend/callbacks/equipment_callbacks.py ========================
# Callbacks để xử lý Equipment/Component loading từ Database

from dash import callback, Input, Output, State, ALL
from backend.database.query import DatabaseQuery

def register_equipment_callbacks(app):
    """Đăng ký callbacks cho Equipment/Component"""
    
    # ======================================================
    # 1️⃣ CALLBACK: Load Equipment list khi app khởi động
    # ======================================================
    @callback(
        Output("equipment-options-store", "data"),
        Input("app-init-trigger", "data"),
        prevent_initial_call=False
    )
    def load_equipment_options(trigger):
        """Load danh sách equipment từ database"""
        try:
            equipments = DatabaseQuery.get_equipment_list()
            
            # Convert to dropdown format
            options = [
                {"label": eq["name"], "value": eq["id"]}
                for eq in equipments
            ]
            
            # Get default equipment
            default_selection = DatabaseQuery.get_default()
            default_value = default_selection["equipment"]["id"] if default_selection["equipment"] else None
            
            return {
                "options": options,
                "default": default_value,
                "count": len(options)
            }
        except Exception as e:
            print(f"❌ Error loading equipment: {e}")
            return {"options": [], "default": None, "count": 0}
    
    
    # ======================================================
    # 2️⃣ CALLBACK: Update Equipment dropdown
    # ======================================================
    @callback(
        Output({"type": "equipment-select", "index": ALL}, "options"),
        Output({"type": "equipment-select", "index": ALL}, "value"),
        Input("equipment-options-store", "data"),
        prevent_initial_call=False
    )
    def update_equipment_dropdowns(options_data):
        """Cập nhật tất cả equipment dropdowns"""
        if not options_data or not options_data.get("options"):
            return [], None
        
        options = options_data["options"]
        default_value = options_data.get("default") or (options[0]["value"] if options else None)
        
        return [options], [default_value]
    
    
    # ======================================================
    # 3️⃣ CALLBACK: Load Components khi Equipment thay đổi
    # ======================================================
    @callback(
        Output("component-options-store", "data"),
        Input({"type": "equipment-select", "index": ALL}, "value"),
        prevent_initial_call=False
    )
    def load_component_options(equipment_values):
        """Load components từ database dựa trên equipment được chọn"""
        if not equipment_values or not equipment_values[-1]:
            return {"options": [], "equipment_id": None}
        
        try:
            equipment_id = equipment_values[-1]
            components = DatabaseQuery.get_components(equipment_id)
            
            # Convert to dropdown format
            options = [
                {"label": comp["name"], "value": comp["id"]}
                for comp in components
            ]
            
            return {
                "options": options,
                "equipment_id": equipment_id,
                "default": options[0]["value"] if options else None,
                "count": len(options)
            }
        except Exception as e:
            print(f"❌ Error loading components: {e}")
            return {"options": [], "equipment_id": None}
    
    
    # ======================================================
    # 4️⃣ CALLBACK: Update Component dropdown
    # ======================================================
    @callback(
        Output({"type": "component-select", "index": ALL}, "options"),
        Output({"type": "component-select", "index": ALL}, "value"),
        Input("component-options-store", "data"),
        prevent_initial_call=False
    )
    def update_component_dropdowns(options_data):
        """Cập nhật tất cả component dropdowns"""
        if not options_data or not options_data.get("options"):
            return [], None
        
        options = options_data["options"]
        default_value = options_data.get("default") or (options[0]["value"] if options else None)
        
        return [options], [default_value]
    
    
    # ======================================================
    # 5️⃣ CALLBACK: Update Global Selection Store
    # ======================================================
    @callback(
        Output("global-selection-store", "data"),
        [
            Input({"type": "equipment-select", "index": ALL}, "value"),
            Input({"type": "component-select", "index": ALL}, "value")
        ],
        prevent_initial_call=False
    )
    def update_global_selection(equipment_values, component_values):
        """Cập nhật global selection store khi dropdown thay đổi"""
        try:
            equipment_id = equipment_values[-1] if equipment_values and equipment_values[-1] else None
            component_id = component_values[-1] if component_values and component_values[-1] else None
            
            equipment_name = ""
            component_name = ""
            
            if equipment_id:
                equipment = DatabaseQuery.get_equipment(equipment_id)
                equipment_name = equipment["name"] if equipment else ""
            
            if component_id:
                component = DatabaseQuery.get_component(component_id)
                component_name = component["name"] if component else ""
            
            return {
                "equipment_id": equipment_id,
                "equipment_name": equipment_name,
                "component_id": component_id,
                "component_name": component_name
            }
        except Exception as e:
            print(f"❌ Error updating global selection: {e}")
            return {
                "equipment_id": None,
                "equipment_name": "",
                "component_id": None,
                "component_name": ""
            }
