from PyQt5.QtCore import QUrl, Qt
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QLabel, QFrame
)

try:
    from PyQt5.QtWebEngineWidgets import QWebEngineView
    WEBENGINE_AVAILABLE = True
except Exception:
    QWebEngineView = None
    WEBENGINE_AVAILABLE = False


class BrowserWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(10)

        # Navigation bar
        nav_card = QFrame()
        nav_card.setStyleSheet("""
            QFrame {
                background: #F8F8FC;
                border: 1px solid #ECECF2;
                border-radius: 10px;
            }
        """)
        nav = QHBoxLayout(nav_card)
        nav.setContentsMargins(10, 8, 10, 8)
        nav.setSpacing(8)

        btn_style = """
            QPushButton {
                background: #FFFFFF;
                border: 1px solid #DCDDE5;
                border-radius: 8px;
                padding: 6px 10px;
                color: #374151;
                font-weight: 500;
            }
            QPushButton:hover {
                background: #F5F3FF;
                border: 1px solid #C4B5FD;
                color: #6D28D9;
            }
        """
        primary_btn = """
            QPushButton {
                background: #7C3AED;
                border: none;
                border-radius: 8px;
                padding: 7px 14px;
                color: white;
                font-weight: bold;
            }
            QPushButton:hover { background: #6D28D9; }
        """

        self.back_btn = QPushButton("◀")
        self.back_btn.setFixedWidth(40)
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.setStyleSheet(btn_style)
        self.back_btn.clicked.connect(self.go_back)

        self.forward_btn = QPushButton("▶")
        self.forward_btn.setFixedWidth(40)
        self.forward_btn.setCursor(Qt.PointingHandCursor)
        self.forward_btn.setStyleSheet(btn_style)
        self.forward_btn.clicked.connect(self.go_forward)

        self.reload_btn = QPushButton("⟳")
        self.reload_btn.setFixedWidth(40)
        self.reload_btn.setCursor(Qt.PointingHandCursor)
        self.reload_btn.setStyleSheet(btn_style)
        self.reload_btn.clicked.connect(self.reload_page)

        self.home_btn = QPushButton("اینستاگرام")
        self.home_btn.setCursor(Qt.PointingHandCursor)
        self.home_btn.setStyleSheet(primary_btn)
        self.home_btn.clicked.connect(self.go_home)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("آدرس صفحه...")
        self.url_bar.setStyleSheet("""
            QLineEdit {
                background: #FFFFFF;
                border: 1px solid #DCDDE5;
                border-radius: 8px;
                padding: 8px 12px;
                color: #374151;
            }
            QLineEdit:focus {
                border: 1px solid #A78BFA;
            }
        """)
        self.url_bar.returnPressed.connect(self.load_url_from_bar)

        self.go_btn = QPushButton("برو")
        self.go_btn.setFixedWidth(60)
        self.go_btn.setCursor(Qt.PointingHandCursor)
        self.go_btn.setStyleSheet(btn_style)
        self.go_btn.clicked.connect(self.load_url_from_bar)

        nav.addWidget(self.back_btn)
        nav.addWidget(self.forward_btn)
        nav.addWidget(self.reload_btn)
        nav.addWidget(self.home_btn)
        nav.addWidget(self.url_bar, 1)
        nav.addWidget(self.go_btn)

        layout.addWidget(nav_card)

        if WEBENGINE_AVAILABLE:
            self.view = QWebEngineView()
            self.view.setStyleSheet("border: 1px solid #E8E8EF; border-radius: 10px; background: white;")
            self.view.setUrl(QUrl("https://www.instagram.com/"))
            self.view.urlChanged.connect(self._on_url_changed)
            self.view.loadFinished.connect(self._on_load_finished)
            layout.addWidget(self.view, 1)
        else:
            self.view = None
            msg = QLabel(
                "⚠️ ماژول QtWebEngine در دسترس نیست.\n\n"
                "لطفاً بسته PyQtWebEngine را نصب کنید:\n"
                "pip install PyQtWebEngine"
            )
            msg.setAlignment(Qt.AlignCenter)
            msg.setStyleSheet("color: #B91C1C; font-size: 14px; padding: 30px; background: #FEF2F2; border: 1px solid #FECACA; border-radius: 10px;")
            layout.addWidget(msg, 1)

        self.status_label = QLabel("آماده")
        self.status_label.setStyleSheet("color: #6B7280; padding: 4px 6px; font-size: 11px;")
        layout.addWidget(self.status_label)

    def _on_url_changed(self, url):
        self.url_bar.setText(url.toString())

    def _on_load_finished(self, ok):
        if ok:
            self.status_label.setText("صفحه بارگذاری شد.")
            self.status_label.setStyleSheet("color: #059669; padding: 4px 6px; font-size: 11px;")
        else:
            self.status_label.setText("بارگذاری صفحه ناموفق بود (یا هنوز در حال بارگذاری است).")
            self.status_label.setStyleSheet("color: #D97706; padding: 4px 6px; font-size: 11px;")

    def load_url_from_bar(self):
        if not self.view:
            return
        url = self.url_bar.text().strip()
        if not url:
            return
        if not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url
        self.view.setUrl(QUrl(url))

    def go_back(self):
        if self.view:
            self.view.back()

    def go_forward(self):
        if self.view:
            self.view.forward()

    def reload_page(self):
        if self.view:
            self.view.reload()

    def go_home(self):
        if self.view:
            self.view.setUrl(QUrl("https://www.instagram.com/"))

    def load_instagram_login(self):
        if self.view:
            self.view.setUrl(QUrl("https://www.instagram.com/accounts/login/"))
