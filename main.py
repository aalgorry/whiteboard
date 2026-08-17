import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from core.main_window import MainWindow

def get_icon_path():
    """Resolve icon path for both dev and PyInstaller (--onedir) contexts."""
    if getattr(sys, 'frozen', False):
        # Running as PyInstaller bundle
        base = sys._MEIPASS
    else:
        # Running from source
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, 'assets', 'icons', 'whiteboard.png')

def main():
    app = QApplication(sys.argv)
    
    # Modern style for Ubuntu/Linux
    app.setStyle("Fusion")
    
    # Set application icon (taskbar + window)
    icon_path = get_icon_path()
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
