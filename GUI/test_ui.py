import sys
from PyQt6.QtWidgets import QApplication
from GUI.main_window import MainWindow

def test_interface():
    app = QApplication(sys.argv)
    
    # Initialize the main window
    # Note: If your MainWindow __init__ requires args, adjust here
    window = MainWindow()
    window.show()
    
    print("UI Test Started. Checking for .ui loading errors...")
    sys.exit(app.exec())

if __name__ == "__main__":
    test_interface()