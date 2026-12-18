# main.py
from __future__ import annotations

import json
import re
import sys
import threading
import time
import traceback
import uuid
import webbrowser
from datetime import datetime
from pathlib import Path
from html import escape as _html_escape
from urllib.parse import urlparse

import requests
from PyQt5.QtCore import QObject, QPoint, QPointF, QRectF, Qt, QThread, QTimer, pyqtSignal, QEvent
from PyQt5.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PyQt5.QtWidgets import (
    QAction, QActionGroup, QApplication, QCheckBox, QDialog, QDialogButtonBox, QFileDialog,
    QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMenu, QMenuBar, QMessageBox, QProgressBar, QPushButton,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget, QTextEdit, QToolBar,
)

import flags
from sub_parser import config_to_uri, parse_subscription
from xray_core import (
    API_PORT, HTTP_PORT, XRAY_EXE, build_full_config,
    read_log_tail, start_xray, kill_zombie_xray,
)
from system_proxy import (
    backup_current, has_backup, restore_backup, set_system_proxy,
)
from ping_test import TestAllThread, TestOneThread
from traffic_monitor import TrafficMonitor

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
SUB_FILE = Path(__file__).parent / "subscriptions.json"
CONSUMPTION_FILE = Path(__file__).parent / "consumption.json"
SETTINGS_FILE = Path(__file__).parent / "settings.json"

TEST_RESULT_FIELDS = ("_latency", "_kind", "_reason", "_details")

# ---- Update checker settings ----
# هر بار که نسخه جدید منتشر می‌کنی، این عدد را در کد افزایش بده (مثلاً 1.0.1)
APP_VERSION = "1.0.0"
# فایل متنی روی گیت‌هاب (خط اول = شماره نسخه، بقیه = توضیح تغییرات)
UPDATE_INFO_URL = "https://raw.githubusercontent.com/DuckJust/DuckV2RayLite/main/version.txt"
# اگر در version.txt خطی به شکل «download: https://...» نباشد، این صفحه باز می‌شود
RELEASES_URL = "https://github.com/DuckJust/DuckV2RayLite/releases"
# چک خودکار بعد از این مدت (میلی‌ثانیه) از باز شدن برنامه، بی‌صدا انجام می‌شود
UPDATE_AUTO_CHECK_DELAY_MS = 4000
# پیام‌های بلندتر از این در لاگ پایین کوتاه نمایش داده می‌شوند (متن کامل در دکمه «جزئیات»)
STATUS_MAX_CHARS = 140

# ---- About dialog ----
ABOUT_DEVELOPER = "duckjust 6821"
ABOUT_TELEGRAM_URL = "https://t.me/DuckWe2ray"
ABOUT_GITHUB_URL = "https://github.com/DuckJust"

THEMES = {
    "neon_blue": {
        "title": "آبی نئونی",
        "accent": "#00e5ff",
        "accent_soft": "#38bdf8",
        "accent_bright": "#7ce8ff",
        "titlebar_bg": "#081426",
        "titlebar_border": "#00d9ff",
        "chart_bg": "#081324",
        "chart_border": "#143354",
        "chart_text": "#69b7e8",
        "connected_bg": "#063b5c",
        "connected_fg": "#00f5ff",
        "status_bg": "#09172a",
        "status_border": "#143659",
        "status_fg": "#5ce6ff",
        "connect_bg": "#04385c",
        "connect_hover": "#065285",
        "qss": """
QWidget {
    background-color: #060d18;
    color: #e6f4ff;
    font-family: Tahoma, Arial, sans-serif;
    font-size: 9pt;
}
QMenuBar {
    background-color: #091628;
    color: #9ad8ff;
    border-bottom: 1px solid #16385c;
    padding: 4px 6px;
}
QMenuBar::item {
    padding: 6px 12px;
    margin: 0 3px;
    border-radius: 5px;
    border: 1px solid transparent;
}
QMenuBar::item:selected, QMenuBar::item:pressed {
    background-color: #0b3d66;
    color: #00f0ff;
    border: 1px solid #00d9ff;
}
QMenuBar::item:disabled {
    color: #42617d;
}
QTreeWidget, QListWidget {
    background-color: #0a1526;
    alternate-background-color: #0e1d34;
    color: #dff2ff;
    border: 1px solid #16385c;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QTreeWidget::item, QListWidget::item {
    padding: 6px 8px;
    margin: 1px 0;
    border-bottom: 1px solid #102642;
}
QTreeWidget::item:selected, QListWidget::item:selected {
    background-color: #083b66;
    color: #7ae8ff;
    border: 1px solid #00d9ff;
}
QTreeWidget::item:hover, QListWidget::item:hover {
    background-color: #102948;
}
QHeaderView::section {
    background-color: #0b1c33;
    color: #38bdf8;
    border: none;
    border-right: 1px solid #153456;
    border-bottom: 1px solid #00d9ff;
    padding: 6px 8px;
    font-weight: bold;
}
QPushButton {
    background-color: #0b223d;
    color: #7ce8ff;
    border: 1px solid #0ea5e9;
    border-radius: 5px;
    padding: 7px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #0e335c;
    border: 1px solid #00e5ff;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #0099cc;
    color: #04101c;
}
QPushButton:disabled {
    background-color: #081322;
    color: #42617d;
    border: 1px solid #122840;
}
QCheckBox {
    color: #9ad8ff;
    spacing: 8px;
    padding: 2px 4px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #0ea5e9;
    background-color: #081526;
}
QCheckBox::indicator:checked {
    background-color: #00d9ff;
    border: 1px solid #7ef2ff;
}
QLineEdit, QTextEdit {
    background-color: #091629;
    color: #e6f4ff;
    border: 1px solid #18426b;
    border-radius: 5px;
    padding: 6px;
}
QLineEdit:focus, QTextEdit:focus {
    border: 1px solid #00d9ff;
}
QProgressBar {
    background-color: #0a182b;
    border: 1px solid #163a5e;
    border-radius: 4px;
}
QProgressBar::chunk {
    background-color: #00d9ff;
}
QMenu {
    background-color: #0b192e;
    color: #dff2ff;
    border: 1px solid #00d9ff;
    padding: 4px;
}
QMenu::item {
    padding: 6px 14px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #0b3d66;
    color: #00f0ff;
}
""",
    },
    "neon_green": {
        "title": "سبز نئونی",
        "accent": "#00ff88",
        "accent_soft": "#22e584",
        "accent_bright": "#7effc2",
        "titlebar_bg": "#071a11",
        "titlebar_border": "#00ff88",
        "chart_bg": "#06160f",
        "chart_border": "#12422c",
        "chart_text": "#5ce8a4",
        "connected_bg": "#064227",
        "connected_fg": "#00ff9d",
        "status_bg": "#081c13",
        "status_border": "#13472f",
        "status_fg": "#4dffab",
        "connect_bg": "#053d24",
        "connect_hover": "#085c36",
        "qss": """
QWidget {
    background-color: #05110b;
    color: #e6fff2;
    font-family: Tahoma, Arial, sans-serif;
    font-size: 9pt;
}
QMenuBar {
    background-color: #081c13;
    color: #8effc8;
    border-bottom: 1px solid #14472f;
    padding: 4px 6px;
}
QMenuBar::item {
    padding: 6px 12px;
    margin: 0 3px;
    border-radius: 5px;
    border: 1px solid transparent;
}
QMenuBar::item:selected, QMenuBar::item:pressed {
    background-color: #0a4529;
    color: #00ff9d;
    border: 1px solid #00ff88;
}
QMenuBar::item:disabled {
    color: #3f6652;
}
QTreeWidget, QListWidget {
    background-color: #081a11;
    alternate-background-color: #0c2418;
    color: #dcffee;
    border: 1px solid #14472f;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QTreeWidget::item, QListWidget::item {
    padding: 6px 8px;
    margin: 1px 0;
    border-bottom: 1px solid #0e3020;
}
QTreeWidget::item:selected, QListWidget::item:selected {
    background-color: #094226;
    color: #7effc2;
    border: 1px solid #00ff88;
}
QTreeWidget::item:hover, QListWidget::item:hover {
    background-color: #0f2e1f;
}
QHeaderView::section {
    background-color: #092116;
    color: #22e584;
    border: none;
    border-right: 1px solid #13422c;
    border-bottom: 1px solid #00ff88;
    padding: 6px 8px;
    font-weight: bold;
}
QPushButton {
    background-color: #09291a;
    color: #7effc2;
    border: 1px solid #10b968;
    border-radius: 5px;
    padding: 7px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #0d3d27;
    border: 1px solid #00ff88;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #00c86b;
    color: #04140c;
}
QPushButton:disabled {
    background-color: #07140e;
    color: #3f6652;
    border: 1px solid #102b1e;
}
QCheckBox {
    color: #8effc8;
    spacing: 8px;
    padding: 2px 4px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #10b968;
    background-color: #071810;
}
QCheckBox::indicator:checked {
    background-color: #00ff88;
    border: 1px solid #8effc8;
}
QLineEdit, QTextEdit {
    background-color: #081c13;
    color: #e6fff2;
    border: 1px solid #154d33;
    border-radius: 5px;
    padding: 6px;
}
QLineEdit:focus, QTextEdit:focus {
    border: 1px solid #00ff88;
}
QProgressBar {
    background-color: #081d13;
    border: 1px solid #14472f;
    border-radius: 4px;
}
QProgressBar::chunk {
    background-color: #00ff88;
}
QMenu {
    background-color: #091e14;
    color: #dcffee;
    border: 1px solid #00ff88;
    padding: 4px;
}
QMenu::item {
    padding: 6px 14px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #0a4529;
    color: #00ff9d;
}
""",
    },
    "neon_red": {
        "title": "قرمز نئونی",
        "accent": "#ff2a5f",
        "accent_soft": "#ff5c85",
        "accent_bright": "#ff99b3",
        "titlebar_bg": "#1c070e",
        "titlebar_border": "#ff2a5f",
        "chart_bg": "#18060c",
        "chart_border": "#4a1225",
        "chart_text": "#f26b8d",
        "connected_bg": "#47071b",
        "connected_fg": "#ff4d79",
        "status_bg": "#1f0810",
        "status_border": "#4d1327",
        "status_fg": "#ff668c",
        "connect_bg": "#420719",
        "connect_hover": "#630b26",
        "qss": """
QWidget {
    background-color: #120509;
    color: #ffe6ed;
    font-family: Tahoma, Arial, sans-serif;
    font-size: 9pt;
}
QMenuBar {
    background-color: #1f0810;
    color: #ff99b3;
    border-bottom: 1px solid #4d1327;
    padding: 4px 6px;
}
QMenuBar::item {
    padding: 6px 12px;
    margin: 0 3px;
    border-radius: 5px;
    border: 1px solid transparent;
}
QMenuBar::item:selected, QMenuBar::item:pressed {
    background-color: #4a0b21;
    color: #ff4d79;
    border: 1px solid #ff2a5f;
}
QMenuBar::item:disabled {
    color: #6b3f4d;
}
QTreeWidget, QListWidget {
    background-color: #1b080e;
    alternate-background-color: #260b14;
    color: #ffe0e8;
    border: 1px solid #4d1327;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QTreeWidget::item, QListWidget::item {
    padding: 6px 8px;
    margin: 1px 0;
    border-bottom: 1px solid #360d1b;
}
QTreeWidget::item:selected, QListWidget::item:selected {
    background-color: #47071b;
    color: #ff99b3;
    border: 1px solid #ff2a5f;
}
QTreeWidget::item:hover, QListWidget::item:hover {
    background-color: #300d19;
}
QHeaderView::section {
    background-color: #210912;
    color: #ff5c85;
    border: none;
    border-right: 1px solid #471124;
    border-bottom: 1px solid #ff2a5f;
    padding: 6px 8px;
    font-weight: bold;
}
QPushButton {
    background-color: #2b0915;
    color: #ff99b3;
    border: 1px solid #e11d48;
    border-radius: 5px;
    padding: 7px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #400d20;
    border: 1px solid #ff2a5f;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #e11d48;
    color: #ffffff;
}
QPushButton:disabled {
    background-color: #16070c;
    color: #6b3f4d;
    border: 1px solid #2e101a;
}
QCheckBox {
    color: #ff99b3;
    spacing: 8px;
    padding: 2px 4px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #e11d48;
    background-color: #19070d;
}
QCheckBox::indicator:checked {
    background-color: #ff2a5f;
    border: 1px solid #ff99b3;
}
QLineEdit, QTextEdit {
    background-color: #1c080f;
    color: #ffe6ed;
    border: 1px solid #52142a;
    border-radius: 5px;
    padding: 6px;
}
QLineEdit:focus, QTextEdit:focus {
    border: 1px solid #ff2a5f;
}
QProgressBar {
    background-color: #1d0810;
    border: 1px solid #4d1327;
    border-radius: 4px;
}
QProgressBar::chunk {
    background-color: #ff2a5f;
}
QMenu {
    background-color: #1f0810;
    color: #ffe0e8;
    border: 1px solid #ff2a5f;
    padding: 4px;
}
QMenu::item {
    padding: 6px 14px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #4a0b21;
    color: #ff4d79;
}
""",
    },
    "neon_yellow": {
        "title": "زرد نئونی",
        "accent": "#ffe600",
        "accent_soft": "#facc15",
        "accent_bright": "#fef08a",
        "titlebar_bg": "#1c1705",
        "titlebar_border": "#ffe600",
        "chart_bg": "#181404",
        "chart_border": "#4d3f0e",
        "chart_text": "#facc15",
        "connected_bg": "#453705",
        "connected_fg": "#fff033",
        "status_bg": "#1f1a06",
        "status_border": "#4d400e",
        "status_fg": "#fde047",
        "connect_bg": "#403305",
        "connect_hover": "#614d08",
        "qss": """
QWidget {
    background-color: #120f03;
    color: #fffbe6;
    font-family: Tahoma, Arial, sans-serif;
    font-size: 9pt;
}
QMenuBar {
    background-color: #1f1a06;
    color: #fef08a;
    border-bottom: 1px solid #4d400e;
    padding: 4px 6px;
}
QMenuBar::item {
    padding: 6px 12px;
    margin: 0 3px;
    border-radius: 5px;
    border: 1px solid transparent;
}
QMenuBar::item:selected, QMenuBar::item:pressed {
    background-color: #473806;
    color: #ffe600;
    border: 1px solid #ffe600;
}
QMenuBar::item:disabled {
    color: #6b602e;
}
QTreeWidget, QListWidget {
    background-color: #1a1605;
    alternate-background-color: #241e08;
    color: #fff8d6;
    border: 1px solid #4d400e;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QTreeWidget::item, QListWidget::item {
    padding: 6px 8px;
    margin: 1px 0;
    border-bottom: 1px solid #332a09;
}
QTreeWidget::item:selected, QListWidget::item:selected {
    background-color: #453705;
    color: #fef08a;
    border: 1px solid #ffe600;
}
QTreeWidget::item:hover, QListWidget::item:hover {
    background-color: #2e260a;
}
QHeaderView::section {
    background-color: #211b06;
    color: #facc15;
    border: none;
    border-right: 1px solid #473b0d;
    border-bottom: 1px solid #ffe600;
    padding: 6px 8px;
    font-weight: bold;
}
QPushButton {
    background-color: #292207;
    color: #fef08a;
    border: 1px solid #eab308;
    border-radius: 5px;
    padding: 7px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #3d330b;
    border: 1px solid #ffe600;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #eab308;
    color: #141002;
}
QPushButton:disabled {
    background-color: #141104;
    color: #6b602e;
    border: 1px solid #2e2609;
}
QCheckBox {
    color: #fef08a;
    spacing: 8px;
    padding: 2px 4px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #eab308;
    background-color: #181404;
}
QCheckBox::indicator:checked {
    background-color: #ffe600;
    border: 1px solid #fef08a;
}
QLineEdit, QTextEdit {
    background-color: #1c1705;
    color: #fffbe6;
    border: 1px solid #52440f;
    border-radius: 5px;
    padding: 6px;
}
QLineEdit:focus, QTextEdit:focus {
    border: 1px solid #ffe600;
}
QProgressBar {
    background-color: #1c1705;
    border: 1px solid #4d400e;
    border-radius: 4px;
}
QProgressBar::chunk {
    background-color: #ffe600;
}
QMenu {
    background-color: #1f1a06;
    color: #fff8d6;
    border: 1px solid #ffe600;
    padding: 4px;
}
QMenu::item {
    padding: 6px 14px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #473806;
    color: #ffe600;
}
""",
    },
    "neon_purple": {
        "title": "بنفش نئونی",
        "accent": "#c04bff",
        "accent_soft": "#a855f7",
        "accent_bright": "#e0aaff",
        "titlebar_bg": "#150722",
        "titlebar_border": "#c04bff",
        "chart_bg": "#12061c",
        "chart_border": "#3b1359",
        "chart_text": "#c084fc",
        "connected_bg": "#360959",
        "connected_fg": "#d97dff",
        "status_bg": "#180826",
        "status_border": "#3f1461",
        "status_fg": "#d094ff",
        "connect_bg": "#310852",
        "connect_hover": "#4c0d7d",
        "qss": """
QWidget {
    background-color: #0c0414;
    color: #f4e6ff;
    font-family: Tahoma, Arial, sans-serif;
    font-size: 9pt;
}
QMenuBar {
    background-color: #180826;
    color: #e0aaff;
    border-bottom: 1px solid #3f1461;
    padding: 4px 6px;
}
QMenuBar::item {
    padding: 6px 12px;
    margin: 0 3px;
    border-radius: 5px;
    border: 1px solid transparent;
}
QMenuBar::item:selected, QMenuBar::item:pressed {
    background-color: #3a0b5e;
    color: #d97dff;
    border: 1px solid #c04bff;
}
QMenuBar::item:disabled {
    color: #5a3f73;
}
QTreeWidget, QListWidget {
    background-color: #140721;
    alternate-background-color: #1d0a30;
    color: #efe0ff;
    border: 1px solid #3f1461;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QTreeWidget::item, QListWidget::item {
    padding: 6px 8px;
    margin: 1px 0;
    border-bottom: 1px solid #2b0d45;
}
QTreeWidget::item:selected, QListWidget::item:selected {
    background-color: #360959;
    color: #e0aaff;
    border: 1px solid #c04bff;
}
QTreeWidget::item:hover, QListWidget::item:hover {
    background-color: #250c3d;
}
QHeaderView::section {
    background-color: #1a0929;
    color: #c084fc;
    border: none;
    border-right: 1px solid #381257;
    border-bottom: 1px solid #c04bff;
    padding: 6px 8px;
    font-weight: bold;
}
QPushButton {
    background-color: #220938;
    color: #e0aaff;
    border: 1px solid #9333ea;
    border-radius: 5px;
    padding: 7px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #330d54;
    border: 1px solid #c04bff;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #9333ea;
    color: #ffffff;
}
QPushButton:disabled {
    background-color: #10061a;
    color: #5a3f73;
    border: 1px solid #250e3b;
}
QCheckBox {
    color: #e0aaff;
    spacing: 8px;
    padding: 2px 4px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #9333ea;
    background-color: #13061f;
}
QCheckBox::indicator:checked {
    background-color: #c04bff;
    border: 1px solid #e0aaff;
}
QLineEdit, QTextEdit {
    background-color: #150724;
    color: #f4e6ff;
    border: 1px solid #441669;
    border-radius: 5px;
    padding: 6px;
}
QLineEdit:focus, QTextEdit:focus {
    border: 1px solid #c04bff;
}
QProgressBar {
    background-color: #160724;
    border: 1px solid #3f1461;
    border-radius: 4px;
}
QProgressBar::chunk {
    background-color: #c04bff;
}
QMenu {
    background-color: #180826;
    color: #efe0ff;
    border: 1px solid #c04bff;
    padding: 4px;
}
QMenu::item {
    padding: 6px 14px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #3a0b5e;
    color: #d97dff;
}
""",
    },
}

