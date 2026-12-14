import os
import json
from datetime import datetime

from PyQt5.QtCore import Qt, QTime
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QTextEdit, QSpinBox, QFrame, QTableWidget, QTableWidgetItem,
    QMessageBox, QHeaderView, QSizePolicy, QCheckBox, QTimeEdit, QProgressBar,
    QScrollArea
)

from .storage import load_config, save_config, get_report_path, get_app_dir
from .report import ensure_report_file


class StatCard(QFrame):
    def __init__(self, title, value="0", color="#7C3AED", bg="#F5F3FF", icon="●", parent=None):
        super().__init__(parent)
        self.setObjectName("statCard")
        self._color = color
        self.setStyleSheet(f"""
            QFrame#statCard {{
                background: #FFFFFF;
                border: 1px solid #EAEAF0;
                border-radius: 14px;
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        text_box = QVBoxLayout()
        text_box.setSpacing(6)
        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet(f"font-size: 28px; font-weight: bold; color: {color};")
        self.value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("font-size: 12px; color: #7B8191;")
        self.title_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        text_box.addWidget(self.value_label)
        text_box.addWidget(self.title_label)

        self.icon_label = QLabel(icon)
        self.icon_label.setFixedSize(44, 44)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setStyleSheet(
            f"background:{bg}; color:{color}; border-radius:12px; font-size:18px; font-weight:bold;"
        )

        layout.addLayout(text_box, 1)
        layout.addWidget(self.icon_label, 0, Qt.AlignTop)

    def set_value(self, value):
        self.value_label.setText(str(value))


class DashboardWidget(QWidget):
    def __init__(self, worker, browser_widget, parent=None):
        super().__init__(parent)
        self.worker = worker
        self.browser_widget = browser_widget
        self._success_count = 0
        self._fail_count = 0
        self._total_found = 0
        self._build_ui()
        self._connect_signals()
        self._load_settings_to_ui()
        ensure_report_file()

    # ---------- UI BUILD ----------
    def _build_ui(self):
        # We build reusable widgets here; pages are assembled in build_*_page()
        self._build_stat_cards()
        self._build_account_card()
        self._build_action_card()
        self._build_log_card()
        self._build_report_table_card()
        self._build_settings_card()

    def _build_stat_cards(self):
        self.card_total = StatCard("کل هدف", "0", "#7C3AED", "#F5F3FF", "◎")
        self.card_success = StatCard("ارسال موفق", "0", "#16A34A", "#ECFDF5", "✓")
        self.card_failed = StatCard("ناموفق", "0", "#DC2626", "#FEF2F2", "✕")
        self.card_remaining = StatCard("باقی‌مانده", "0", "#D97706", "#FFFBEB", "◷")
        self.card_found = StatCard("لینک پیدا شده", "0", "#2563EB", "#EFF6FF", "⌕")

    def _make_card(self, title="", subtitle=""):
        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        if title:
            header = QHBoxLayout()
            header.setSpacing(8)
            title_box = QVBoxLayout()
            title_box.setSpacing(2)
            t = QLabel(title)
            t.setObjectName("cardTitle")
            title_box.addWidget(t)
            if subtitle:
                s = QLabel(subtitle)
                s.setObjectName("mutedText")
                s.setWordWrap(True)
                title_box.addWidget(s)
            header.addLayout(title_box, 1)
            layout.addLayout(header)
            # store refs for external access
            card._title_label = t
            card._header_layout = header
            card._subtitle_label = subtitle
        card._layout = layout
        return card

    def _build_account_card(self):
        self.account_card = self._make_card("حساب اینستاگرام", "اطلاعات ورود برای ذخیره محلی و پر کردن فرم لاگین")

        form = QVBoxLayout()
        form.setSpacing(8)

        lbl_user = QLabel("نام کاربری")
        lbl_user.setObjectName("fieldLabel")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("مثلاً: my_username")
        self.username_input.setMinimumHeight(40)

        lbl_pass = QLabel("رمز عبور")
        lbl_pass.setObjectName("fieldLabel")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("رمز عبور اینستاگرام")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(40)

        self.show_password_cb = QCheckBox("نمایش رمز عبور")
        self.show_password_cb.toggled.connect(self._toggle_password)

        form.addWidget(lbl_user)
        form.addWidget(self.username_input)
        form.addSpacing(4)
        form.addWidget(lbl_pass)
        form.addWidget(self.password_input)
        form.addWidget(self.show_password_cb)

        self.save_creds_btn = QPushButton("ذخیره تنظیمات")
        self.save_creds_btn.setCursor(Qt.PointingHandCursor)
        self.save_creds_btn.setMinimumHeight(40)
        self.save_creds_btn.setStyleSheet(self._btn_style("#7C3AED", "#6D28D9", white=True))
        self.save_creds_btn.clicked.connect(self.save_settings)

        self.open_login_btn = QPushButton("باز کردن صفحه لاگین")
        self.open_login_btn.setCursor(Qt.PointingHandCursor)
        self.open_login_btn.setMinimumHeight(40)
        self.open_login_btn.setStyleSheet(self._btn_style("#FFFFFF", "#F5F3FF", white=False, border="#DDD6FE", text="#6D28D9"))
        self.open_login_btn.clicked.connect(self.open_instagram_login)

        self.fill_login_btn = QPushButton("پر کردن فرم لاگین")
        self.fill_login_btn.setCursor(Qt.PointingHandCursor)
        self.fill_login_btn.setMinimumHeight(40)
        self.fill_login_btn.setStyleSheet(self._btn_style("#FFFFFF", "#F5F3FF", white=False, border="#DDD6FE", text="#6D28D9"))
        self.fill_login_btn.clicked.connect(self.fill_login_form)

        btn_col = QVBoxLayout()
        btn_col.setSpacing(8)
        btn_col.addWidget(self.save_creds_btn)
        btn_col.addWidget(self.open_login_btn)
        btn_col.addWidget(self.fill_login_btn)

        note = QLabel("رمز عبور به‌صورت رمزگذاری سبک فقط روی همین سیستم ذخیره می‌شود. ورود دستی در تب مرورگر امن‌تر است.")
        note.setWordWrap(True)
        note.setStyleSheet("color:#8B7A4A; background:#FFFBEB; border:1px solid #FDE68A; border-radius:8px; padding:8px; font-size:11px;")

        self.account_card._layout.addLayout(form)
        self.account_card._layout.addSpacing(6)
        self.account_card._layout.addLayout(btn_col)
        self.account_card._layout.addWidget(note)

    def _build_action_card(self):
        self.action_card = self._make_card("جستجو و ارسال کامنت", "متن جستجو، متن کامنت و زمان‌بندی اجرا را تنظیم کنید")

        form = QVBoxLayout()
        form.setSpacing(8)

        # Search
        lbl_search = QLabel("متن جستجو / هشتگ / لینک")
        lbl_search.setObjectName("fieldLabel")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("مثلاً: کافه تهران  یا  #coffee  یا  لینک صفحه تگ")
        self.search_input.setMinimumHeight(40)

        # Comment
        lbl_comment = QLabel("متن کامنت")
        lbl_comment.setObjectName("fieldLabel")
        self.comment_input = QTextEdit()
        self.comment_input.setPlaceholderText("متن کامنتی که زیر پست‌ها گذاشته می‌شود...")
        self.comment_input.setMinimumHeight(110)
        self.comment_input.setMaximumHeight(150)

        form.addWidget(lbl_search)
        form.addWidget(self.search_input)
        form.addSpacing(6)
        form.addWidget(lbl_comment)
        form.addWidget(self.comment_input)

        # Settings area (2x2 grid) - redesigned to avoid overlap
        settings_frame = QFrame()
        settings_frame.setStyleSheet("QFrame { background:#FAFAFC; border:1px solid #ECECF2; border-radius:10px; }")
        settings_grid = QGridLayout(settings_frame)
        settings_grid.setContentsMargins(14, 14, 14, 14)
        settings_grid.setHorizontalSpacing(16)
        settings_grid.setVerticalSpacing(12)

        def make_setting_box(title, widget, extra_widget=None):
            box = QWidget()
            v = QVBoxLayout(box)
            v.setContentsMargins(0, 0, 0, 0)
            v.setSpacing(6)
            lbl = QLabel(title)
            lbl.setObjectName("fieldLabel")
            lbl.setMinimumHeight(20)
            lbl.setWordWrap(True)
            v.addWidget(lbl)
            if extra_widget is None:
                widget.setMinimumHeight(40)
                widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                v.addWidget(widget)
            else:
                row = QHBoxLayout()
                row.setSpacing(8)
                widget.setMinimumHeight(40)
                extra_widget.setMinimumHeight(40)
                widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                extra_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                row.addWidget(widget, 1)
                row.addWidget(extra_widget, 1)
                v.addLayout(row)
            return box

        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(5, 3600)
        self.interval_spin.setValue(60)
        self.interval_spin.setSuffix(" ثانیه")

        self.max_spin = QSpinBox()
        self.max_spin.setRange(1, 500)
        self.max_spin.setValue(20)
        self.max_spin.setSuffix(" عدد")

        self.delay_spin = QSpinBox()
        self.delay_spin.setRange(0, 86400)
        self.delay_spin.setValue(0)
        self.delay_spin.setSuffix(" ثانیه")

        settings_grid.addWidget(make_setting_box("فاصله بین کامنت‌ها", self.interval_spin), 0, 0)
        settings_grid.addWidget(make_setting_box("حداکثر تعداد کامنت", self.max_spin), 0, 1)
        settings_grid.addWidget(make_setting_box("تاخیر شروع", self.delay_spin), 1, 0)

        # Schedule box (4th cell)
        sched_box = QWidget()
        sched_v = QVBoxLayout(sched_box)
        sched_v.setContentsMargins(0, 0, 0, 0)
        sched_v.setSpacing(6)
        sched_lbl = QLabel("زمان شروع (اختیاری)")
        sched_lbl.setObjectName("fieldLabel")
        sched_lbl.setMinimumHeight(20)
        self.use_schedule_cb = QCheckBox("فعال‌سازی شروع در ساعت مشخص")
        self.use_schedule_cb.setMinimumHeight(20)
        self.use_schedule_cb.toggled.connect(self._toggle_schedule)
        self.schedule_time = QTimeEdit()
        self.schedule_time.setDisplayFormat("HH:mm")
        self.schedule_time.setTime(QTime.currentTime())
        self.schedule_time.setEnabled(False)
        self.schedule_time.setMinimumHeight(40)
        self.schedule_time.setMinimumWidth(140)
        self.schedule_time.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        sched_v.addWidget(sched_lbl)
        sched_v.addWidget(self.use_schedule_cb)
        sched_v.addWidget(self.schedule_time)
        settings_grid.addWidget(sched_box, 1, 1)

        settings_grid.setColumnStretch(0, 1)
        settings_grid.setColumnStretch(1, 1)

        sched_hint = QLabel("نکته: اگر «شروع در ساعت مشخص» فعال باشد، برنامه تا آن زمان صبر می‌کند (تاخیر شروع هم اضافه می‌شود).")
        sched_hint.setObjectName("mutedText")
        sched_hint.setWordWrap(True)
        sched_hint.setStyleSheet("color:#6B7280; font-size:11px; padding: 4px 2px;")

        # Progress
        progress_box = QFrame()
        progress_box.setStyleSheet("background:#F8F8FC; border:1px solid #ECECF3; border-radius:10px;")
        p_layout = QVBoxLayout(progress_box)
        p_layout.setContentsMargins(14, 12, 14, 12)
        p_layout.setSpacing(8)
        p_top = QHBoxLayout()
        self.progress_title = QLabel("پیشرفت اجرا")
        self.progress_title.setStyleSheet("font-weight:bold; color:#374151;")
        self.progress_label = QLabel("0 / 0")
        self.progress_label.setStyleSheet("color:#7C3AED; font-weight:bold;")
        p_top.addWidget(self.progress_title)
        p_top.addStretch(1)
        p_top.addWidget(self.progress_label)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(10)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: #E9E7F3;
                border: none;
                border-radius: 5px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #7C3AED, stop:1 #A78BFA);
                border-radius: 5px;
            }
        """)
        self.status_label = QLabel("وضعیت: آماده")
        self.status_label.setStyleSheet("color:#6B7280; font-size:11px;")
        p_layout.addLayout(p_top)
        p_layout.addWidget(self.progress_bar)
        p_layout.addWidget(self.status_label)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.start_btn = QPushButton("شروع عملیات")
        self.start_btn.setCursor(Qt.PointingHandCursor)
        self.start_btn.setMinimumHeight(44)
        self.start_btn.setMinimumWidth(130)
        self.start_btn.setStyleSheet(self._btn_style("#7C3AED", "#6D28D9", white=True, bold=True))
        self.start_btn.clicked.connect(self.start_automation)

        self.pause_btn = QPushButton("مکث")
        self.pause_btn.setCursor(Qt.PointingHandCursor)
        self.pause_btn.setMinimumHeight(44)
        self.pause_btn.setMinimumWidth(100)
        self.pause_btn.setStyleSheet(self._btn_style("#F59E0B", "#D97706", white=True, bold=True))
        self.pause_btn.clicked.connect(self.pause_automation)

        self.resume_btn = QPushButton("ادامه")
        self.resume_btn.setCursor(Qt.PointingHandCursor)
        self.resume_btn.setMinimumHeight(44)
        self.resume_btn.setMinimumWidth(100)
        self.resume_btn.setStyleSheet(self._btn_style("#10B981", "#059669", white=True, bold=True))
        self.resume_btn.clicked.connect(self.resume_automation)

        self.stop_btn = QPushButton("توقف")
        self.stop_btn.setCursor(Qt.PointingHandCursor)
        self.stop_btn.setMinimumHeight(44)
        self.stop_btn.setMinimumWidth(100)
        self.stop_btn.setStyleSheet(self._btn_style("#EF4444", "#DC2626", white=True, bold=True))
        self.stop_btn.clicked.connect(self.stop_automation)

        btn_row.addWidget(self.start_btn)
        btn_row.addWidget(self.pause_btn)
        btn_row.addWidget(self.resume_btn)
        btn_row.addWidget(self.stop_btn)
        btn_row.addStretch(1)

        self.action_card._layout.addLayout(form)
        self.action_card._layout.addSpacing(6)
        self.action_card._layout.addWidget(settings_frame)
        self.action_card._layout.addWidget(sched_hint)
        self.action_card._layout.addWidget(progress_box)
        self.action_card._layout.addLayout(btn_row)

    def _build_log_card(self):
        self.log_card = self._make_card("گزارش زنده عملیات", "آخرین رویدادهای اجرا در این بخش نمایش داده می‌شود")

        # action buttons in header
        header_actions = QHBoxLayout()
        header_actions.setSpacing(8)
        self.clear_log_btn = QPushButton("پاک کردن لاگ")
        self.clear_log_btn.setCursor(Qt.PointingHandCursor)
        self.clear_log_btn.setStyleSheet(self._btn_style("#FFFFFF", "#F9FAFB", white=False, border="#DCDDE5", text="#4B5563"))
        self.clear_log_btn.clicked.connect(self.clear_log)

        self.open_report_btn = QPushButton("باز کردن پوشه گزارش")
        self.open_report_btn.setCursor(Qt.PointingHandCursor)
        self.open_report_btn.setStyleSheet(self._btn_style("#FFFFFF", "#F5F3FF", white=False, border="#DDD6FE", text="#6D28D9"))
        self.open_report_btn.clicked.connect(self.open_report_folder)

        header_actions.addWidget(self.open_report_btn)
        header_actions.addWidget(self.clear_log_btn)
        header_actions.addStretch(1)
        # insert into card header area
        self.log_card._header_layout.addLayout(header_actions)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(180)
        self.log_text.setPlaceholderText("لاگ اجرای برنامه اینجا نمایش داده می‌شود...")
        self.log_text.setStyleSheet("""
            QTextEdit {
                background: #FBFBFD;
                border: 1px solid #ECECF2;
                border-radius: 10px;
                padding: 10px;
                font-family: Tahoma, 'Segoe UI';
                font-size: 11px;
                color: #374151;
            }
        """)
        self.log_card._layout.addWidget(self.log_text)

    def _build_report_table_card(self):
        self.report_card = self._make_card("گزارش ارسال کامنت‌ها", "نتیجه هر تلاش برای ارسال کامنت در این جدول ثبت می‌شود")

        header_actions = QHBoxLayout()
        header_actions.setSpacing(8)
        self.refresh_report_hint = QLabel("فایل گزارش: report.csv")
        self.refresh_report_hint.setObjectName("mutedText")
        self.open_report_btn2 = QPushButton("باز کردن پوشه گزارش")
        self.open_report_btn2.setCursor(Qt.PointingHandCursor)
        self.open_report_btn2.setStyleSheet(self._btn_style("#7C3AED", "#6D28D9", white=True))
        self.open_report_btn2.clicked.connect(self.open_report_folder)
        header_actions.addWidget(self.open_report_btn2)
        header_actions.addStretch(1)
        header_actions.addWidget(self.refresh_report_hint)
        self.report_card._header_layout.addLayout(header_actions)

        self.report_table = QTableWidget(0, 6)
        self.report_table.setHorizontalHeaderLabels(["زمان", "متن جستجو", "لینک پست", "کامنت", "وضعیت", "پیام"])
        header = self.report_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.Stretch)
        self.report_table.setAlternatingRowColors(True)
        self.report_table.setWordWrap(False)
        self.report_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.report_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.report_table.setMinimumHeight(420)
        self.report_table.verticalHeader().setVisible(False)
        self.report_table.setStyleSheet("""
            QTableWidget {
                background: #FFFFFF;
                alternate-background-color: #FAFAFC;
                border: 1px solid #EAEAEE;
                border-radius: 10px;
                gridline-color: #F1F1F5;
            }
        """)
        self.report_card._layout.addWidget(self.report_table)

    def _build_settings_card(self):
        self.settings_card = self._make_card("تنظیمات و اطلاعات", "مسیر فایل‌ها و راهنمای استفاده")

        info = QFrame()
        info.setStyleSheet("background:#F8F8FC; border:1px solid #ECECF3; border-radius:10px;")
        il = QVBoxLayout(info)
        il.setContentsMargins(16, 14, 16, 14)
        il.setSpacing(8)

        self.config_path_label = QLabel()
        self.config_path_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.config_path_label.setStyleSheet("color:#374151;")
        self.report_path_label = QLabel()
        self.report_path_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.report_path_label.setStyleSheet("color:#374151;")
        self._refresh_paths()

        il.addWidget(QLabel("<b>مسیر فایل تنظیمات:</b>"))
        il.addWidget(self.config_path_label)
        il.addWidget(QLabel("<b>مسیر فایل گزارش:</b>"))
        il.addWidget(self.report_path_label)

        tips = QLabel(
            "• قبل از شروع، از تب «مرورگر اینستاگرام» وارد حساب شوید.\n"
            "• فاصله بین کامنت‌ها را کم انتخاب نکنید (پیشنهاد: ۶۰ تا ۱۲۰ ثانیه).\n"
            "• در صورت نیاز به کپچا یا تایید دو مرحله‌ای، ورود را دستی انجام دهید.\n"
            "• اگر صفحه مرورگر در ویندوز 7 سیاه/سفید شد، در run.bat گزینه IG_DASHBOARD_SOFTWARE_GL=1 را فعال کنید."
        )
        tips.setWordWrap(True)
        tips.setStyleSheet("color:#4B5563; line-height:1.6; padding:6px;")

        warn = QLabel("⚠️ استفاده خودکار از کامنت‌گذاری ممکن است خلاف قوانین اینستاگرام باشد و باعث محدودیت حساب شود. مسئولیت استفاده با شماست.")
        warn.setWordWrap(True)
        warn.setStyleSheet("color:#92400E; background:#FFFBEB; border:1px solid #FDE68A; border-radius:8px; padding:10px;")

        self.settings_card._layout.addWidget(info)
        self.settings_card._layout.addWidget(tips)
        self.settings_card._layout.addWidget(warn)
        self.settings_card._layout.addStretch(1)

    # ---------- PAGE ASSEMBLY ----------
    def build_dashboard_page(self):
        page = QWidget()
        page.setObjectName("page")
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: #F5F6FA; border: none; }")

        content = QWidget()
        content.setObjectName("page")
        root = QVBoxLayout(content)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(16)

        # Stat cards row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(14)
        stats_row.addWidget(self.card_total)
        stats_row.addWidget(self.card_success)
        stats_row.addWidget(self.card_failed)
        stats_row.addWidget(self.card_remaining)
        stats_row.addWidget(self.card_found)
        root.addLayout(stats_row)

        # Action card full width (more space, prevents overlap)
        root.addWidget(self.action_card)

        # Bottom row: account + log
        bottom = QHBoxLayout()
        bottom.setSpacing(16)
        bottom.addWidget(self.account_card, 2)
        bottom.addWidget(self.log_card, 3)
        root.addLayout(bottom)

        root.addStretch(1)

        scroll.setWidget(content)
        outer.addWidget(scroll)
        return page

    def build_reports_page(self):
        page = QWidget()
        page.setObjectName("page")
        root = QVBoxLayout(page)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(16)
        root.addWidget(self.report_card, 1)
        return page

    def build_settings_page(self):
        page = QWidget()
        page.setObjectName("page")
        root = QVBoxLayout(page)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(16)

        # Account card duplicate? No - can't reparent same widget twice.
        # Instead create a small settings view with paths and info.
        root.addWidget(self.settings_card)
        root.addStretch(1)
        return page

    # ---------- STYLES ----------
    def _btn_style(self, bg, hover, white=True, border=None, text=None, bold=False):
        fg = "#FFFFFF" if white else (text or "#374151")
        border_css = f"border: 1px solid {border};" if border else "border: none;"
        weight = "font-weight: bold;" if bold else "font-weight: 500;"
        return f"""
            QPushButton {{
                background: {bg};
                color: {fg};
                {border_css}
                border-radius: 8px;
                padding: 9px 16px;
                {weight}
                font-size: 12px;
            }}
            QPushButton:hover {{
                background: {hover};
            }}
            QPushButton:pressed {{
                padding-top: 10px;
                padding-bottom: 8px;
            }}
            QPushButton:disabled {{
                background: #E5E7EB;
                color: #9CA3AF;
                border: 1px solid #E5E7EB;
            }}
        """

    # ---------- SIGNALS ----------
    def _connect_signals(self):
        self.worker.log.connect(self.append_log)
        self.worker.status.connect(self.set_status)
        self.worker.report_row.connect(self.add_report_row)
        self.worker.finished.connect(self.on_finished)
        self.worker.progress.connect(self.on_progress)

    # ---------- HELPERS ----------
    def _toggle_password(self, checked):
        self.password_input.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)

    def _toggle_schedule(self, checked):
        self.schedule_time.setEnabled(checked)

    def _refresh_paths(self):
        self.config_path_label.setText(str(get_app_dir() / "config.json"))
        self.report_path_label.setText(str(get_report_path()))

    def _load_settings_to_ui(self):
        cfg = load_config()
        self.username_input.setText(cfg.get("username", ""))
        self.password_input.setText(cfg.get("password", ""))
        self.search_input.setText(cfg.get("search_text", ""))
        self.comment_input.setPlainText(cfg.get("comment_text", ""))
        self.interval_spin.setValue(int(cfg.get("interval_seconds", 60) or 60))
        self.delay_spin.setValue(int(cfg.get("start_delay_seconds", 0) or 0))
        self.max_spin.setValue(int(cfg.get("max_comments", 20) or 20))
        self._update_stat_cards()

    def _gather_config(self):
        cfg = {
            "username": self.username_input.text().strip(),
            "password": self.password_input.text(),
            "search_text": self.search_input.text().strip(),
            "comment_text": self.comment_input.toPlainText().strip(),
            "interval_seconds": int(self.interval_spin.value()),
            "start_delay_seconds": int(self.delay_spin.value()),
            "max_comments": int(self.max_spin.value()),
        }
        return cfg

    def _update_stat_cards(self):
        total = int(self.max_spin.value())
        remaining = max(0, total - self._success_count)
        self.card_total.set_value(total)
        self.card_success.set_value(self._success_count)
        self.card_failed.set_value(self._fail_count)
        self.card_remaining.set_value(remaining)
        self.card_found.set_value(self._total_found)

    def save_settings(self):
        cfg = self._gather_config()
        path = save_config(cfg)
        self._refresh_paths()
        self.append_log("💾 تنظیمات ذخیره شد: {}".format(path))
        QMessageBox.information(self, "ذخیره شد", "تنظیمات ذخیره شد.\n\nمسیر فایل:\n{}".format(path))

    def open_instagram_login(self):
        if self.browser_widget:
            self.browser_widget.load_instagram_login()
        self.append_log("🌐 صفحه لاگین اینستاگرام باز شد. از تب «مرورگر اینستاگرام» وارد شوید.")
        # Switch to browser tab if possible
        mw = self.window()
        if hasattr(mw, '_switch_page'):
            mw._switch_page(1)

    def fill_login_form(self):
        # Best-effort helper: fills username/password fields on login page.
        if not self.browser_widget or not self.browser_widget.view:
            QMessageBox.warning(self, "خطا", "مرورگر داخلی در دسترس نیست.")
            return
        username = self.username_input.text().strip()
        password = self.password_input.text()
        if not username or not password:
            QMessageBox.warning(self, "خطا", "ابتدا یوزرنیم و پسورد را وارد کنید.")
            return

        u = json.dumps(username)
        p = json.dumps(password)
        js = r"""
(function() {
  const U = __U__;
  const P = __P__;
  function setVal(el, val) {
    if (!el) return false;
    el.focus();
    const proto = window.HTMLInputElement.prototype;
    const desc = Object.getOwnPropertyDescriptor(proto, 'value');
    if (desc && desc.set) desc.set.call(el, val); else el.value = val;
    el.dispatchEvent(new Event('input', {bubbles:true}));
    el.dispatchEvent(new Event('change', {bubbles:true}));
    return true;
  }
  const user = document.querySelector('input[name="username"]') || document.querySelector('input[aria-label="Phone number, username, or email"]') || document.querySelector('input[type="text"]');
  const pass = document.querySelector('input[name="password"]') || document.querySelector('input[aria-label="Password"]') || document.querySelector('input[type="password"]');
  const okU = setVal(user, U);
  const okP = setVal(pass, P);
  return JSON.stringify({ok: (okU && okP), user: okU, pass: okP});
})()
""".replace("__U__", u).replace("__P__", p)

        def after(result):
            try:
                data = json.loads(result) if isinstance(result, str) else (result or {})
            except Exception:
                data = {}
            if data.get("ok"):
                self.append_log("🧩 نام کاربری و رمز عبور در فرم لاگین وارد شد (در صورت نیاز دکمه ورود را خودتان بزنید).")
            else:
                self.append_log("⚠️ فرم لاگین پیدا نشد. مطمئن شوید در صفحه لاگین اینستاگرام هستید.")

        self.browser_widget.view.page().runJavaScript(js, after)

    def _compute_start_delay(self):
        delay = int(self.delay_spin.value())
        if self.use_schedule_cb.isChecked():
            target = self.schedule_time.time()
            now = datetime.now()
            target_dt = now.replace(hour=target.hour(), minute=target.minute(), second=0, microsecond=0)
            if target_dt <= now:
                from datetime import timedelta
                target_dt = target_dt + timedelta(days=1)
            delta = int((target_dt - now).total_seconds())
            delay += max(0, delta)
            self.append_log("🕒 زمان شروع هدف: {} ({} ثانیه تا شروع)".format(target_dt.strftime('%Y-%m-%d %H:%M:%S'), delta))
        return delay

    def start_automation(self):
        if self.worker.is_running():
            QMessageBox.information(self, "در حال اجرا", "برنامه در حال اجراست.")
            return
        cfg = self._gather_config()
        # basic validation
        if not cfg["search_text"]:
            QMessageBox.warning(self, "خطا", "متن جستجو را وارد کنید.")
            return
        if not cfg["comment_text"]:
            QMessageBox.warning(self, "خطا", "متن کامنت را وارد کنید.")
            return
        if not self.browser_widget or not self.browser_widget.view:
            QMessageBox.warning(self, "خطا", "مرورگر داخلی در دسترس نیست. PyQtWebEngine نصب نشده.")
            return

        msg = (
            "قبل از شروع مطمئن شوید که داخل تب «مرورگر اینستاگرام» لاگین کرده‌اید.\n\n"
            "متن جستجو: {search}\n"
            "تعداد کامنت: {maxc}\n"
            "فاصله بین کامنت‌ها: {interval} ثانیه\n\n"
            "ادامه می‌دهید؟"
        ).format(search=cfg["search_text"], maxc=cfg["max_comments"], interval=cfg["interval_seconds"])
        res = QMessageBox.question(self, "تایید شروع", msg, QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if res != QMessageBox.Yes:
            return

        # reset counters for this run
        self._success_count = 0
        self._fail_count = 0
        self._total_found = 0
        self._update_stat_cards()
        self.progress_bar.setValue(0)

        # save settings automatically
        save_config(cfg)
        self._refresh_paths()
        cfg["start_delay_seconds"] = self._compute_start_delay()

        self.append_log("=" * 50)
        self.append_log("شروع عملیات جدید")
        self.worker.start(cfg)

    def pause_automation(self):
        self.worker.pause()

    def resume_automation(self):
        self.worker.resume()

    def stop_automation(self):
        self.worker.stop()

    def append_log(self, text):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_text.append("[{}] {}".format(ts, text))
        cursor = self.log_text.textCursor()
        cursor.movePosition(cursor.End)
        self.log_text.setTextCursor(cursor)

        # Try to capture "found links" count from log messages
        # (lightweight UI enhancement, no logic change)
        try:
            if "تعداد لینک‌های پیدا شده:" in text:
                import re
                m = re.search(r'(\d+)', text.split("تعداد لینک‌های پیدا شده:")[-1])
                if m:
                    self._total_found = int(m.group(1))
                    self._update_stat_cards()
        except Exception:
            pass

    def set_status(self, text):
        self.status_label.setText("وضعیت: {}".format(text))
        # Update top pill too
        mw = self.window()
        if hasattr(mw, '_on_status_changed'):
            mw._on_status_changed(text)

    def on_progress(self, done, total):
        total = int(total) if total else 0
        done = int(done) if done else 0
        self.progress_label.setText("{} / {}".format(done, total))
        pct = int((done / total) * 100) if total > 0 else 0
        self.progress_bar.setValue(max(0, min(100, pct)))
        self._update_stat_cards()

    def add_report_row(self, row):
        status = str(row.get("status", "")).lower()
        if status == "success":
            self._success_count += 1
        elif status == "failed":
            self._fail_count += 1
        self._update_stat_cards()

        r = self.report_table.rowCount()
        self.report_table.insertRow(r)
        values = [
            row.get("time", ""),
            row.get("search_text", ""),
            row.get("post_url", ""),
            row.get("comment", ""),
            row.get("status", ""),
            row.get("message", ""),
        ]
        for c, v in enumerate(values):
            item = QTableWidgetItem(str(v))
            if c == 4:  # status
                if status == "success":
                    item.setForeground(QColor("#16A34A"))
                    item.setText("موفق")
                elif status == "failed":
                    item.setForeground(QColor("#DC2626"))
                    item.setText("ناموفق")
            self.report_table.setItem(r, c, item)
        self.report_table.scrollToBottom()

    def on_finished(self):
        self.append_log("عملیات تمام شد.")
        self.set_status("متوقف شد")
        self._update_stat_cards()

    def open_report_folder(self):
        folder = str(get_app_dir())
        ensure_report_file()
        try:
            if os.name == 'nt':
                os.startfile(folder)  # type: ignore[attr-defined]
            else:
                import subprocess
                subprocess.Popen(['xdg-open', folder])
            self.append_log("📁 پوشه گزارش باز شد: {}".format(folder))
        except Exception as e:
            self.append_log("⚠️ باز کردن پوشه ناموفق بود: {}".format(e))
            QMessageBox.information(self, "مسیر گزارش", "مسیر گزارش:\n{}".format(folder))

    def clear_log(self):
        self.log_text.clear()
