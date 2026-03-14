import os
from PyQt6 import uic

def load_ui_file(widget, ui_name):
    """
    Dynamically loads a .ui file onto a QWidget.
    """
    # Navigates from GUI/utils/ui_loader.py up to GUI/ui/name.ui
    base_path = os.path.dirname(os.path.dirname(__file__))
    ui_path = os.path.join(base_path, "ui", ui_name)
    
    if not os.path.exists(ui_path):
        print(f"Error: Could not find UI file at {ui_path}")
        return False
        
    uic.loadUi(ui_path, widget)
    return True