# ---------------------- Extra themes (generated from one template) ----------------------

_THEME_QSS_TEMPLATE = """
QWidget {
    background-color: @bg@;
    color: @text@;
    font-family: Tahoma, Arial, sans-serif;
    font-size: 9pt;
}
QMenuBar {
    background-color: @panel@;
    color: @soft@;
    border-bottom: 1px solid @border@;
    padding: 4px 6px;
}
QMenuBar::item {
    padding: 6px 12px;
    margin: 0 3px;
    border-radius: 5px;
    border: 1px solid transparent;
}
QMenuBar::item:selected, QMenuBar::item:pressed {
    background-color: @sel@;
    color: @bright@;
    border: 1px solid @accent@;
}
QMenuBar::item:disabled {
    color: @muted@;
}
QTreeWidget, QListWidget {
    background-color: @panel@;
    alternate-background-color: @panel_alt@;
    color: @text@;
    border: 1px solid @border@;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QTreeWidget::item, QListWidget::item {
    padding: 6px 8px;
    margin: 1px 0;
    border-bottom: 1px solid @border@;
}
QTreeWidget::item:selected, QListWidget::item:selected {
    background-color: @sel@;
    color: @bright@;
    border: 1px solid @accent@;
}
QTreeWidget::item:hover, QListWidget::item:hover {
    background-color: @hover@;
}
QHeaderView::section {
    background-color: @panel_alt@;
    color: @soft@;
    border: none;
    border-right: 1px solid @border@;
    border-bottom: 1px solid @accent@;
    padding: 6px 8px;
    font-weight: bold;
}
QPushButton {
    background-color: @panel_alt@;
    color: @bright@;
    border: 1px solid @soft@;
    border-radius: 5px;
    padding: 7px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: @hover@;
    border: 1px solid @accent@;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: @accent@;
    color: @bg@;
}
QPushButton:disabled {
    background-color: @panel@;
    color: @muted@;
    border: 1px solid @border@;
}
QCheckBox {
    color: @soft@;
    spacing: 8px;
    padding: 2px 4px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid @soft@;
    background-color: @panel@;
}
QCheckBox::indicator:checked {
    background-color: @accent@;
    border: 1px solid @bright@;
}
QLineEdit, QTextEdit {
    background-color: @panel@;
    color: @text@;
    border: 1px solid @border@;
    border-radius: 5px;
    padding: 6px;
}
QLineEdit:focus, QTextEdit:focus {
    border: 1px solid @accent@;
}
QProgressBar {
    background-color: @panel@;
    border: 1px solid @border@;
    border-radius: 4px;
}
QProgressBar::chunk {
    background-color: @accent@;
}
QMenu {
    background-color: @panel@;
    color: @text@;
    border: 1px solid @accent@;
    padding: 4px;
}
QMenu::item {
    padding: 6px 14px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: @sel@;
    color: @bright@;
}
"""


def _make_theme(title, accent, soft, bright, bg, panel, panel_alt, border, sel, hover, text, muted):
    qss = _THEME_QSS_TEMPLATE
    for name, value in (
        ("accent", accent), ("soft", soft), ("bright", bright), ("bg", bg),
        ("panel_alt", panel_alt), ("panel", panel), ("border", border), ("sel", sel),
        ("hover", hover), ("text", text), ("muted", muted),
    ):
        qss = qss.replace(f"@{name}@", value)
    return {
        "title": title,
        "accent": accent,
        "accent_soft": soft,
        "accent_bright": bright,
        "titlebar_bg": panel,
        "titlebar_border": accent,
        "chart_bg": bg,
        "chart_border": border,
        "chart_text": soft,
        "connected_bg": sel,
        "connected_fg": bright,
        "status_bg": panel,
        "status_border": border,
        "status_fg": bright,
        "connect_bg": sel,
        "connect_hover": hover,
        "qss": qss,
    }


THEMES.update({
    "cyber_pink": _make_theme(
        "صورتی سایبری", "#ff3cac", "#ff7ac6", "#ffb3de",
        "#12060f", "#1b0a17", "#260d20", "#4a1a3c", "#5a1445", "#3a1030", "#ffe6f4", "#7a4a68"),
    "sunset_orange": _make_theme(
        "نارنجی غروب", "#ff8a1f", "#ffa94d", "#ffd0a0",
        "#130a04", "#1d1007", "#27160a", "#5a3412", "#6a3408", "#3d2008", "#fff0e0", "#7d5a3a"),
    "ocean_teal": _make_theme(
        "فیروزه‌ای اقیانوسی", "#19d3c5", "#4fe3d6", "#9ff3ec",
        "#041412", "#071d1b", "#0b2825", "#154a45", "#0a4a46", "#0d3633", "#e2fffc", "#3f6e6a"),
    "dracula": _make_theme(
        "دراکولا", "#bd93f9", "#caa9fa", "#e4d3ff",
        "#1e1f29", "#282a36", "#2f3242", "#44475a", "#4b4e6b", "#3a3d52", "#f8f8f2", "#6272a4"),
    "midnight_indigo": _make_theme(
        "نیمه‌شب ایندیگو", "#7c83ff", "#9aa0ff", "#c7caff",
        "#080a1a", "#0e1128", "#151938", "#2b3170", "#2a2f78", "#1e2352", "#e8eaff", "#505694"),
    "graphite": _make_theme(
        "گرافیت نقره‌ای", "#cfd8dc", "#b0bec5", "#eceff1",
        "#0f1113", "#16191c", "#1d2125", "#363c42", "#394047", "#2a2f34", "#eceff1", "#5f6a72"),
})


def _scrollbar_qss(palette: dict) -> str:
    accent = palette["accent"]
    soft = palette["accent_soft"]
    bg = palette["chart_bg"]
    border = palette["chart_border"]
    hover_bg = palette["connected_bg"]
    return f"""
QScrollBar:vertical {{
    background: {bg};
    width: 11px;
    margin: 2px;
    border: 1px solid {border};
    border-radius: 5px;
}}
QScrollBar::handle:vertical {{
    background: {soft};
    min-height: 28px;
    border-radius: 4px;
    border: 1px solid {accent};
}}
QScrollBar::handle:vertical:hover {{
    background: {accent};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
    border: none;
    height: 0px;
}}
QScrollBar:horizontal {{
    background: {bg};
    height: 11px;
    margin: 2px;
    border: 1px solid {border};
    border-radius: 5px;
}}
QScrollBar::handle:horizontal {{
    background: {soft};
    min-width: 28px;
    border-radius: 4px;
    border: 1px solid {accent};
}}
QScrollBar::handle:horizontal:hover {{
    background: {accent};
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: transparent;
    border: none;
    width: 0px;
}}
QScrollArea {{
    background: transparent;
    border: none;
}}
QAbstractScrollArea::corner {{
    background: {hover_bg};
}}
"""

def load_settings() -> dict:
    defaults = {
        "theme": "neon_blue",
        "last_connected_server": None,
        "last_connected_sub_id": None,
        "last_notified_update": None,
    }
    if SETTINGS_FILE.exists():
        try:
            raw = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                theme = raw.get("theme", "neon_blue")
                if theme not in THEMES:
                    theme = "neon_blue"
                last_srv = raw.get("last_connected_server")
                if not isinstance(last_srv, str) or not last_srv.strip():
                    last_srv = None
                last_sub = raw.get("last_connected_sub_id")
                if not isinstance(last_sub, str) or not last_sub.strip():
                    last_sub = None
                last_upd = raw.get("last_notified_update")
                if not isinstance(last_upd, str) or not last_upd.strip():
                    last_upd = None
                return {
                    "theme": theme,
                    "last_notified_update": last_upd,
                    "last_connected_server": last_srv,
                    "last_connected_sub_id": last_sub,
                }
        except Exception as e:
            print(f"[settings] load failed: {e}")
    return defaults


