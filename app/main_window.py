from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QPixmap
import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox,
    QPushButton, QFrame, QStackedWidget, QSizePolicy
)

from .browser_widget import BrowserWidget
from .dashboard import DashboardWidget
from .worker import AutomationWorker
from .paths import resource_path


class SidebarButton(QPushButton):
    def __init__(self, text, icon_text="", parent=None):
        super().__init__(parent)
        self.setText(f"  {icon_text}  {text}" if icon_text else text)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(44)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("پنل اینستاگرام افراز پلیمر")
        self.resize(1420, 900)
        self.setMinimumSize(1200, 760)
        # Window icon
        try:
            from PyQt5.QtGui import QIcon
            icon_path = resource_path("assets", "app_icon.ico")
            if not os.path.exists(icon_path):
                icon_path = resource_path("assets", "logo.png")
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
        except Exception:
            pass
        self._build_ui()
        self._apply_styles()
        self._switch_page(0)

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # --- Sidebar (right side visually in RTL) ---
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(260)
        side_layout = QVBoxLayout(self.sidebar)
        side_layout.setContentsMargins(16, 20, 16, 20)
        side_layout.setSpacing(10)

        brand_box = QFrame()
        brand_box.setObjectName("brandBox")
        brand_layout = QVBoxLayout(brand_box)
        brand_layout.setContentsMargins(14, 16, 14, 16)
        brand_layout.setSpacing(6)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setStyleSheet("background: white; border-radius: 14px; padding: 8px;")
        logo_label.setFixedSize(96, 96)
        logo_path = resource_path("assets", "logo.png")
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path)
            if not pix.isNull():
                logo_label.setPixmap(pix.scaled(76, 76, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            logo_label.setText("AP")
            logo_label.setStyleSheet("background: white; border-radius: 14px; color: #7C3AED; font-size: 28px; font-weight: bold;")

        logo_row = QHBoxLayout()
        logo_row.addStretch(1)
        logo_row.addWidget(logo_label)
        logo_row.addStretch(1)

        brand_title = QLabel("پنل اینستاگرام")
        brand_title.setObjectName("brandTitle")
        brand_title.setAlignment(Qt.AlignCenter)
        brand_sub = QLabel("افراز پلیمر")
        brand_sub.setObjectName("brandSub")
        brand_sub.setAlignment(Qt.AlignCenter)
        brand_layout.addLayout(logo_row)
        brand_layout.addWidget(brand_title)
        brand_layout.addWidget(brand_sub)
        side_layout.addWidget(brand_box)

        side_layout.addSpacing(10)

        nav_label = QLabel("منوی اصلی")
        nav_label.setObjectName("navLabel")
        side_layout.addWidget(nav_label)

        self.btn_dashboard = SidebarButton("داشبورد", "🏠")
        self.btn_browser = SidebarButton("مرورگر اینستاگرام", "🌐")
        self.btn_reports = SidebarButton("گزارش‌ها", "📊")
        self.btn_settings = SidebarButton("تنظیمات", "⚙️")

        self.nav_buttons = [self.btn_dashboard, self.btn_browser, self.btn_reports, self.btn_settings]
        for i, btn in enumerate(self.nav_buttons):
            btn.clicked.connect(lambda checked, idx=i: self._switch_page(idx))
            side_layout.addWidget(btn)

        side_layout.addStretch(1)

        version_box = QFrame()
        version_box.setObjectName("versionBox")
        version_layout = QVBoxLayout(version_box)
        version_layout.setContentsMargins(12, 12, 12, 12)
        version_layout.setSpacing(4)
        v1 = QLabel("Afraz Polymer")
        v1.setObjectName("versionTitle")
        v1.setAlignment(Qt.AlignCenter)
        v2 = QLabel("پنل اینستاگرام  •  v1.0")
        v2.setObjectName("versionSub")
        v2.setAlignment(Qt.AlignCenter)
        version_layout.addWidget(v1)
        version_layout.addWidget(v2)
        side_layout.addWidget(version_box)

        # --- Main content ---
        self.content_wrap = QFrame()
        self.content_wrap.setObjectName("contentWrap")
        content_layout = QVBoxLayout(self.content_wrap)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Top bar
        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar.setFixedHeight(72)
        topbar_layout = QHBoxLayout(topbar)
        topbar_layout.setContentsMargins(24, 10, 24, 10)
        topbar_layout.setSpacing(12)

        self.page_title = QLabel("داشبورد")
        self.page_title.setObjectName("pageTitle")
        self.page_subtitle = QLabel("نمای کلی وضعیت حساب، جستجو و ارسال کامنت")
        self.page_subtitle.setObjectName("pageSubtitle")

        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        title_box.addWidget(self.page_title)
        title_box.addWidget(self.page_subtitle)
        topbar_layout.addLayout(title_box)
        topbar_layout.addStretch(1)

        self.status_pill = QLabel("● آماده")
        self.status_pill.setObjectName("statusPill")
        self.status_pill.setAlignment(Qt.AlignCenter)
        self.status_pill.setMinimumWidth(120)

        # Small logo in top bar
        top_logo = QLabel()
        top_logo.setFixedSize(38, 38)
        top_logo.setAlignment(Qt.AlignCenter)
        top_logo.setStyleSheet("background: white; border: 1px solid #EAEAF0; border-radius: 10px; padding: 3px;")
        logo_path = resource_path("assets", "logo.png")
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path)
            if not pix.isNull():
                top_logo.setPixmap(pix.scaled(28, 28, Qt.KeepAspectRatio, Qt.SmoothTransformation))

        topbar_layout.addWidget(self.status_pill)
        topbar_layout.addWidget(top_logo)

        content_layout.addWidget(topbar)

        # Pages
        self.stack = QStackedWidget()
        self.stack.setObjectName("stack")
        content_layout.addWidget(self.stack, 1)

        # Browser tab (must be created first so worker can use it)
        self.browser_widget = BrowserWidget(self)

        # Worker
        browser_view = self.browser_widget.view
        self.worker = AutomationWorker(browser_view, self) if browser_view is not None else None

        # Dashboard
        if self.worker is None:
            placeholder = QWidget()
            v = QVBoxLayout(placeholder)
            err = QLabel("مرورگر داخلی در دسترس نیست. لطفاً PyQtWebEngine را نصب کنید.")
            err.setStyleSheet("color:#b00020; font-size:16px; padding:30px;")
            err.setAlignment(Qt.AlignCenter)
            v.addWidget(err)
            self.dashboard_widget = None
            self.dashboard_page = placeholder
            self.reports_page = QWidget()
            self.settings_page = QWidget()
        else:
            self.dashboard_widget = DashboardWidget(self.worker, self.browser_widget, self)
            self.dashboard_page = self.dashboard_widget.build_dashboard_page()
            self.reports_page = self.dashboard_widget.build_reports_page()
            self.settings_page = self.dashboard_widget.build_settings_page()

        self.browser_page = self._wrap_browser_page()

        self.stack.addWidget(self.dashboard_page)   # 0
        self.stack.addWidget(self.browser_page)     # 1
        self.stack.addWidget(self.reports_page)     # 2
        self.stack.addWidget(self.settings_page)    # 3

        # Connect worker status to top pill
        if self.worker:
            self.worker.status.connect(self._on_status_changed)
            self.worker.finished.connect(lambda: self._set_pill("متوقف شد", "#6B7280", "#F3F4F6"))

        # RTL layout: first added widget appears on the right.
        # We want sidebar on the right, content on the left.
        root.addWidget(self.sidebar, 0)
        root.addWidget(self.content_wrap, 1)

    def _wrap_browser_page(self):
        page = QWidget()
        page.setObjectName("page")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        info = QFrame()
        info.setObjectName("card")
        info_layout = QHBoxLayout(info)
        info_layout.setContentsMargins(16, 14, 16, 14)
        info_layout.setSpacing(10)
        icon = QLabel("🌐")
        icon.setStyleSheet("font-size:20px;")
        text = QLabel("مرورگر اینستاگرام: از این بخش وارد حساب شوید. قبل از شروع عملیات، لاگین باید انجام شده باشد.")
        text.setObjectName("mutedText")
        text.setWordWrap(True)
        info_layout.addWidget(icon)
        info_layout.addWidget(text, 1)
        layout.addWidget(info)

        browser_card = QFrame()
        browser_card.setObjectName("card")
        browser_layout = QVBoxLayout(browser_card)
        browser_layout.setContentsMargins(10, 10, 10, 10)
        browser_layout.addWidget(self.browser_widget)
        layout.addWidget(browser_card, 1)
        return page

    def _switch_page(self, index):
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)

        titles = {
            0: ("داشبورد", "نمای کلی وضعیت حساب، جستجو و ارسال کامنت"),
            1: ("مرورگر اینستاگرام", "ورود به حساب و مشاهده اجرای عملیات به‌صورت زنده"),
            2: ("گزارش‌ها", "مشاهده وضعیت ارسال کامنت‌ها و خروجی گزارش"),
            3: ("تنظیمات", "تنظیمات حساب و پارامترهای اجرای برنامه"),
        }
        t, s = titles.get(index, ("داشبورد", ""))
        self.page_title.setText(t)
        self.page_subtitle.setText(s)

    def _on_status_changed(self, text):
        # Map some statuses to colors
        t = (text or "").strip()
        if "خطا" in t or "ناموفق" in t:
            self._set_pill(t, "#DC2626", "#FEF2F2")
        elif "مکث" in t:
            self._set_pill(t, "#D97706", "#FFFBEB")
        elif "انتظار" in t or "در حال" in t:
            self._set_pill(t, "#7C3AED", "#F5F3FF")
        elif "متوقف" in t:
            self._set_pill(t, "#6B7280", "#F3F4F6")
        else:
            self._set_pill(t, "#059669", "#ECFDF5")

    def _set_pill(self, text, color, bg):
        self.status_pill.setText(f"● {text}")
        self.status_pill.setStyleSheet(
            f"background:{bg}; color:{color}; border:1px solid {color}33; "
            f"border-radius:16px; padding:8px 14px; font-weight:bold; font-size:12px;"
        )

    def _apply_styles(self):
        self.setStyleSheet("""
            QMainWindow { background: #F5F6FA; }
            QWidget { font-family: Tahoma, 'Segoe UI', Arial; font-size: 12px; color: #1F2937; }
            #central { background: #F5F6FA; }
            #sidebar {
                background: #FFFFFF;
                border-left: 1px solid #E8E8EF;
            }
            #brandBox {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #7C3AED, stop:1 #6D28D9);
                border-radius: 16px;
            }
            #brandTitle {
                color: white;
                font-size: 20px;
                font-weight: bold;
            }
            #brandSub {
                color: #E9D5FF;
                font-size: 11px;
            }
            #navLabel {
                color: #9CA3AF;
                font-size: 11px;
                padding: 4px 6px;
                font-weight: bold;
            }
            SidebarButton {
                background: transparent;
                border: none;
                border-radius: 10px;
                text-align: right;
                padding: 10px 14px;
                color: #4B5563;
                font-size: 13px;
                font-weight: 500;
            }
            SidebarButton:hover {
                background: #F5F3FF;
                color: #6D28D9;
            }
            SidebarButton:checked {
                background: #F3F0FF;
                color: #6D28D9;
                font-weight: bold;
                border: 1px solid #DDD6FE;
            }
            #versionBox {
                background: #F9FAFB;
                border: 1px solid #ECECF2;
                border-radius: 12px;
            }
            #versionTitle { color: #374151; font-weight: bold; font-size: 12px; }
            #versionSub { color: #9CA3AF; font-size: 10px; }

            #contentWrap { background: #F5F6FA; }
            #topbar {
                background: #FFFFFF;
                border-bottom: 1px solid #EAEAEE;
            }
            #pageTitle {
                font-size: 24px;
                font-weight: bold;
                color: #1F2937;
            }
            #pageSubtitle {
                font-size: 12px;
                color: #8B8FA3;
            }
            #statusPill {
                background: #ECFDF5;
                color: #059669;
                border: 1px solid #A7F3D0;
                border-radius: 16px;
                padding: 8px 14px;
                font-weight: bold;
                font-size: 12px;
            }

            #page { background: #F5F6FA; }
            #card {
                background: #FFFFFF;
                border: 1px solid #E9E9EF;
                border-radius: 14px;
            }
            #cardTitle {
                font-size: 15px;
                font-weight: bold;
                color: #1F2937;
            }
            #mutedText {
                color: #7B8191;
                font-size: 12px;
            }
            #fieldLabel {
                color: #374151;
                font-size: 12px;
                font-weight: 600;
            }
            QLineEdit, QSpinBox, QTimeEdit {
                background: #FCFCFD;
                border: 1px solid #DCDDE5;
                border-radius: 8px;
                padding: 8px 10px;
                min-height: 20px;
            }
            QLineEdit:focus, QSpinBox:focus, QTimeEdit:focus, QTextEdit:focus {
                border: 1px solid #A78BFA;
                background: #FFFFFF;
            }
            QTextEdit {
                background: #FCFCFD;
                border: 1px solid #DCDDE5;
                border-radius: 8px;
                padding: 8px;
            }
            QTableWidget {
                background: #FFFFFF;
                border: 1px solid #E8E8EF;
                border-radius: 10px;
                gridline-color: #F0F0F4;
                selection-background-color: #F3F0FF;
                selection-color: #1F2937;
            }
            QHeaderView::section {
                background: #F8F8FB;
                color: #6B7280;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #E8E8EF;
                font-weight: bold;
                font-size: 11px;
            }
            QCheckBox { spacing: 8px; color: #4B5563; }
            QCheckBox::indicator {
                width: 16px; height: 16px;
                border-radius: 4px;
                border: 1px solid #C4C7D0;
                background: #FFFFFF;
            }
            QCheckBox::indicator:checked {
                background: #7C3AED;
                border: 1px solid #7C3AED;
            }
            QScrollBar:vertical {
                background: transparent; width: 10px; margin: 4px;
            }
            QScrollBar::handle:vertical {
                background: #D6D9E2; border-radius: 5px; min-height: 30px;
            }
            QScrollBar::handle:vertical:hover { background: #A78BFA; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)

    def closeEvent(self, event):
        if self.worker and self.worker.is_running():
            res = QMessageBox.question(
                self,
                "خروج",
                "برنامه در حال اجراست. آیا می‌خواهید خارج شوید و عملیات متوقف شود؟",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if res != QMessageBox.Yes:
                event.ignore()
                return
            self.worker.stop()
        event.accept()
