import os
import sys

# Some Windows 7 environments need this for WebEngine
os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu-sandbox")

# Must be set before QApplication is created
from PyQt5.QtCore import Qt, QCoreApplication

# Enable sharing OpenGL contexts (required for QtWebEngine)
QCoreApplication.setAttribute(Qt.AA_ShareOpenGLContexts, True)

# Optional: software OpenGL can help on some Windows 7 machines.
# Set environment variable IG_DASHBOARD_SOFTWARE_GL=1 to force it.
if os.environ.get("IG_DASHBOARD_SOFTWARE_GL", "").strip() == "1":
    QCoreApplication.setAttribute(Qt.AA_UseSoftwareOpenGL, True)

# High DPI (safe on Qt5)
try:
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
except Exception:
    pass

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont

from app.main_window import MainWindow


def main():

    app = QApplication(sys.argv)
    app.setApplicationName("پنل اینستاگرام افراز پلیمر")
    app.setLayoutDirection(Qt.RightToLeft)

    # Set window icon if available
    try:
        from PyQt5.QtGui import QIcon
        from app.paths import resource_path
        icon_path = resource_path("assets", "app_icon.ico")
        if not os.path.exists(icon_path):
            icon_path = resource_path("assets", "logo.png")
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
    except Exception:
        pass

    # Default font (supports Persian)
    font = QFont()
    font.setFamily("Tahoma")
    font.setPointSize(10)
    app.setFont(font)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