def save_settings(settings: dict) -> None:
    try:
        tmp = SETTINGS_FILE.with_suffix(".json.tmp")
        tmp.write_text(
            json.dumps(settings, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        tmp.replace(SETTINGS_FILE)
    except Exception as e:
        print(f"[settings] save failed: {e}")


def get_theme_palette(theme_key: str) -> dict:
    return THEMES.get(theme_key, THEMES["neon_blue"])


# ---------------------- Vector Neon Icons ----------------------

def make_neon_icon(kind: str, color: str = "#00e5ff", size: int = 16) -> QIcon:
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)

    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    c = QColor(color)
    pen = QPen(c, 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)

    m = 2.0
    w = size - 2 * m

    if kind == "bolt":
        path = QPainterPath()
        path.moveTo(size * 0.56, m)
        path.lineTo(m + 1.0, size * 0.54)
        path.lineTo(size * 0.50, size * 0.54)
        path.lineTo(size * 0.42, size - m)
        path.lineTo(size - m - 1.0, size * 0.44)
        path.lineTo(size * 0.52, size * 0.44)
        path.closeSubpath()
        p.setBrush(c)
        p.drawPath(path)

    elif kind == "stop_conn":
        rect = QRectF(m + 1.5, m + 1.5, w - 3.0, w - 3.0)
        p.setBrush(c)
        p.drawRoundedRect(rect, 2.0, 2.0)

    elif kind == "play_all":
        path1 = QPainterPath()
        path1.moveTo(m + 1.0, m + 1.5)
        path1.lineTo(size * 0.62, size * 0.5)
        path1.lineTo(m + 1.0, size - m - 1.5)
        path1.closeSubpath()
        p.setBrush(c)
        p.drawPath(path1)

        p.drawLine(QPointF(size * 0.68, m + 2.5), QPointF(size - m - 0.5, size * 0.5))
        p.drawLine(QPointF(size * 0.68, size - m - 2.5), QPointF(size - m - 0.5, size * 0.5))

    elif kind == "play_one":
        path = QPainterPath()
        path.moveTo(m + 2.5, m + 1.5)
        path.lineTo(size - m - 1.5, size * 0.5)
        path.lineTo(m + 2.5, size - m - 1.5)
        path.closeSubpath()
        p.setBrush(c)
        p.drawPath(path)

    elif kind == "stop_test":
        rect = QRectF(m + 2.0, m + 2.0, w - 4.0, w - 4.0)
        p.setBrush(c)
        p.drawRoundedRect(rect, 1.5, 1.5)

    elif kind == "trash":
        p.drawLine(QPointF(m + 1.0, m + 2.5), QPointF(size - m - 1.0, m + 2.5))
        p.drawLine(QPointF(size * 0.38, m + 2.5), QPointF(size * 0.38, m + 0.8))
        p.drawLine(QPointF(size * 0.38, m + 0.8), QPointF(size * 0.62, m + 0.8))
        p.drawLine(QPointF(size * 0.62, m + 0.8), QPointF(size * 0.62, m + 2.5))
        body = QRectF(m + 2.5, m + 2.5, w - 5.0, w - 2.5)
        p.drawRoundedRect(body, 1.5, 1.5)
        p.drawLine(QPointF(size * 0.42, m + 5.0), QPointF(size * 0.42, size - m - 1.5))
        p.drawLine(QPointF(size * 0.58, m + 5.0), QPointF(size * 0.58, size - m - 1.5))

    elif kind == "history":
        rect = QRectF(m + 1.0, m + 1.0, w - 2.0, w - 2.0)
        p.drawEllipse(rect)
        p.drawLine(QPointF(size * 0.5, size * 0.5), QPointF(size * 0.5, m + 3.5))
        p.drawLine(QPointF(size * 0.5, size * 0.5), QPointF(size - m - 3.5, size * 0.56))

    elif kind == "globe":
        rect = QRectF(m + 1.0, m + 1.0, w - 2.0, w - 2.0)
        p.drawEllipse(rect)
        p.drawEllipse(QRectF(m + w * 0.27, m + 1.0, w * 0.46, w - 2.0))
        p.drawLine(QPointF(m + 1.0, size * 0.5), QPointF(size - m - 1.0, size * 0.5))

    elif kind == "import_icon":
        p.drawLine(QPointF(size * 0.5, m + 1.0), QPointF(size * 0.5, size - m - 4.0))
        p.drawLine(QPointF(size * 0.5, size - m - 4.0), QPointF(size * 0.28, size - m - 6.2))
        p.drawLine(QPointF(size * 0.5, size - m - 4.0), QPointF(size * 0.72, size - m - 6.2))
        p.drawLine(QPointF(m + 1.5, size - m - 1.0), QPointF(size - m - 1.5, size - m - 1.0))

    elif kind == "export_icon":
        p.drawLine(QPointF(size * 0.5, size - m - 4.0), QPointF(size * 0.5, m + 1.0))
        p.drawLine(QPointF(size * 0.5, m + 1.0), QPointF(size * 0.28, m + 3.2))
        p.drawLine(QPointF(size * 0.5, m + 1.0), QPointF(size * 0.72, m + 3.2))
        p.drawLine(QPointF(m + 1.5, size - m - 1.0), QPointF(size - m - 1.5, size - m - 1.0))

    elif kind == "expand":
        p.drawLine(QPointF(m + 2.0, size * 0.35), QPointF(size * 0.5, size * 0.65))
        p.drawLine(QPointF(size * 0.5, size * 0.65), QPointF(size - m - 2.0, size * 0.35))

    elif kind == "collapse":
        p.drawLine(QPointF(m + 2.0, size * 0.65), QPointF(size * 0.5, size * 0.35))
        p.drawLine(QPointF(size * 0.5, size * 0.35), QPointF(size - m - 2.0, size * 0.65))

    elif kind == "plus":
        p.drawLine(QPointF(size * 0.5, m + 2.0), QPointF(size * 0.5, size - m - 2.0))
        p.drawLine(QPointF(m + 2.0, size * 0.5), QPointF(size - m - 2.0, size * 0.5))

    elif kind == "refresh":
        arc_rect = QRectF(m + 1.5, m + 1.5, w - 3.0, w - 3.0)
        p.drawArc(arc_rect, 35 * 16, 285 * 16)
        p.drawLine(QPointF(size - m - 1.5, m + 2.5), QPointF(size - m - 1.5, m + 6.0))
        p.drawLine(QPointF(size - m - 1.5, m + 2.5), QPointF(size - m - 5.0, m + 2.5))

    elif kind == "theme":
        rect = QRectF(m + 1.0, m + 1.0, w - 2.0, w - 2.0)
        p.drawEllipse(rect)
        p.setBrush(c)
        p.drawEllipse(QPointF(size * 0.38, size * 0.38), 1.3, 1.3)
        p.drawEllipse(QPointF(size * 0.62, size * 0.38), 1.3, 1.3)
        p.drawEllipse(QPointF(size * 0.38, size * 0.62), 1.3, 1.3)

    elif kind == "info":
        rect = QRectF(m + 1.0, m + 1.0, w - 2.0, w - 2.0)
        p.drawEllipse(rect)
        p.drawLine(QPointF(size * 0.5, size * 0.46), QPointF(size * 0.5, size - m - 4.0))
        p.setBrush(c)
        p.drawEllipse(QPointF(size * 0.5, m + 4.4), 0.9, 0.9)

    elif kind == "win_min":
        p.drawLine(QPointF(m + 1.5, size * 0.65), QPointF(size - m - 1.5, size * 0.65))

    elif kind == "win_max":
        p.drawRect(QRectF(m + 2.0, m + 2.0, w - 4.0, w - 4.0))

    elif kind == "win_restore":
        p.drawRect(QRectF(m + 3.5, m + 1.5, w - 5.0, w - 5.0))
        p.drawRect(QRectF(m + 1.5, m + 3.5, w - 5.0, w - 5.0))

    elif kind == "win_close":
        p.drawLine(QPointF(m + 2.5, m + 2.5), QPointF(size - m - 2.5, size - m - 2.5))
        p.drawLine(QPointF(size - m - 2.5, m + 2.5), QPointF(m + 2.5, size - m - 2.5))

    p.end()
    return QIcon(pix)


# ---------------------- Global Exception Handler ----------------------

def global_excepthook(exc_type, exc_value, exc_tb):
    tb = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    print("\n" + "=" * 50)
    print("UNHANDLED EXCEPTION:")
    print(tb)
    print("=" * 50 + "\n")

    try:
        cur_qss = get_theme_palette(load_settings()["theme"])["qss"]
        dlg = QDialog()
        dlg.setStyleSheet(cur_qss)
        dlg.setWindowTitle("خطای پیش‌بینی نشده")
        dlg.setWindowFlags(dlg.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        dlg.resize(600, 400)
        dlg.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout(dlg)
        lbl = QLabel(
            "یک خطای پیش‌بینی نشده در برنامه رخ داده است.\nمتن خطا در پایین نمایش داده شده و در کنسول نیز ثبت شده است:")
        lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(lbl)

        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setPlainText(tb)
        txt.setLayoutDirection(Qt.LeftToRight)
        layout.addWidget(txt)

        btn = QPushButton("بستن")
        btn.clicked.connect(dlg.accept)
        layout.addWidget(btn)

        dlg.exec_()
    except Exception:
        pass


sys.excepthook = global_excepthook


# ---------------------- Formatting ----------------------

def format_bytes(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    if n < 1024 ** 2:
        return f"{n / 1024:.1f} KB"
    if n < 1024 ** 3:
        return f"{n / 1024 ** 2:.1f} MB"
    return f"{n / 1024 ** 3:.2f} GB"


def format_rate(n: int) -> str:
    return format_bytes(n) + "/s"


def format_total(n: int) -> str:
    if n <= 0:
        return "—"
    if n < 1024:
        return f"{n} B"
    if n < 1024 ** 2:
        return f"{n / 1024:.1f} KB"
    if n < 1024 ** 3:
        return f"{n / 1024 ** 2:.2f} MB"
    return f"{n / 1024 ** 3:.2f} GB"


# ---------------------- Storage ----------------------

def load_store() -> dict:
    if SUB_FILE.exists():
        try:
            data = json.loads(SUB_FILE.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError
            data.setdefault("subscriptions", [])
            data.setdefault("last_id", None)
            for sub in data["subscriptions"]:
                sub.setdefault("id", uuid.uuid4().hex[:12])
                sub.setdefault("name", "ساب")
                sub.setdefault("url", "")
                sub.setdefault("servers", [])
                for srv in sub["servers"]:
                    if isinstance(srv, dict):
                        srv.setdefault("_latency", None)
                        srv.setdefault("_kind", "__untested__")
                        srv.setdefault("_reason", None)
                        srv.setdefault("_details", [])
            return data
        except Exception as e:
            print(f"[store] load failed: {e}")
    return {"subscriptions": [], "last_id": None}


def save_store(store: dict) -> None:
    """ذخیره اتمیک — اگه وسط نوشتن قطع برق شد، فایل قبلی سالم می‌مونه."""
    try:
        tmp = SUB_FILE.with_suffix(".json.tmp")
        tmp.write_text(
            json.dumps(store, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        tmp.replace(SUB_FILE)
    except Exception as e:
        print(f"[store] save failed: {e}")


def guess_name(url: str) -> str:
    try:
        host = urlparse(url).hostname
        if host:
            return host
    except Exception:
        pass
    return "ساب جدید"


class ConsumptionStore:
    def __init__(self, path: Path):
        self.path = path
        self.data: dict = {}
        self._load()

    def _load(self):
        if self.path.exists():
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    self.data = raw
            except Exception as e:
                print(f"[consumption] load failed: {e}")

    def _save(self):
        try:
            tmp = self.path.with_suffix(".json.tmp")
            tmp.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            tmp.replace(self.path)
        except Exception as e:
            print(f"[consumption] save failed: {e}")

    def get(self, key: str) -> dict:
        return self.data.get(key, {
            "total_up": 0, "total_down": 0,
            "first_seen": None, "last_seen": None,
            "sessions": [],
        })

    def total_bytes(self, key: str) -> int:
        s = self.get(key)
        return int(s.get("total_up", 0)) + int(s.get("total_down", 0))

    def add_session(self, key: str, up: int, down: int,
                    start_ts: float, end_ts: float, duration: int):
        if up <= 0 and down <= 0:
            return
        entry = self.get(key)
        entry["total_up"] = int(entry.get("total_up", 0)) + up
        entry["total_down"] = int(entry.get("total_down", 0)) + down
        entry["first_seen"] = entry.get("first_seen") or \
                              datetime.fromtimestamp(start_ts).isoformat(timespec="seconds")
        entry["last_seen"] = \
            datetime.fromtimestamp(end_ts).isoformat(timespec="seconds")
        sessions = entry.setdefault("sessions", [])
        sessions.append({
            "up": up, "down": down,
            "start": datetime.fromtimestamp(start_ts).isoformat(timespec="seconds"),
            "end": datetime.fromtimestamp(end_ts).isoformat(timespec="seconds"),
            "duration": int(duration),
        })
        if len(sessions) > 100:
            entry["sessions"] = sessions[-100:]
        self.data[key] = entry
        self._save()


# ---------------------- Helpers ----------------------

class NumericTreeItem(QTreeWidgetItem):
    def __init__(self, parent, strings, value=None):
        super().__init__(parent, strings)
        self._value = value

    def __lt__(self, other):
        if isinstance(other, NumericTreeItem):
            tree = self.treeWidget()
            if tree and tree.sortColumn() == 0:
                a, b = self._value, other._value
                if a is None and b is None:
                    return False
                if a is None:
                    return False
                if b is None:
                    return True
                return a < b
        return super().__lt__(other)


class SpeedChart(QWidget):
    def __init__(self, max_points: int = 60, palette: dict | None = None):
        super().__init__()
        self.max_points = max_points
        self.down_samples = [0] * max_points
        self.up_samples = [0] * max_points
        self.palette = palette or THEMES["neon_blue"]
        self.setMinimumHeight(76)
        self.setMaximumHeight(115)

    def set_palette(self, palette: dict):
        self.palette = palette
        self.update()

    def add_sample(self, up_speed: int, down_speed: int):
        self.down_samples.append(down_speed)
        self.up_samples.append(up_speed)
        if len(self.down_samples) > self.max_points:
            self.down_samples.pop(0)
            self.up_samples.pop(0)
        self.update()

    def reset(self):
        self.down_samples = [0] * self.max_points
        self.up_samples = [0] * self.max_points
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        w, h = self.width(), self.height()
        painter.fillRect(0, 0, w, h, QColor(self.palette["chart_bg"]))
        painter.setPen(QPen(QColor(self.palette["chart_border"]), 1))
        painter.drawRect(0, 0, w - 1, h - 1)
        n = len(self.down_samples)
        if n < 2 or w < 4:
            painter.end()
            return
        max_val = max(max(self.down_samples), max(self.up_samples), 1024)
        dx = w / (n - 1)
        inner_h = h - 6

        def draw_series(samples, fill_color, line_color):
            path = QPainterPath()
            path.moveTo(0, h)
            for i, v in enumerate(samples):
                x = i * dx
                y = h - (v / max_val) * inner_h
                path.lineTo(x, y)
            path.lineTo(w, h)
            path.closeSubpath()
            painter.fillPath(path, fill_color)

            line = QPainterPath()
            line.moveTo(0, h - (samples[0] / max_val) * inner_h)
            for i, v in enumerate(samples[1:], 1):
                x = i * dx
                y = h - (v / max_val) * inner_h
                line.lineTo(x, y)
            painter.setPen(QPen(line_color, 1.5))
            painter.drawPath(line)

        draw_series(self.down_samples, QColor(0, 230, 118, 65), QColor("#00e676"))   # سبز
        draw_series(self.up_samples, QColor(255, 145, 0, 65), QColor("#ff9100"))     # نارنجی

        painter.setPen(QColor(self.palette["chart_text"]))
        painter.drawText(10, 16, f"max {format_rate(int(max_val))}")
        painter.end()


def verify_xray():
    if not XRAY_EXE.exists():
        return False, "xray.exe پیدا نشد. از GitHub دانلود کن و کنار main.py بگذار."
    try:
        size = XRAY_EXE.stat().st_size
        with open(XRAY_EXE, "rb") as f:
            header = f.read(2)
    except Exception as e:
        return False, f"خطا در خواندن فایل: {e}"
    if header != b"MZ":
        return False, "xray.exe یک exe سالم نیست."
    if size < 5 * 1024 * 1024:
        return False, f"xray.exe حجمش فقط {size // 1024} KB است — خیلی کوچک است."
    return True, f"xray.exe سالم است ({size // 1024 // 1024} MB)"


# ---------------------- Flag prefetcher ----------------------

class FlagPrefetcher(QThread):
    finished_flags = pyqtSignal()

    def __init__(self, codes: list[str]):
        super().__init__()
        self.codes = list(codes)

    def run(self):
        for code in self.codes:
            if code:
                flags.ensure_flag(code)
        self.finished_flags.emit()


# ---------------------- Fetch worker ----------------------

class FetchWorker(QObject):
    done = pyqtSignal(list)
    error = pyqtSignal(str)


def start_fetch(url: str, worker: FetchWorker) -> threading.Thread:
    def _run():
        try:
            r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=25)
            r.raise_for_status()
            worker.done.emit(parse_subscription(r.text))
        except Exception as e:
            worker.error.emit(str(e))

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    return t


# ---------------------- Text direction helper ----------------------

_PERSIAN_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
_LATIN_RE = re.compile(r"[A-Za-z]")


def _is_rtl_text(text: str) -> bool:
    """True اگر متن عمدتاً فارسی/عربی باشد؛ متن انگلیسی (مثل ارورها) False می‌دهد."""
    fa = len(_PERSIAN_RE.findall(text or ""))
    en = len(_LATIN_RE.findall(text or ""))
    return fa > 0 and fa >= en


# ---------------------- Update checker ----------------------

def _version_tuple(text: str) -> list:
    return [int(n) for n in re.findall(r"\d+", text or "")[:4]] or [0]


def _is_newer(remote: str, local: str) -> bool:
    a, b = _version_tuple(remote), _version_tuple(local)
    n = max(len(a), len(b))
    a += [0] * (n - len(a))
    b += [0] * (n - len(b))
    return a > b


def parse_update_info(text: str) -> dict:
    """
    فرمت فایل version.txt روی گیت‌هاب:

        1.0.1
        download: https://github.com/DuckJust/DuckV2RayLite/releases   (اختیاری)
        - رفع باگ ...
        - تم‌های جدید ...

    خط اول شماره نسخه است، خط download اختیاری است و بقیه خطوط توضیح تغییرات.
    """
    lines = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    version = None
    url = ""
    notes = []
    for raw in lines:
        line = raw.strip()
        if version is None:
            if not line:
                continue
            m = re.search(r"\d+(?:\.\d+)*", line)
            if not m:
                raise ValueError("فرمت فایل نسخه نامعتبر است: خط اول باید شماره نسخه باشد")
            version = m.group(0)
            continue
        if line.lower().startswith(("download:", "url:", "link:")):
            cand = line.split(":", 1)[1].strip()
            parsed = urlparse(cand)
            if parsed.scheme in ("http", "https") and parsed.netloc:
                url = cand
            continue
        notes.append(raw.rstrip())
    if version is None:
        raise ValueError("فایل نسخه خالی است")
    return {"version": version, "url": url or RELEASES_URL, "notes": "\n".join(notes).strip()}


class UpdateWorker(QObject):
    done = pyqtSignal(dict)


def start_update_check(worker: UpdateWorker, manual: bool) -> threading.Thread:
    def _run():
        result = {"manual": manual, "ok": False}
        try:
            r = requests.get(
                UPDATE_INFO_URL,
                headers={"User-Agent": USER_AGENT, "Cache-Control": "no-cache"},
                timeout=(6, 10),
            )
            r.raise_for_status()
            r.encoding = "utf-8"
            result.update(parse_update_info(r.text[:20000]))
            result["ok"] = True
        except Exception as e:
            result["error"] = str(e)
        worker.done.emit(result)

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    return t


# ---------------------- Dialogs ----------------------

class AddSubDialog(QDialog):
    def __init__(self, parent=None, qss: str | None = None):
        super().__init__(parent)
        self.setStyleSheet(qss or get_theme_palette(load_settings()["theme"])["qss"])
        self.setWindowTitle("افزودن ساب‌سکریپشن")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setMinimumWidth(460)
        self.setLayoutDirection(Qt.RightToLeft)

        form = QFormLayout(self)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("اختیاری — اگر خالی باشد از دامنه استفاده می‌شود")
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com/sub/...")
        form.addRow("نام:", self.name_input)
        form.addRow("لینک:", self.url_input)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setText("افزودن")
        btns.button(QDialogButtonBox.Cancel).setText("انصراف")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        form.addRow(btns)

    def values(self):
        return self.name_input.text().strip(), self.url_input.text().strip()


class FetchDialog(QDialog):
    def __init__(self, title: str, url: str, parent=None, qss: str | None = None):
        super().__init__(parent)
        self.setStyleSheet(qss or get_theme_palette(load_settings()["theme"])["qss"])
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(380)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setLayoutDirection(Qt.RightToLeft)

        self.servers: list | None = None
        self.error_msg: str | None = None
        self._cancelled = False

        self.message = QLabel("در حال دریافت ساب‌سکریپشن...")
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(10)
        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: #ff6b8b; padding: 4px;")
        self.error_label.setWordWrap(True)
        self.error_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.error_label.hide()
        self.cancel_btn = QPushButton("انصراف")
        self.cancel_btn.clicked.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(self.message)
        layout.addWidget(self.progress)
        layout.addWidget(self.error_label)
        layout.addWidget(self.cancel_btn)

        self._worker = FetchWorker()
        self._worker.done.connect(self._on_success)
        self._worker.error.connect(self._on_error)
        self._thread = start_fetch(url, self._worker)

    def _on_success(self, servers):
        if self._cancelled:
            return
        self.servers = servers
        self.accept()

    def _on_error(self, msg):
        if self._cancelled:
            return
        self.error_msg = msg
        self.message.setText("خطا در بارگذاری سرور:")
        self.error_label.setText(msg)
        self.error_label.show()
        self.progress.hide()
        self.cancel_btn.setText("بستن")

    def reject(self):
        self._cancelled = True
        try:
            self._worker.done.disconnect(self._on_success)
            self._worker.error.disconnect(self._on_error)
        except Exception:
            pass
        super().reject()


class HistoryDialog(QDialog):
    def __init__(self, cfg: dict, entry: dict, parent=None, palette: dict | None = None):
        super().__init__(parent)
        pal = palette or get_theme_palette(load_settings()["theme"])
        self.setStyleSheet(pal["qss"])
        self.setWindowTitle(f"تاریخچه مصرف — {cfg.get('name', '')}")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setLayoutDirection(Qt.RightToLeft)
        self.setMinimumSize(560, 460)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        total_up = int(entry.get("total_up", 0))
        total_down = int(entry.get("total_down", 0))
        total = total_up + total_down
        first = entry.get("first_seen") or "—"
        last = entry.get("last_seen") or "—"
        session_count = len(entry.get("sessions", []))

        summary = QLabel(
            f"<div dir='rtl' style='font-size:13px; line-height:1.7; color:{pal['accent_bright']};'>"
            f"<b>کل مصرف:</b> {format_total(total)}<br>"
            f"<b>دانلود:</b> {format_total(total_down)} &nbsp;&nbsp;&nbsp; "
            f"<b>آپلود:</b> {format_total(total_up)}<br>"
            f"<b>اولین استفاده:</b> {first}<br>"
            f"<b>آخرین استفاده:</b> {last}<br>"
            f"<b>تعداد نشست‌ها:</b> {session_count}"
            f"</div>"
        )
        summary.setStyleSheet(
            f"padding: 12px; background: {pal['status_bg']}; border: 1px solid {pal['accent']}; border-radius: 6px;"
        )
        layout.addWidget(summary)

        layout.addWidget(QLabel("<b>نشست‌های اخیر:</b>"))

        table = QTreeWidget()
        table.setHeaderLabels(["شروع", "مدت", "دانلود", "آپلود"])
        h = table.header()
        h.setDefaultAlignment(Qt.AlignCenter)
        h.setSectionResizeMode(0, QHeaderView.Stretch)
        h.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        table.setEditTriggers(QTreeWidget.NoEditTriggers)
        table.setRootIsDecorated(False)
        table.setAlternatingRowColors(True)

        for s in reversed(entry.get("sessions", [])):
            item = QTreeWidgetItem(table)
            item.setText(0, s.get("start", "—"))
            item.setText(1, self._fmt_duration(int(s.get("duration", 0))))
            item.setText(2, format_total(int(s.get("down", 0))))
            item.setText(3, format_total(int(s.get("up", 0))))
            item.setTextAlignment(0, Qt.AlignCenter)

        layout.addWidget(table, 1)
        close_btn = QPushButton("بستن")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    @staticmethod
    def _fmt_duration(seconds: int) -> str:
        if seconds < 60:
            return f"{seconds} ثانیه"
        if seconds < 3600:
            return f"{seconds // 60} دقیقه"
        h = seconds // 3600
        m = (seconds % 3600) // 60
        return f"{h} ساعت {m} دقیقه"


class GlobalHistoryDialog(QDialog):
    def __init__(self, consumption_store: ConsumptionStore, parent=None, palette: dict | None = None):
        super().__init__(parent)
        pal = palette or get_theme_palette(load_settings()["theme"])
        self.setStyleSheet(pal["qss"])
        self.setWindowTitle("تاریخچه مصرف کل (همه سرورها)")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setLayoutDirection(Qt.RightToLeft)
        self.setMinimumSize(640, 500)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        total_up = 0
        total_down = 0
        for key, data in consumption_store.data.items():
            total_up += int(data.get("total_up", 0))
            total_down += int(data.get("total_down", 0))

        total = total_up + total_down

        summary = QLabel(
            f"<div dir='rtl' style='font-size:13px; line-height:1.7; color:{pal['accent_bright']};'>"
            f"<b>کل مصرف همه سرورها:</b> {format_total(total)}<br>"
            f"<b>کل دانلود:</b> {format_total(total_down)} &nbsp;&nbsp;&nbsp; "
            f"<b>کل آپلود:</b> {format_total(total_up)}<br>"
            f"<b>تعداد سرورهای دارای سابقه:</b> {len(consumption_store.data)}"
            f"</div>"
        )
        summary.setStyleSheet(
            f"padding: 12px; background: {pal['status_bg']}; border: 1px solid {pal['accent']}; border-radius: 6px;"
        )
        layout.addWidget(summary)

        layout.addWidget(QLabel("<b>تفکیک بر اساس سرور (بیشترین مصرف در بالا):</b>"))
        table = QTreeWidget()
        table.setHeaderLabels(["نام سرور", "دانلود", "آپلود", "کل مصرف"])
        h = table.header()
        h.setDefaultAlignment(Qt.AlignCenter)
        h.setSectionResizeMode(0, QHeaderView.Stretch)
        h.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        table.setEditTriggers(QTreeWidget.NoEditTriggers)
        table.setRootIsDecorated(False)
        table.setAlternatingRowColors(True)

        sorted_servers = []
        for key, data in consumption_store.data.items():
            up = int(data.get("total_up", 0))
            down = int(data.get("total_down", 0))
            sorted_servers.append((key, up, down, up + down))

        sorted_servers.sort(key=lambda x: x[3], reverse=True)

        for key, up, down, tot in sorted_servers:
            parts = key.split("|", 3)
            name = parts[3] if len(parts) >= 4 else key

            item = QTreeWidgetItem(table)
            item.setText(0, name)
            item.setText(1, format_total(down))
            item.setText(2, format_total(up))
            item.setText(3, format_total(tot))
            item.setTextAlignment(0, Qt.AlignCenter)

        layout.addWidget(table, 1)
        close_btn = QPushButton("بستن")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)


# ---------------------- Custom Title Bar ----------------------

class ClampedMenu(QMenu):
    """منویی که هیچ‌وقت از لبه‌ی چپ/راست پنجره اصلی بیرون نمی‌زند (حتی وقتی پنجره کوچک است)."""

    def __init__(self, title: str, window: QWidget):
        super().__init__(title, window)
        self._win = window

    def showEvent(self, event):
        super().showEvent(event)
        try:
            frame = self._win.frameGeometry()
            g = self.geometry()
            x = min(g.x(), frame.right() - g.width() + 1)
            x = max(x, frame.left())
            if x != g.x():
                self.move(x, g.y())
        except RuntimeError:
            pass


class CustomTitleBar(QWidget):
    def __init__(self, window: QWidget, title_text: str = "Duck V2ray — Lite"):
        super().__init__(window)
        self._win = window
        self._drag_pos: QPoint | None = None
        self.setFixedHeight(38)
        self.setLayoutDirection(Qt.RightToLeft)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.title_label = QLabel(title_text)
        self.title_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.title_label.setLayoutDirection(Qt.RightToLeft)

        # ترتیب استاندارد نوار عنوان ویندوز: بستن، بزرگ‌نمایی، کوچک‌نمایی
        self.close_btn = QPushButton("×")
        
        self.close_btn.setFixedSize(40, 38)
        self.close_btn.clicked.connect(self._win.close)

        self.max_btn = QPushButton("□")
        
        self.max_btn.setFixedSize(40, 38)
        self.max_btn.clicked.connect(self._toggle_maximize)

        self.min_btn = QPushButton("—")
        
        self.min_btn.setFixedSize(40, 38)
        self.min_btn.clicked.connect(self._win.showMinimized)

        layout.addWidget(self.close_btn)
        layout.addWidget(self.max_btn)
        layout.addWidget(self.min_btn)
        layout.addStretch(1)
        layout.addWidget(self.title_label)

    def _toggle_maximize(self):
        if self._win.isMaximized():
            self._win.showNormal()
        else:
            self._win.showMaximized()

    def apply_palette(self, palette: dict):
        accent = palette["accent"]
        bright = palette["accent_bright"]
        bg = palette["titlebar_bg"]
        border = palette["titlebar_border"]

        self.setStyleSheet(
            f"CustomTitleBar {{ background-color: {bg}; border-bottom: 1px solid {border}; }}"
        )
        self.title_label.setStyleSheet(
            f"background: transparent; color: {accent}; font-weight: bold; font-size: 10pt; padding: 2px 6px;"
        )

        common = (
            f"QPushButton {{ background-color: transparent; color: {bright}; "
            "border: none; border-radius: 0px; padding: 0px; margin: 0px; font-weight: bold; } "
            f"QPushButton:hover {{ background-color: {palette['connect_hover']}; color: #ffffff; }} "
            f"QPushButton:pressed {{ background-color: {accent}; color: #050a12; }}"
        )
        self.min_btn.setStyleSheet(common)
        self.max_btn.setStyleSheet(common)
        self.close_btn.setStyleSheet(
            "QPushButton { background-color: transparent; color: #ff99b3; border: none; "
            "border-radius: 0px; padding: 0px; margin: 0px; font-weight: bold; } "
            "QPushButton:hover { background-color: #c42b4d; color: #ffffff; } "
            "QPushButton:pressed { background-color: #ff2a5f; color: #ffffff; }"
        )
        self.min_btn.setIcon(make_neon_icon("win_min", bright, 13))
        self.max_btn.setIcon(make_neon_icon("win_max", bright, 13))
        self.close_btn.setIcon(make_neon_icon("win_close", "#ff99b3", 13))
        for button in (self.min_btn, self.max_btn, self.close_btn):
            button.setText("")
            button.setIconSize(QPixmap(13, 13).size())

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self._win.frameGeometry().topLeft()
            event.accept()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if (event.buttons() & Qt.LeftButton) and self._drag_pos is not None:
            self._win.move(event.globalPos() - self._drag_pos)
            event.accept()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)


# ---------------------- Core thread ----------------------

class CoreThread(QThread):
    started_ok = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, config: dict):
        super().__init__()
        self.config = config
        self.proc = None

    def run(self):
        kill_zombie_xray()

        try:
            self.proc = start_xray(self.config)
        except Exception as e:
            self.error.emit(str(e))
            return
        time.sleep(1.0)
        if self.proc.poll() is not None:
            self.error.emit("xray اجرا شد ولی فوراً بسته شد:\n" + read_log_tail())
            return
        self.started_ok.emit()
        self.proc.wait()

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(3)
            except Exception:
                self.proc.kill()


# ---------------------- Main window ----------------------

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Duck V2ray — Lite")

        w, h = 1100, 640
        self.setMinimumSize(1000, 500)
        self.resize(w, h)
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self._resize_margin = 7
        self._resize_edges = Qt.Edges()
        self._resize_start_pos = None
        self._resize_start_geometry = None
        self._native_resize_active = False

        screen = QApplication.primaryScreen().availableGeometry()
        frame_geom = self.frameGeometry()
        frame_geom.moveCenter(screen.center())
        self.move(frame_geom.topLeft())

        self.settings = load_settings()
        self.palette = get_theme_palette(self.settings["theme"])

        self.store = load_store()
        self.consumption = ConsumptionStore(CONSUMPTION_FILE)
        self.current_sub_id = None
        self.servers: list = []
        self._idx_to_item: dict[int, QTreeWidgetItem] = {}
        self._last_save_time: float = 0.0

        self.connected_key: str | None = None
        self.target_focus_key: str | None = self.settings.get("last_connected_server")
        self._current_session_key: str | None = None
        self._session_start_ts: float | None = None
        self._session_up = 0
        self._session_down = 0

        self.core_thread: CoreThread | None = None
        self.test_thread: TestAllThread | None = None
        self.one_thread: TestOneThread | None = None
        self.traffic_monitor: TrafficMonitor | None = None
        self.flag_prefetcher: FlagPrefetcher | None = None
        self._keep_alive = None
        self._update_worker = None
        self._update_busy = False
        self._update_dialog = None
        self._status_full_text = ""

        try:
            if has_backup():
                restore_backup()
        except Exception as e:
            print(f"[startup] restore failed: {e}")

        self._build_ui()
        # فریم بدون حاشیه است؛ فیلتر رویداد روی فرزندان اجازه تغییر اندازه از لبه‌ها را می‌دهد.
        self.installEventFilter(self)
        app = QApplication.instance()
        if app is not None:
            app.installEventFilter(self)
        self.apply_theme(self.settings["theme"], save=False)

        ok, msg = verify_xray()
        if not ok:
            self._set_status(f"⚠️ {msg}", is_error=True)

        self._populate_sub_list()
        if self.target_focus_key:
            from PyQt5.QtCore import QTimer
            QTimer.singleShot(0, lambda key=self.target_focus_key: self._focus_server_by_key(key))
        if self.sub_list.count() == 0:
            self._set_status("هنوز سابی اضافه نکردی — روی «افزودن ساب» بزن")
        self._schedule_update_check()

    def _resize_edges_at(self, global_pos):
        frame = self.frameGeometry()
        margin = self._resize_margin
        edges = Qt.Edges()
        if global_pos.x() <= frame.left() + margin:
            edges |= Qt.LeftEdge
        elif global_pos.x() >= frame.right() - margin:
            edges |= Qt.RightEdge
        if global_pos.y() <= frame.top() + margin:
            edges |= Qt.TopEdge
        elif global_pos.y() >= frame.bottom() - margin:
            edges |= Qt.BottomEdge
        return edges

    def _set_resize_cursor(self, edges):
        horizontal = bool(edges & (Qt.LeftEdge | Qt.RightEdge))
        vertical = bool(edges & (Qt.TopEdge | Qt.BottomEdge))
        if horizontal and vertical:
            if (edges & Qt.LeftEdge and edges & Qt.TopEdge) or (edges & Qt.RightEdge and edges & Qt.BottomEdge):
                self.setCursor(Qt.SizeFDiagCursor)
            else:
                self.setCursor(Qt.SizeBDiagCursor)
        elif horizontal:
            self.setCursor(Qt.SizeHorCursor)
        elif vertical:
            self.setCursor(Qt.SizeVerCursor)
        else:
            self.unsetCursor()

    def eventFilter(self, watched, event):
        # فقط رویدادهای پنجره اصلی و ویجت‌های داخل همان پنجره بررسی شوند.
        if isinstance(watched, QWidget):
            if watched is not self and watched.window() is not self:
                return super().eventFilter(watched, event)
        elif watched is not QApplication.instance():
            return super().eventFilter(watched, event)

        etype = event.type()

        if etype == QEvent.MouseButtonPress and event.button() == Qt.LeftButton:
            if self.isMaximized():
                return super().eventFilter(watched, event)

            edges = self._resize_edges_at(event.globalPos())
            if edges:
                # ابتدا از قابلیت native ویندوز/مدیر پنجره استفاده می‌کنیم؛
                # این روش از drag دستی قابل‌اعتمادتر است و از هر child widget هم کار می‌کند.
                try:
                    handle = self.windowHandle()
                    if handle is not None and hasattr(handle, "startSystemResize"):
                        if handle.startSystemResize(edges):
                            self._native_resize_active = True
                            event.accept()
                            return True
                except (TypeError, RuntimeError):
                    pass

                # جایگزین برای سیستم‌هایی که startSystemResize را پشتیبانی نمی‌کنند.
                self._native_resize_active = False
                self._resize_edges = edges
                self._resize_start_pos = event.globalPos()
                self._resize_start_geometry = self.geometry()
                event.accept()
                return True

        elif etype == QEvent.MouseMove:
            pos = event.globalPos()
            if (
                not self._native_resize_active
                and self._resize_start_pos is not None
                and (event.buttons() & Qt.LeftButton)
            ):
                delta = pos - self._resize_start_pos
                g = self._resize_start_geometry
                left, top, right, bottom = g.left(), g.top(), g.right(), g.bottom()

                if self._resize_edges & Qt.LeftEdge:
                    left = min(left + delta.x(), right - self.minimumWidth())
                if self._resize_edges & Qt.RightEdge:
                    right = max(right + delta.x(), left + self.minimumWidth() - 1)
                if self._resize_edges & Qt.TopEdge:
                    top = min(top + delta.y(), bottom - self.minimumHeight())
                if self._resize_edges & Qt.BottomEdge:
                    bottom = max(bottom + delta.y(), top + self.minimumHeight() - 1)

                self.setGeometry(left, top, right - left + 1, bottom - top + 1)
                event.accept()
                return True

            if not self.isMaximized() and self._resize_start_pos is None:
                self._set_resize_cursor(self._resize_edges_at(pos))

        elif etype == QEvent.MouseButtonRelease and event.button() == Qt.LeftButton:
            self._native_resize_active = False
            if self._resize_start_pos is not None:
                self._resize_start_pos = None
                self._resize_start_geometry = None
                self._resize_edges = Qt.Edges()
                event.accept()
                return True

        return super().eventFilter(watched, event)

    def _set_status(self, text: str, is_error=False, details: str | None = None):
        text = "" if text is None else str(text)
        self._status_full_text = details if details else text

        shown = text
        truncated = len(shown) > STATUS_MAX_CHARS
        if truncated:
            shown = shown[:STATUS_MAX_CHARS].rstrip() + "…"

        rtl = _is_rtl_text(text)
        direction = "rtl" if rtl else "ltr"
        align = "right" if rtl else "left"
        color = "#ff6b8b" if is_error else self.palette["status_fg"]
        safe = _html_escape(shown).replace("\n", "<br>")
        markup = (
            f'<div dir="{direction}" align="{align}" style="text-align: {align}; color: {color}; '
            f'font-family: Tahoma, Arial; font-size: 10pt;">{safe}</div>'
        )
        self.status.setAlignment((Qt.AlignRight if rtl else Qt.AlignLeft) | Qt.AlignVCenter)
        self.status.setText(markup)

        btn = getattr(self, "status_detail_btn", None)
        if btn is not None:
            btn.setVisible(bool(is_error or details or truncated or "\n" in text))

    def _show_status_details(self):
        self._show_error_dialog("جزئیات پیام", self._status_full_text or "")

    def _show_error_dialog(self, title, message):
        dlg = QDialog(self)
        dlg.setStyleSheet(self.palette["qss"])
        dlg.setWindowTitle(title)
        dlg.setWindowFlags(dlg.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        dlg.resize(600, 400)
        dlg.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout(dlg)
        layout.setSpacing(10)
        lbl = QLabel(
            "متن خطا در پایین نمایش داده شده است. می‌توانید آن را کپی کنید:\n(لاگ کامل در کنسول پایتون نیز ثبت شده است)")
        lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(lbl)

        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setPlainText(message)
        txt.setLayoutDirection(Qt.RightToLeft if _is_rtl_text(message) else Qt.LeftToRight)
        layout.addWidget(txt)

        copy_btn = QPushButton("کپی متن")

        def _copy():
            QApplication.clipboard().setText(message)
            copy_btn.setText("✓ کپی شد")

        copy_btn.clicked.connect(_copy)

        btn = QPushButton("بستن")
        btn.clicked.connect(dlg.accept)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        btn_row.addWidget(copy_btn)
        btn_row.addWidget(btn)
        layout.addLayout(btn_row)

        dlg.exec_()

    # ---------- Menus & Dropdown Theme ----------
    # ---------- Menus & Dropdown Theme ----------
    # ---------- Menus & Dropdown Theme ----------
    def _build_menu_bar(self):
        from PyQt5.QtWidgets import QToolButton

        self.menu_bar = QToolBar(self)
        self.menu_bar.setObjectName("mainActionToolbar")
        self.menu_bar.setLayoutDirection(Qt.RightToLeft)
        self.menu_bar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.menu_bar.setMovable(False)
        self.menu_bar.setFloatable(False)
        self.menu_bar.setIconSize(QPixmap(16, 16).size())
        self.menu_bar.setContentsMargins(6, 2, 6, 2)

        self.test_all_action = QAction("تست همه", self)
        
        self.test_all_action.triggered.connect(self.on_test_all)
        self.menu_bar.addAction(self.test_all_action)

        self.test_one_action = QAction("تست انتخاب شده", self)
        
        self.test_one_action.triggered.connect(self.on_test_selected)
        self.menu_bar.addAction(self.test_one_action)

        # این اکشن همچنان برای توقف تست فعال است، اما در ردیف اصلی نمایش داده نمی‌شود.
        self.stop_test_action = QAction("توقف تست جاری", self)
        
        self.stop_test_action.setEnabled(False)
        self.stop_test_action.triggered.connect(self.on_stop_test)

        self.history_action = QAction("تاریخچه مصرف", self)
        
        self.history_action.triggered.connect(self.on_show_history)
        self.menu_bar.addAction(self.history_action)

        self.global_history_action = QAction("تاریخچه مصرف کل", self)
        
        self.global_history_action.triggered.connect(self.on_show_global_history)
        self.menu_bar.addAction(self.global_history_action)

        self.menu_import_action = QAction("ایمپورت", self)
        
        self.menu_import_action.triggered.connect(self.on_import_txt)
        self.menu_bar.addAction(self.menu_import_action)

        self.menu_export_action = QAction("اکسپورت", self)
        
        self.menu_export_action.triggered.connect(self.on_export_txt)
        self.menu_bar.addAction(self.menu_export_action)

        self.update_action = QAction("بررسی آپدیت", self)
        
        self.update_action.triggered.connect(lambda: self.check_for_updates(manual=True))
        self.menu_bar.addAction(self.update_action)

        self.theme_menu = ClampedMenu("تم", self)
        self.theme_menu.setLayoutDirection(Qt.RightToLeft)
        self.theme_group = QActionGroup(self)
        self.theme_group.setExclusive(True)
        self._theme_actions: dict[str, QAction] = {}

        for key, info in THEMES.items():
            act = QAction(f"تم {info['title']}", self)
            act.setCheckable(True)
            act.setChecked(key == self.settings["theme"])
            act.triggered.connect(lambda checked, k=key: self.apply_theme(k, save=True))
            self.theme_group.addAction(act)
            self.theme_menu.addAction(act)
            self._theme_actions[key] = act

        self.theme_btn = QToolButton(self.menu_bar)
        self.theme_btn.setText("تم")
        
        self.theme_btn.setMenu(self.theme_menu)
        self.theme_btn.setPopupMode(QToolButton.InstantPopup)
        self.theme_btn.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.theme_btn.setIconSize(QPixmap(16, 16).size())
        self.menu_bar.addWidget(self.theme_btn)

    def apply_theme(self, theme_key: str, save: bool = True):
        if theme_key not in THEMES:
            theme_key = "neon_blue"

        self.settings["theme"] = theme_key
        self.palette = THEMES[theme_key]
        if save:
            save_settings(self.settings)

        full_qss = self.palette["qss"] + _scrollbar_qss(self.palette)
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(full_qss)
        else:
            self.setStyleSheet(full_qss)
        for k, act in self._theme_actions.items():
            act.setChecked(k == theme_key)

        accent = self.palette["accent"]
        soft = self.palette["accent_soft"]
        bright = self.palette["accent_bright"]
        icon_size = 15

        self.title_bar.apply_palette(self.palette)
        self.title_bar.max_btn.setIcon(make_neon_icon("win_max", bright, 13))

        self.theme_menu.setIcon(make_neon_icon("theme", accent, icon_size))
        self.theme_btn.setIcon(make_neon_icon("theme", accent, icon_size))
        self.menu_bar.setStyleSheet(
            f"QToolBar#mainActionToolbar {{ background-color: {self.palette['titlebar_bg']}; "
            f"border-bottom: 1px solid {self.palette['titlebar_border']}; spacing: 6px; padding: 3px 6px; }}"
            f"QToolBar#mainActionToolbar QToolButton {{ background: transparent; color: {bright}; "
            f"border: 1px solid transparent; border-radius: 5px; padding: 5px 10px; margin: 0 2px; }}"
            f"QToolBar#mainActionToolbar QToolButton:hover {{ background-color: {self.palette['connect_hover']}; "
            f"color: #ffffff; border: 1px solid {accent}; }}"
            f"QToolBar#mainActionToolbar QToolButton:pressed {{ background-color: {self.palette['connected_bg']}; "
            f"color: {accent}; }}"
            f"QToolBar#mainActionToolbar QToolButton:disabled {{ color: #42617d; }}"
            f"QToolBar#mainActionToolbar QToolButton::menu-indicator {{ subcontrol-position: left center; "
            f"padding-left: 4px; }}"
        )
        self.test_all_action.setIcon(make_neon_icon("play_all", accent, icon_size))
        self.test_one_action.setIcon(make_neon_icon("play_one", soft, icon_size))
        self.stop_test_action.setIcon(make_neon_icon("stop_test", "#ff85a1", icon_size))
        self.history_action.setIcon(make_neon_icon("history", bright, icon_size))
        self.global_history_action.setIcon(make_neon_icon("globe", bright, icon_size))
        self.menu_import_action.setIcon(make_neon_icon("import_icon", bright, icon_size))
        self.menu_export_action.setIcon(make_neon_icon("export_icon", bright, icon_size))
        self.update_action.setIcon(make_neon_icon("import_icon", accent, icon_size))

        for k, act in self._theme_actions.items():
            col = THEMES[k]["accent"] if k == theme_key else bright
            act.setIcon(make_neon_icon("theme", col, icon_size))

        self.delete_selected_btn.setIcon(make_neon_icon("trash", bright, icon_size))
        self.expand_all_btn.setIcon(make_neon_icon("expand", bright, icon_size))
        self.collapse_all_btn.setIcon(make_neon_icon("collapse", bright, icon_size))

        self.connect_btn.setIcon(make_neon_icon("bolt", accent, 17))
        self.connect_btn.setStyleSheet(
            f"QPushButton {{ background-color: {self.palette['connect_bg']}; color: {accent}; border: 1px solid {accent}; padding: 8px 16px; font-size: 10pt; }}"
            f"QPushButton:hover {{ background-color: {self.palette['connect_hover']}; color: #ffffff; }}"
            "QPushButton:disabled { background-color: #081322; color: #42617d; border: 1px solid #122840; }"
        )
        self.disconnect_btn.setIcon(make_neon_icon("stop_conn", bright, 16))

        self.add_sub_btn.setIcon(make_neon_icon("plus", accent, icon_size))
        self.refresh_sub_btn.setIcon(make_neon_icon("refresh", bright, icon_size))
        self.delete_sub_btn.setIcon(make_neon_icon("trash", bright, icon_size))
        self.about_btn.setIcon(make_neon_icon("info", accent, icon_size))

        self.sidebar_label.setStyleSheet(f"font-weight: bold; color: {accent}; padding: 6px 4px;")
        self.speed_chart.set_palette(self.palette)
        self.speed_label.setStyleSheet(
            f"font-family: Consolas, monospace; font-size: 13px; font-weight: bold; color: {soft}; padding: 4px 8px;"
        )
        self.total_label.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {accent}; padding: 4px 8px;")
        self.breakdown_label.setStyleSheet(
            f"font-family: Consolas, monospace; color: {bright}; padding: 2px 8px 4px 8px;"
        )
        self.status.setStyleSheet(
            f"padding: 8px 10px; background:{self.palette['status_bg']}; border: 1px solid {self.palette['status_border']}; border-radius: 5px;"
        )
        self._update_connection_colors()

    # ---------- UI ----------
    def _build_ui(self):
        self.title_bar = CustomTitleBar(self, "Duck V2ray — Lite")
        self._build_menu_bar()

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["پینگ", "نوع", "نام / سرویس", "آدرس", "پورت", "کل مصرف"])
        h = self.tree.header()
        h.setDefaultAlignment(Qt.AlignCenter)
        h.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(2, QHeaderView.Stretch)
        h.setSectionResizeMode(3, QHeaderView.Stretch)
        h.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.tree.setSelectionBehavior(QTreeWidget.SelectRows)
        self.tree.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.tree.setEditTriggers(QTreeWidget.NoEditTriggers)
        self.tree.setSortingEnabled(True)
        self.tree.setAlternatingRowColors(True)
        self.tree.doubleClicked.connect(self.on_row_double_click)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.on_tree_context_menu)

        icon_size = 15

        self.delete_selected_btn = QPushButton("حذف انتخاب‌شده‌ها")
        
        self.delete_selected_btn.setIconSize(QPixmap(icon_size, icon_size).size())

        self.show_all_sites_cb = QCheckBox("نمایش همه سایت‌های تست‌شده (حتی ناموفق‌ها)")
        self.show_all_sites_cb.setChecked(False)
        self.show_all_sites_cb.stateChanged.connect(self._populate_tree)

        self.expand_all_btn = QPushButton("باز کردن همه")
        
        self.expand_all_btn.setIconSize(QPixmap(icon_size, icon_size).size())
        self.expand_all_btn.clicked.connect(self.tree.expandAll)

        self.collapse_all_btn = QPushButton("بستن همه")
        
        self.collapse_all_btn.setIconSize(QPixmap(icon_size, icon_size).size())
        self.collapse_all_btn.clicked.connect(self.tree.collapseAll)

        self.connect_btn = QPushButton("اتصال")
        
        self.connect_btn.setIconSize(QPixmap(17, 17).size())

        self.disconnect_btn = QPushButton("قطع")
        
        self.disconnect_btn.setIconSize(QPixmap(16, 16).size())
        self.disconnect_btn.setEnabled(False)

        self.speed_chart = SpeedChart(max_points=60, palette=self.palette)
        self.speed_label = QLabel("↓ 0 B/s    ↑ 0 B/s")
        
        self.total_label = QLabel("مصرف کل این نشست:  0 B")
      
        self.breakdown_label = QLabel("↓ 0 B    ↑ 0 B")
        

        self.status_detail_btn = QPushButton("جزئیات")
        
        self.status_detail_btn.setFixedHeight(42)
        self.status_detail_btn.setVisible(False)
        self.status_detail_btn.clicked.connect(self._show_status_details)

        self.status = QLabel("")
        self.status.setFixedHeight(42)
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.RichText)
        self.status.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._set_status("آماده")

        table_toolbar = QHBoxLayout()
        table_toolbar.setSpacing(8)
        table_toolbar.setContentsMargins(2, 4, 2, 4)
        table_toolbar.addWidget(self.show_all_sites_cb)
        table_toolbar.addStretch(1)
        table_toolbar.addWidget(self.delete_selected_btn)
        table_toolbar.addWidget(self.expand_all_btn)
        table_toolbar.addWidget(self.collapse_all_btn)

        conn_row = QHBoxLayout()
        conn_row.setSpacing(10)
        conn_row.setContentsMargins(2, 4, 2, 4)
        conn_row.addWidget(self.connect_btn)
        conn_row.addWidget(self.disconnect_btn)

        main_col = QVBoxLayout()
        main_col.setSpacing(8)
        main_col.setContentsMargins(4, 4, 4, 4)
        main_col.addWidget(self.tree, 1)
        main_col.addLayout(table_toolbar)
        main_col.addLayout(conn_row)
        main_col.addWidget(self.speed_chart)
        main_col.addWidget(self.speed_label)
        main_col.addWidget(self.total_label)
        main_col.addWidget(self.breakdown_label)
        status_row = QHBoxLayout()
        status_row.setSpacing(6)
        status_row.setContentsMargins(0, 0, 0, 0)
        status_row.addWidget(self.status_detail_btn)
        status_row.addWidget(self.status, 1)
        main_col.addLayout(status_row)

        self.sidebar_label = QLabel("ساب‌سکریپشن‌ها")
        self.sub_list = QListWidget()
        self.sub_list.setMinimumWidth(235)
        self.sub_list.setMaximumWidth(305)

        self.add_sub_btn = QPushButton("افزودن ساب")
        
        self.add_sub_btn.setIconSize(QPixmap(icon_size, icon_size).size())

        self.refresh_sub_btn = QPushButton("به‌روزرسانی ساب")
        
        self.refresh_sub_btn.setIconSize(QPixmap(icon_size, icon_size).size())

        self.delete_sub_btn = QPushButton("حذف ساب")
        
        self.delete_sub_btn.setIconSize(QPixmap(icon_size, icon_size).size())

        self.refresh_sub_btn.setEnabled(False)
        self.delete_sub_btn.setEnabled(False)

        self.about_btn = QPushButton("درباره ما")
        
        self.about_btn.setIconSize(QPixmap(icon_size, icon_size).size())
        self.about_btn.clicked.connect(self.on_about)

        row2 = QHBoxLayout()
        row2.setSpacing(8)
        row2.addWidget(self.refresh_sub_btn)
        row2.addWidget(self.delete_sub_btn)

        sidebar = QVBoxLayout()
        sidebar.setSpacing(8)
        sidebar.setContentsMargins(4, 4, 4, 4)
        sidebar.addWidget(self.sidebar_label)
        sidebar.addWidget(self.sub_list, 1)
        sidebar.addWidget(self.add_sub_btn)
        sidebar.addLayout(row2)
        sidebar.addWidget(self.about_btn)

        content_row = QHBoxLayout()
        content_row.setSpacing(12)
        content_row.setContentsMargins(4, 4, 4, 4)
        content_row.addLayout(main_col, 1)
        content_row.addLayout(sidebar, 0)

        body_layout = QVBoxLayout()
        body_layout.setSpacing(6)
        body_layout.setContentsMargins(10, 8, 10, 10)
        body_layout.addLayout(content_row, 1)

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)
        outer_layout.addWidget(self.title_bar)
        outer_layout.addWidget(self.menu_bar)        # ← منوبار به عنوان ویجت اضافه شود
        outer_layout.addLayout(body_layout, 1)

        self.sub_list.currentItemChanged.connect(self.on_sub_item_changed)
        self.add_sub_btn.clicked.connect(self.on_add_sub)
        self.refresh_sub_btn.clicked.connect(self.on_refresh_sub)
        self.delete_sub_btn.clicked.connect(self.on_delete_sub)
        self.delete_selected_btn.clicked.connect(self.on_delete_selected_servers)
        self.connect_btn.clicked.connect(self.on_connect)
        self.disconnect_btn.clicked.connect(self.on_disconnect)

    def _get_flag_icon(self, cfg: dict) -> QIcon | None:
        code = cfg.get("_country")
        if code is None:
            code = flags.detect_country_code(cfg.get("name", ""))
            cfg["_country"] = code
        if not code:
            return None
        path = flags.flag_path(code)
        if not (path.exists() and path.stat().st_size > 200):
            return None
        pix = QPixmap(str(path))
        if pix.isNull():
            return None
        pix = pix.scaledToHeight(20, Qt.SmoothTransformation)
        return QIcon(pix)

    def _prefetch_missing_flags(self):
        codes = set()
        for cfg in self.servers:
            code = cfg.get("_country")
            if code and not flags.flag_path(code).exists():
                codes.add(code)
        if not codes:
            return
        if self.flag_prefetcher is not None and self.flag_prefetcher.isRunning():
            return
        self.flag_prefetcher = FlagPrefetcher(sorted(codes))
        self.flag_prefetcher.finished_flags.connect(self._refresh_flag_icons)
        self.flag_prefetcher.start()

    def _refresh_flag_icons(self):
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            idx = item.data(0, Qt.UserRole)
            if idx is None or idx >= len(self.servers):
                continue
            cfg = self.servers[idx]
            icon = self._get_flag_icon(cfg)
            if icon is not None:
                item.setIcon(2, icon)

    def _populate_sub_list(self):
        self.sub_list.blockSignals(True)
        self.sub_list.clear()
        for sub in self.store["subscriptions"]:
            count = len(sub.get("servers", []))
            item = QListWidgetItem(f"{sub['name']}   ·  {count} سرور")
            item.setData(Qt.UserRole, sub["id"])
            item.setToolTip(sub.get("url", ""))
            self.sub_list.addItem(item)
        self.sub_list.blockSignals(False)

        target_id = (
            self.current_sub_id
            or self.settings.get("last_connected_sub_id")
            or self.store.get("last_id")
        )
        selected_row = -1
        for i in range(self.sub_list.count()):
            if self.sub_list.item(i).data(Qt.UserRole) == target_id:
                selected_row = i
                break
        if selected_row < 0 and self.sub_list.count() > 0:
            selected_row = 0

        if selected_row >= 0:
            self.sub_list.setCurrentRow(selected_row)
            self.on_sub_item_changed(self.sub_list.item(selected_row), None)
        else:
            self.servers = []
            self._populate_tree()

    def _current_sub(self) -> dict | None:
        if self.current_sub_id is None:
            return None
        for s in self.store["subscriptions"]:
            if s["id"] == self.current_sub_id:
                return s
        return None

    def _select_sub(self, sub_id: str):
        sub = next(
            (s for s in self.store["subscriptions"] if s["id"] == sub_id),
            None,
        )
        if sub is None:
            self.current_sub_id = None
            self.servers = []
            self._populate_tree()
            return
        self.current_sub_id = sub_id
        self.store["last_id"] = sub_id
        save_store(self.store)
        self.servers = sub.setdefault("servers", [])
        self._populate_tree()
        self._set_status(f"«{sub['name']}» — {len(self.servers)} سرور")
        self.refresh_sub_btn.setEnabled(True)
        self.delete_sub_btn.setEnabled(True)

    def on_sub_item_changed(self, current, previous):
        if current is None:
            return
        sub_id = current.data(Qt.UserRole)
        if sub_id == self.current_sub_id:
            return
        self._select_sub(sub_id)

    def on_add_sub(self):
        dlg = AddSubDialog(self, qss=self.palette["qss"])
        if dlg.exec_() != QDialog.Accepted:
            return
        name, url = dlg.values()
        if not url:
            self._set_status("لینک ساب را وارد کنید", is_error=True)
            return
        if not name:
            name = guess_name(url)

        fetch_dlg = FetchDialog("دریافت ساب‌سکریپشن", url, self, qss=self.palette["qss"])
        result = fetch_dlg.exec_()
        self._keep_alive = fetch_dlg

        if result != QDialog.Accepted or fetch_dlg.servers is None:
            if fetch_dlg.error_msg:
                self._set_status(f"خطای دریافت ساب: {fetch_dlg.error_msg}", is_error=True)
            else:
                self._set_status("دریافت ساب لغو شد", is_error=True)
            return

        servers = fetch_dlg.servers
        sub = {
            "id": uuid.uuid4().hex[:12],
            "name": name,
            "url": url,
            "servers": servers,
        }
        self.store["subscriptions"].append(sub)
        self.store["last_id"] = sub["id"]
        save_store(self.store)
        self.current_sub_id = None
        self._populate_sub_list()
        self._set_status(f"«{name}» با {len(servers)} سرور اضافه شد")

    def on_refresh_sub(self):
        sub = self._current_sub()
        if sub is None or not sub.get("url"):
            self._set_status("این ساب لینک ندارد", is_error=True)
            return

        fetch_dlg = FetchDialog(f"به‌روزرسانی «{sub['name']}»", sub["url"], self, qss=self.palette["qss"])
        result = fetch_dlg.exec_()
        self._keep_alive = fetch_dlg

        if result != QDialog.Accepted or fetch_dlg.servers is None:
            if fetch_dlg.error_msg:
                self._set_status(f"خطای به‌روزرسانی: {fetch_dlg.error_msg}", is_error=True)
            else:
                self._set_status("به‌روزرسانی لغو شد", is_error=True)
            return

        new_servers = fetch_dlg.servers
        old_by_key = {self._server_key(s): s for s in sub.get("servers", [])}
        merged = []
        preserved = 0
        for new_srv in new_servers:
            key = self._server_key(new_srv)
            if key in old_by_key:
                old = old_by_key[key]
                for field in (*TEST_RESULT_FIELDS, "_country"):
                    if field in old:
                        new_srv[field] = old[field]
                preserved += 1
            merged.append(new_srv)

        sub["servers"] = merged
        self.store["last_id"] = sub["id"]
        save_store(self.store)
        self.current_sub_id = None
        self._populate_sub_list()
        self._set_status(
            f"«{sub['name']}» به‌روزرسانی شد — {len(merged)} سرور "
            f"({preserved} نتیجه تست حفظ شد)"
        )

    def on_delete_sub(self):
        sub = self._current_sub()
        if sub is None:
            return
        msg = QMessageBox(self)
        msg.setStyleSheet(self.palette["qss"])
        msg.setWindowFlags(msg.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        msg.setWindowTitle("حذف ساب")
        msg.setText(
            f"ساب «{sub['name']}» با {len(sub.get('servers', []))} سرور حذف شود؟\n(تاریخچه مصرف سرورها حفظ می‌شود)")
        msg.setIcon(QMessageBox.Question)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setDefaultButton(QMessageBox.No)
        if msg.exec_() != QMessageBox.Yes:
            return

        self.store["subscriptions"] = [
            s for s in self.store["subscriptions"] if s["id"] != sub["id"]
        ]
        if self.store.get("last_id") == sub["id"]:
            self.store["last_id"] = None
        save_store(self.store)
        self.current_sub_id = None
        self.servers = []
        self.refresh_sub_btn.setEnabled(False)
        self.delete_sub_btn.setEnabled(False)
        self._populate_sub_list()
        if self.sub_list.count() == 0:
            self._populate_tree()
            self._set_status("همه ساب‌ها حذف شدند")

    # ---------- Multi-Select & Import / Export TXT ----------
    def _selected_server_indices(self) -> list[int]:
        indices = set()
        for item in self.tree.selectedItems():
            top = item.parent() if item.parent() else item
            idx = top.data(0, Qt.UserRole)
            if isinstance(idx, int) and 0 <= idx < len(self.servers):
                indices.add(idx)
        return sorted(indices)

    def on_delete_selected_servers(self):
        indices = self._selected_server_indices()
        if not indices:
            self._set_status("حداقل یک کانفیگ را برای حذف انتخاب کنید", is_error=True)
            return

        sub = self._current_sub()
        if sub is None:
            return

        msg = QMessageBox(self)
        msg.setStyleSheet(self.palette["qss"])
        msg.setWindowFlags(msg.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        msg.setWindowTitle("حذف کانفیگ‌های انتخاب‌شده")
        msg.setText(f"{len(indices)} کانفیگ انتخاب‌شده حذف شوند؟ بقیه کانفیگ‌ها باقی می‌مانند.")
        msg.setIcon(QMessageBox.Question)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setDefaultButton(QMessageBox.No)
        if msg.exec_() != QMessageBox.Yes:
            return

        remove_set = set(indices)
        remaining = [cfg for i, cfg in enumerate(self.servers) if i not in remove_set]
        sub["servers"] = remaining
        self.servers = remaining
        save_store(self.store)
        self._populate_tree()
        self._populate_sub_list()
        self._set_status(f"{len(remove_set)} کانفیگ حذف شد — {len(remaining)} کانفیگ باقی ماند")

    def on_export_txt(self):
        indices = self._selected_server_indices()
        target_servers = [self.servers[i] for i in indices] if indices else list(self.servers)
        if not target_servers:
            self._set_status("کانفیگی برای اکسپورت وجود ندارد", is_error=True)
            return

        sub = self._current_sub()
        default_name = f"{sub['name'] if sub else 'configs'}_selected.txt" if indices else f"{sub['name'] if sub else 'configs'}.txt"
        default_path = str(Path(__file__).parent / default_name)

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "ذخیره فایل کانفیگ‌ها در پوشه دلخواه",
            default_path,
            "Text Files (*.txt);;All Files (*)",
        )
        if not file_path:
            return

        out_path = Path(file_path)
        if out_path.suffix.lower() != ".txt":
            out_path = out_path.with_suffix(".txt")

        lines = []
        skipped = 0
        for cfg in target_servers:
            uri = config_to_uri(cfg)
            if uri:
                lines.append(uri)
            else:
                skipped += 1

        if not lines:
            self._set_status("هیچ کانفیگ قابل تبدیلی برای ذخیره پیدا نشد", is_error=True)
            return

        try:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        except Exception as e:
            self._set_status(f"خطا در ذخیره فایل TXT: {e}", is_error=True)
            return

        scope_msg = f"{len(lines)} کانفیگ انتخاب‌شده" if indices else f"همه {len(lines)} کانفیگ ساب"
        extra = f" ({skipped} مورد نامعتبر رد شد)" if skipped else ""
        self._set_status(f"{scope_msg} در «{out_path.name}» ذخیره شد{extra}")

    def on_import_txt(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "انتخاب فایل TXT کانفیگ‌ها",
            str(Path(__file__).parent),
            "Text Files (*.txt);;All Files (*)",
        )
        if not file_path:
            return

        try:
            raw_text = Path(file_path).read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            self._set_status(f"خطا در خواندن فایل TXT: {e}", is_error=True)
            return

        imported = parse_subscription(raw_text)
        if not imported:
            self._set_status("هیچ کانفیگ معتبر (vmess/vless/trojan/ss) در فایل یافت نشد", is_error=True)
            return

        sub = self._current_sub()
        if sub is None:
            sub = {
                "id": uuid.uuid4().hex[:12],
                "name": Path(file_path).stem or "ایمپورت TXT",
                "url": "",
                "servers": [],
            }
            self.store["subscriptions"].append(sub)
            self.store["last_id"] = sub["id"]

        existing_keys = {self._server_key(s) for s in sub.get("servers", [])}
        added = 0
        for cfg in imported:
            k = self._server_key(cfg)
            if k not in existing_keys:
                sub.setdefault("servers", []).append(cfg)
                existing_keys.add(k)
                added += 1

        save_store(self.store)
        self.servers = sub["servers"]
        self._populate_tree()
        self._populate_sub_list()
        self._set_status(f"{added} کانفیگ جدید از «{Path(file_path).name}» اضافه شد")

    # ---------- Tree ----------
    def _server_key(self, cfg: dict) -> str:
        return f"{cfg['type']}|{cfg['address']}|{cfg['port']}|{cfg['name']}"

    def _ping_color(self, cfg: dict):
        kind = cfg.get("_kind", "__untested__")
        lat = cfg.get("_latency")
        if kind == "__untested__":
            return QColor("#66b2e6")
        if kind == "fail" or lat is None:
            return QColor("#64748b")
        if kind == "tcp":
            return QColor("#fb923c")
        if lat < 200:
            return QColor("#00f5a0")
        if lat < 500:
            return QColor("#38bdf8")
        if lat < 1000:
            return QColor("#facc15")
        return QColor("#fb7185")

    def _ping_text_and_value(self, cfg: dict):
        kind = cfg.get("_kind", "__untested__")
        lat = cfg.get("_latency")
        if kind == "__untested__":
            return "–", None
        if kind == "fail" or lat is None:
            return "×", None
        if kind == "http":
            return f"{lat} ms", lat
        if kind == "tcp":
            return f"{lat} ms (TCP)", 2_000_000 + lat
        return "–", None

    def _add_children_to_item(self, item: QTreeWidgetItem, cfg: dict):
        item.takeChildren()
        details = cfg.get("_details", [])
        show_all = self.show_all_sites_cb.isChecked()

        for site in details:
            ms = site.get("ms")
            if ms is not None or show_all:
                if ms is not None:
                    child = NumericTreeItem(item, [f"{ms} ms", "", f"✅ {site['name']}", "", "", ""], ms)
                    child.setForeground(0, QColor("#00f5a0"))
                    child.setForeground(2, QColor("#00f5a0"))
                else:
                    err = site.get("err", "failed")
                    child = NumericTreeItem(item, ["×", "", f"❌ {site['name']} ({err})", "", "", ""], None)
                    child.setForeground(0, QColor("#fb7185"))
                    child.setForeground(2, QColor("#fb7185"))

                child.setTextAlignment(0, Qt.AlignCenter)
                child.setTextAlignment(2, Qt.AlignCenter)

    def _update_tree_item(self, idx: int):
        item = self._idx_to_item.get(idx)
        if item is None:
            return
        cfg = self.servers[idx]
        text, val = self._ping_text_and_value(cfg)
        item.setText(0, text)
        if isinstance(item, NumericTreeItem):
            item._value = val

        is_connected = (self.connected_key is not None and self._server_key(cfg) == self.connected_key)
        if is_connected:
            for col in range(6):
                item.setBackground(col, QColor(self.palette["connected_bg"]))
                item.setForeground(col, QColor(self.palette["connected_fg"]))
        else:
            for col in range(6):
                item.setBackground(col, QColor(0, 0, 0, 0))
                item.setForeground(col, QColor("#dff2ff"))
            item.setForeground(0, self._ping_color(cfg))

        self._add_children_to_item(item, cfg)

    def _update_connection_colors(self):
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            idx = item.data(0, Qt.UserRole)
            if idx is None or idx >= len(self.servers):
                continue
            cfg = self.servers[idx]
            is_connected = (self.connected_key is not None and self._server_key(cfg) == self.connected_key)
            if is_connected:
                for col in range(6):
                    item.setBackground(col, QColor(self.palette["connected_bg"]))
                    item.setForeground(col, QColor(self.palette["connected_fg"]))
            else:
                for col in range(6):
                    item.setBackground(col, QColor(0, 0, 0, 0))
                    item.setForeground(col, QColor("#dff2ff"))
                item.setForeground(0, self._ping_color(cfg))

    def _update_total_column(self):
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            idx = item.data(0, Qt.UserRole)
            if idx is None or idx >= len(self.servers):
                continue
            cfg = self.servers[idx]
            total = self.consumption.total_bytes(self._server_key(cfg))
            item.setText(5, format_total(total) if total > 0 else "—")

    def _focus_server_by_key(self, key: str | None):
        if not key:
            return
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            idx = item.data(0, Qt.UserRole)
            if isinstance(idx, int) and 0 <= idx < len(self.servers):
                if self._server_key(self.servers[idx]) == key:
                    self.tree.setCurrentItem(item)
                    self.tree.scrollToItem(item, QTreeWidget.PositionAtCenter)
                    break

    def _populate_tree(self):
        selected_key = None
        cur = self._current_server()
        if cur is not None:
            selected_key = self._server_key(cur[0])
        elif self.target_focus_key:
            selected_key = self.target_focus_key

        self.tree.setSortingEnabled(False)
        self.tree.clear()
        self._idx_to_item = {}
        matched_item = None

        for idx, cfg in enumerate(self.servers):
            text, val = self._ping_text_and_value(cfg)
            item = NumericTreeItem(self.tree,
                                   [text, cfg["type"].upper(), cfg["name"],
                                    cfg["address"], str(cfg["port"]), ""], val)
            item.setData(0, Qt.UserRole, idx)
            self._idx_to_item[idx] = item

            icon = self._get_flag_icon(cfg)
            if icon:
                item.setIcon(2, icon)

            total = self.consumption.total_bytes(self._server_key(cfg))
            item.setText(5, format_total(total) if total > 0 else "—")

            for col in range(6):
                item.setTextAlignment(col, Qt.AlignCenter)

            is_connected = (self.connected_key is not None and self._server_key(cfg) == self.connected_key)
            if is_connected:
                for col in range(6):
                    item.setBackground(col, QColor(self.palette["connected_bg"]))
                    item.setForeground(col, QColor(self.palette["connected_fg"]))
            else:
                item.setForeground(0, self._ping_color(cfg))

            self._add_children_to_item(item, cfg)

            if selected_key is not None and self._server_key(cfg) == selected_key:
                matched_item = item

        self.tree.setSortingEnabled(True)
        self.tree.sortItems(0, Qt.AscendingOrder)

        if matched_item is not None:
            self.tree.setCurrentItem(matched_item)
            self.tree.scrollToItem(matched_item, QTreeWidget.PositionAtCenter)

        self._prefetch_missing_flags()

    def _current_server(self):
        item = self.tree.currentItem()
        if not item:
            return None
        if item.parent():
            item = item.parent()
        idx = item.data(0, Qt.UserRole)
        if idx is None or idx >= len(self.servers):
            return None
        return self.servers[idx], idx

    def on_row_double_click(self, index):
        item = self.tree.itemFromIndex(index)
        if not item:
            return
        self.tree.setCurrentItem(item)
        cur = self._current_server()
        if cur is None:
            return
        cfg, _ = cur
        dlg = HistoryDialog(cfg, self.consumption.get(self._server_key(cfg)), self, palette=self.palette)
        dlg.exec_()

    def on_tree_context_menu(self, pos):
        item = self.tree.itemAt(pos)
        if not item:
            return
        if item not in self.tree.selectedItems():
            self.tree.setCurrentItem(item)
        cur = self._current_server()
        if cur is None:
            return
        cfg, _ = cur
        selected_indices = self._selected_server_indices()

        menu = QMenu(self)
        test_action = menu.addAction("تست مجدد")
        history_action = menu.addAction("تاریخچه مصرف")
        export_sel_action = menu.addAction(f"اکسپورت انتخاب‌شده‌ها ({len(selected_indices)}) به TXT")
        menu.addSeparator()
        if len(selected_indices) > 1:
            remove_action = menu.addAction(f"حذف {len(selected_indices)} کانفیگ انتخاب‌شده")
        else:
            remove_action = menu.addAction("حذف از این ساب")

        action = menu.exec_(self.tree.viewport().mapToGlobal(pos))
        if action == test_action:
            self.on_test_selected()
        elif action == history_action:
            dlg = HistoryDialog(cfg, self.consumption.get(self._server_key(cfg)), self, palette=self.palette)
            dlg.exec_()
        elif action == export_sel_action:
            self.on_export_txt()
        elif action == remove_action:
            if len(selected_indices) > 1:
                self.on_delete_selected_servers()
            else:
                sub = self._current_sub()
                if sub:
                    target = self._server_key(cfg)
                    sub["servers"] = [
                        s for s in sub.get("servers", [])
                        if self._server_key(s) != target
                    ]
                    save_store(self.store)
                    self.servers = sub["servers"]
                    self._populate_tree()
                    self._populate_sub_list()
                    self._set_status(f"«{cfg['name']}» از ساب حذف شد")

    def on_show_history(self):
        cur = self._current_server()
        if cur is None:
            self._set_status("یک سرور انتخاب کنید", is_error=True)
            return
        cfg, _ = cur
        dlg = HistoryDialog(cfg, self.consumption.get(self._server_key(cfg)), self, palette=self.palette)
        dlg.exec_()

    def on_show_global_history(self):
        dlg = GlobalHistoryDialog(self.consumption, self, palette=self.palette)
        dlg.exec_()

    # ---------- Testing ----------
    def on_test_all(self):
        if not self.servers:
            self._set_status("این ساب سروری ندارد", is_error=True)
            return
        if self.test_thread is not None:
            return

        save_store(self.store)
        self.tree.setSortingEnabled(False)

        self.test_thread = TestAllThread(list(self.servers))
        self.test_thread.results_batch.connect(self.on_results_batch)
        self.test_thread.progress.connect(self.on_test_progress)
        self.test_thread.done_all.connect(self.on_test_all_done)
        self.test_thread.start()

        self.test_all_action.setEnabled(False)
        self.stop_test_action.setEnabled(True)
        self._set_status("شروع تست…")

    def on_results_batch(self, batch):
        for idx, res in batch:
            if idx >= len(self.servers):
                continue
            cfg = self.servers[idx]
            cfg["_latency"] = res.get("ms")
            cfg["_kind"] = res.get("kind")
            cfg["_reason"] = res.get("reason")
            cfg["_details"] = res.get("details", [])
            self._update_tree_item(idx)

        now = time.time()
        if now - self._last_save_time >= 3.0:
            save_store(self.store)
            self._last_save_time = now

    def on_stop_test(self):
        if self.test_thread is not None:
            self.test_thread.cancel()
            self.stop_test_action.setEnabled(False)
            self._set_status("در حال توقف تست‌ها…")
            save_store(self.store)

    def on_test_progress(self, done: int, total: int, phase_label: str):
        self._set_status(phase_label)

    def on_test_all_done(self):
        was_cancelled = self.test_thread is not None and self.test_thread._cancelled
        self.test_thread = None
        self.test_all_action.setEnabled(True)
        self.stop_test_action.setEnabled(False)

        self.tree.setSortingEnabled(True)
        self.tree.sortItems(0, Qt.AscendingOrder)

        save_store(self.store)
        http_ok = sum(1 for c in self.servers if c.get("_kind") == "http")
        tcp_ok = sum(1 for c in self.servers if c.get("_kind") == "tcp")
        failed = sum(1 for c in self.servers if c.get("_kind") == "fail")
        prefix = "تست متوقف شد" if was_cancelled else "تست کامل شد"
        self._set_status(
            f"{prefix} — ✅ {http_ok} کارا | 🟡 {tcp_ok} فقط TCP | ❌ {failed} مرده"
        )

    def on_test_selected(self):
        cur = self._current_server()
        if cur is None:
            self._set_status("یک سرور انتخاب کنید", is_error=True)
            return
        cfg, idx = cur
        if self.one_thread is not None:
            return
        self.test_one_action.setEnabled(False)
        self._set_status("در حال تست...")
        self.one_thread = TestOneThread(cfg)
        self.one_thread.done.connect(lambda res, i=idx: self._on_one_done(i, res))
        self.one_thread.start()

    def _on_one_done(self, idx, result: dict):
        cfg = self.servers[idx]
        cfg["_latency"] = result.get("ms")
        cfg["_kind"] = result.get("kind")
        cfg["_reason"] = result.get("reason")
        cfg["_details"] = result.get("details", [])
        self._update_tree_item(idx)
        save_store(self.store)
        self.test_one_action.setEnabled(True)
        self.one_thread = None
        kind = result.get("kind")
        ms = result.get("ms")
        if kind == "http":
            self._set_status(f"✅ نتیجه: {ms} ms")
        elif kind == "tcp":
            self._set_status(
                f"🟡 TCP ok ({ms} ms) ولی تونل جواب نداد: {result.get('reason')}", is_error=True
            )
        else:
            self._set_status(f"❌ {result.get('reason')}", is_error=True)

    # ---------- Traffic / session ----------
    def _start_monitor(self):
        if self.traffic_monitor is not None:
            return
        self.speed_chart.reset()
        self.speed_label.setText("↓ 0 B/s    ↑ 0 B/s")
        self.total_label.setText("مصرف کل این نشست:  0 B")
        self.breakdown_label.setText("↓ 0 B    ↑ 0 B")
        self.traffic_monitor = TrafficMonitor(api_port=API_PORT, interval=1.0)
        self.traffic_monitor.updated.connect(self.on_traffic_update)
        self.traffic_monitor.start()

    def _stop_monitor(self):
        if self.traffic_monitor is not None:
            self.traffic_monitor.stop()
            self.traffic_monitor.wait(2000)
            self.traffic_monitor = None

    def on_traffic_update(self, up_speed, down_speed, total_up, total_down):
        self.speed_chart.add_sample(up_speed, down_speed)
        self.speed_label.setText(
            f"↓ {format_rate(down_speed)}    ↑ {format_rate(up_speed)}"
        )
        grand_total = total_up + total_down
        self.total_label.setText(f"مصرف کل این نشست:  {format_total(grand_total)}")
        self.breakdown_label.setText(
            f"↓ {format_total(total_down)}    ↑ {format_total(total_up)}"
        )
        self._session_up = total_up
        self._session_down = total_down

    def _begin_session(self, cfg: dict):
        self._current_session_key = self._server_key(cfg)
        self._session_start_ts = time.time()
        self._session_up = 0
        self._session_down = 0

    def _finalize_session(self):
        if self._current_session_key is None or self._session_start_ts is None:
            self._current_session_key = None
            self._session_start_ts = None
            return
        if self._session_up == 0 and self._session_down == 0:
            self._current_session_key = None
            self._session_start_ts = None
            return
        now = time.time()
        duration = int(now - self._session_start_ts)
        self.consumption.add_session(
            self._current_session_key,
            self._session_up, self._session_down,
            self._session_start_ts, now, duration,
        )
        self._current_session_key = None
        self._session_start_ts = None
        self._session_up = 0
        self._session_down = 0
        self._update_total_column()

    # ---------- Connect ----------
    def on_connect(self):
        cur = self._current_server()
        if cur is None:
            self._set_status("یک سرور انتخاب کنید", is_error=True)
            return
        cfg, _ = cur

        ok, msg = verify_xray()
        if not ok:
            self._set_status(f"⚠️ {msg}", is_error=True)
            return

        if self.core_thread is not None:
            self._finalize_session()
            self._stop_monitor()
            self.core_thread.stop()
            self.core_thread.wait(3000)
            self.core_thread = None
            self.connected_key = None
            self._update_connection_colors()

        try:
            full = build_full_config(cfg)
        except Exception as e:
            self._set_status(f"خطا در ساخت کانفیگ: {e}", is_error=True)
            return

        try:
            backup_current()
        except Exception as e:
            print(f"[connect] backup failed: {e}")

        self.core_thread = CoreThread(full)
        self.core_thread.started_ok.connect(lambda c=cfg: self.on_core_started(c))
        self.core_thread.error.connect(self.on_core_error)
        self.core_thread.start()

        self._set_status("در حال اتصال...")
        self.connect_btn.setEnabled(False)
        self.disconnect_btn.setEnabled(True)

    def on_core_started(self, cfg: dict):
        try:
            set_system_proxy(True, port=HTTP_PORT)
        except Exception as e:
            self._set_status(f"خطا در تنظیم پروکسی: {e}", is_error=True)
            self._safe_disconnect()
            return
        srv_key = self._server_key(cfg)
        self.connected_key = srv_key
        self.target_focus_key = srv_key
        self.settings["last_connected_server"] = srv_key
        self.settings["last_connected_sub_id"] = self.current_sub_id
        save_settings(self.settings)

        self._update_connection_colors()
        self._focus_server_by_key(srv_key)
        self._begin_session(cfg)
        self._start_monitor()
        self._set_status("متصل — پروکسی سیستم روشن شد")

    def on_core_error(self, msg: str):
        print("\n" + "=" * 50)
        print("CORE ERROR LOG:")
        print(msg)
        print("=" * 50 + "\n")

        display_msg = msg
        if "vless without TLS" in msg or "without TLS or other encryption" in msg:
            display_msg = ("این سرور از VLESS بدون رمزنگاری (TLS/Reality) استفاده می‌کند و آدرس آن هم IP است.\n"
                           "نسخه‌های جدید هسته Xray به دلایل امنیتی اجازه اتصال به IP بدون TLS را نمی‌دهند.\n"
                           "لطفاً از سروری با پروتکل VLESS+TLS یا VMess یا Trojan استفاده کنید.")
        elif "Only one usage of each socket address" in msg or "address already in use" in msg:
            display_msg = ("پورت‌های برنامه توسط یک پردازش قبلی اشغال شده است.\n"
                           "برنامه به صورت خودکار سعی می‌کند پردازش‌های قبلی را ببندد، لطفاً دوباره روی «اتصال» کلیک کنید.")

        full_details = display_msg if display_msg == msg else f"{display_msg}\n\n{'-' * 40}\n{msg}"
        self._set_status(
            "خطا در اتصال. برای مشاهده جزئیات، پنجره خطا یا کنسول را بررسی کنید.",
            is_error=True, details=full_details,
        )
        self._safe_disconnect()
        self._show_error_dialog("خطای اتصال Xray", display_msg)

    # ---------- Disconnect ----------
    def on_disconnect(self):
        self._safe_disconnect()
        self._set_status("قطع شد — مصرف نشست ذخیره شد")

    def _safe_disconnect(self):
        self._finalize_session()
        try:
            restore_backup()
        except Exception as e:
            print(f"[disconnect] restore failed: {e}")
        self._stop_monitor()
        if self.core_thread is not None:
            try:
                self.core_thread.stop()
                self.core_thread.wait(3000)
            except Exception:
                pass
            self.core_thread = None
        self.connected_key = None
        self._update_connection_colors()
        self.connect_btn.setEnabled(True)
        self.disconnect_btn.setEnabled(False)

    # ---------- About ----------
    def on_about(self):
        accent = self.palette["accent"]
        dlg = QDialog(self)
        dlg.setStyleSheet(self.palette["qss"])
        dlg.setWindowTitle("درباره ما")
        dlg.setWindowFlags(dlg.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        dlg.setLayoutDirection(Qt.RightToLeft)
        dlg.resize(420, 300)

        layout = QVBoxLayout(dlg)
        layout.setSpacing(10)
        layout.setContentsMargins(18, 16, 18, 16)

        title = QLabel("Duck V2ray — Lite")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"font-size: 15pt; font-weight: bold; color: {accent};")
        layout.addWidget(title)

        ver = QLabel(f"نسخه {APP_VERSION}")
        ver.setAlignment(Qt.AlignCenter)
        layout.addWidget(ver)

        dev = QLabel(f"سازنده:  {ABOUT_DEVELOPER}")
        dev.setAlignment(Qt.AlignCenter)
        dev.setTextFormat(Qt.PlainText)
        dev.setTextInteractionFlags(Qt.TextSelectableByMouse)
        dev.setStyleSheet("font-size: 11pt; font-weight: bold; padding: 8px 0;")
        layout.addWidget(dev)

        def link_row(caption: str, url: str):
            cap = QLabel(caption)
            cap.setAlignment(Qt.AlignCenter)
            layout.addWidget(cap)
            lnk = QLabel(f'<a href="{url}"><span style="color:{accent};">{url}</span></a>')
            lnk.setTextFormat(Qt.RichText)
            lnk.setOpenExternalLinks(True)
            lnk.setTextInteractionFlags(Qt.TextBrowserInteraction)
            lnk.setAlignment(Qt.AlignCenter)
            lnk.setLayoutDirection(Qt.LeftToRight)
            lnk.setCursor(Qt.PointingHandCursor)
            layout.addWidget(lnk)

        link_row("کانال تلگرام", ABOUT_TELEGRAM_URL)
        link_row("گیت‌هاب", ABOUT_GITHUB_URL)

        layout.addStretch(1)
        close_btn = QPushButton("بستن")
        close_btn.clicked.connect(dlg.accept)
        layout.addWidget(close_btn)

        dlg.exec_()

    # ---------- Update checker ----------
    def _schedule_update_check(self):
        QTimer.singleShot(UPDATE_AUTO_CHECK_DELAY_MS, lambda: self.check_for_updates(manual=False))

    def check_for_updates(self, manual: bool = False):
        if self._update_busy:
            if manual:
                self._set_status("بررسی به‌روزرسانی در حال انجام است...")
            return
        self._update_busy = True
        if manual:
            self.update_action.setEnabled(False)
            self._set_status("در حال بررسی به‌روزرسانی...")
        self._update_worker = UpdateWorker()
        self._update_worker.done.connect(self._on_update_result)
        start_update_check(self._update_worker, manual)

    def _on_update_result(self, res: dict):
        self._update_busy = False
        self.update_action.setEnabled(True)
        manual = bool(res.get("manual"))

        if not res.get("ok"):
            err = res.get("error") or "unknown error"
            print(f"[update] check failed: {err}")
            if manual:
                self._set_status(f"بررسی به‌روزرسانی ناموفق بود: {err}", is_error=True)
            return

        version = res.get("version", "")
        if not _is_newer(version, APP_VERSION):
            if manual:
                self._set_status(f"✅ شما از آخرین نسخه ({APP_VERSION}) استفاده می‌کنید")
            return

        # چک خودکار: هر نسخه فقط یک‌بار نشان داده می‌شود
        if not manual and self.settings.get("last_notified_update") == version:
            return
        self.settings["last_notified_update"] = version
        save_settings(self.settings)
        self._show_update_dialog(res, modal=manual)

    def _show_update_dialog(self, info: dict, modal: bool):
        if self._update_dialog is not None:
            try:
                self._update_dialog.close()
            except RuntimeError:
                pass
            self._update_dialog = None

        version = info.get("version", "")
        notes = info.get("notes", "")
        url = info.get("url") or RELEASES_URL

        dlg = QDialog(self)
        dlg.setStyleSheet(self.palette["qss"])
        dlg.setWindowTitle("نسخه جدید موجود است")
        dlg.setWindowFlags(dlg.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        dlg.setLayoutDirection(Qt.RightToLeft)
        dlg.resize(480, 320 if notes else 170)

        layout = QVBoxLayout(dlg)
        layout.setSpacing(10)

        head = QLabel(f"نسخه جدید {version} منتشر شده است.\nنسخه فعلی شما: {APP_VERSION}")
        head.setTextFormat(Qt.PlainText)
        head.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(head)

        if notes:
            notes_lbl = QLabel("تغییرات این نسخه:")
            notes_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            layout.addWidget(notes_lbl)
            box = QTextEdit()
            box.setReadOnly(True)
            box.setPlainText(notes)
            box.setLayoutDirection(Qt.RightToLeft if _is_rtl_text(notes) else Qt.LeftToRight)
            layout.addWidget(box, 1)

        download_btn = QPushButton("دانلود نسخه جدید")
        download_btn.clicked.connect(lambda: webbrowser.open(url))
        later_btn = QPushButton("بعداً")
        later_btn.clicked.connect(dlg.accept)
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(download_btn)
        row.addWidget(later_btn)
        layout.addLayout(row)

        if modal:
            dlg.exec_()
        else:
            # بدون مزاحمت: پنجره غیرمسدودکننده است و فوکوس کیبورد را از کاربر نمی‌گیرد
            dlg.setAttribute(Qt.WA_DeleteOnClose, True)
            dlg.setAttribute(Qt.WA_ShowWithoutActivating, True)
            dlg.destroyed.connect(lambda *_: setattr(self, "_update_dialog", None))
            self._update_dialog = dlg
            dlg.show()

    # ---------- Close ----------
    def closeEvent(self, event):
        self._safe_disconnect()
        if self.test_thread is not None:
            self.test_thread.cancel()
            self.test_thread.wait(10000)
            self.test_thread = None
        if self.one_thread is not None:
            self.one_thread.wait(10000)
            self.one_thread = None
        if self.flag_prefetcher is not None:
            self.flag_prefetcher.wait(5000)
            self.flag_prefetcher = None

        save_store(self.store)
        save_settings(self.settings)
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.LeftToRight)

    initial_palette = get_theme_palette(load_settings()["theme"])
    app.setStyleSheet(initial_palette["qss"] + _scrollbar_qss(initial_palette))
    
    w = MainWindow()
    app.aboutToQuit.connect(w._safe_disconnect)
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()