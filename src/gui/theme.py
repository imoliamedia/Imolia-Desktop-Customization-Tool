# Copyright (C) 2024 Imolia Media
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Vormgeving van alle vensters: kleuren, stijl en een paar eigen bedieningselementen.

De vensters volgen de lichte of donkere modus van Windows. De widgets op het bureaublad
hebben hun eigen kleuren en veranderen niet mee.
"""

import ctypes
import sys

from PyQt6.QtCore import QEvent, QObject, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QGuiApplication, QIcon, QPainter, QPalette
from PyQt6.QtWidgets import QAbstractButton, QColorDialog, QLabel, QPushButton

from src.config import resource_path

LIGHT = {
    'window': '#f5f6f8', 'sidebar': '#ebedf1', 'card': '#ffffff', 'border': '#dcdfe5',
    'text': '#1c2024', 'muted': '#626b77', 'hover': '#e4e7ec', 'field': '#ffffff',
    'accent': '#1f6feb', 'accent_hover': '#1a5fcb', 'accent_soft': '#dde9fd', 'accent_text': '#174ea6',
    'off': '#b4bbc6', 'error': '#c62828',
}
DARK = {
    'window': '#1d2025', 'sidebar': '#17191d', 'card': '#272b31', 'border': '#3a3f48',
    'text': '#eceef1', 'muted': '#a2abb8', 'hover': '#333842', 'field': '#1f2227',
    'accent': '#2f7cf0', 'accent_hover': '#4a8ef5', 'accent_soft': '#22385c', 'accent_text': '#a9cbff',
    'off': '#555d69', 'error': '#ff8a80',
}


def is_dark():
    """Staat Windows in donkere modus voor apps?"""
    if sys.platform != 'win32':
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r'Software\Microsoft\Windows\CurrentVersion\Themes\Personalize') as key:
            return winreg.QueryValueEx(key, 'AppsUseLightTheme')[0] == 0
    except OSError:
        return False


def colors():
    return DARK if is_dark() else LIGHT


def px(value):
    """Schaal een maat mee met de tekstgrootte van Windows (100% = ongewijzigd)."""
    screen = QGuiApplication.primaryScreen()
    return round(value * (screen.logicalDotsPerInch() / 96 if screen else 1))


def app_icon():
    return QIcon(resource_path('icons', 'tray_icon.ico'))


def prepare_application(app):
    """Houd widgets eruitzien zoals vroeger: zonder dit zou Qt 6 ze in donkere modus zelf inkleuren."""
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    app.setStyle('windowsvista' if sys.platform == 'win32' else 'Fusion')
    app.setWindowIcon(app_icon())


def stylesheet(c=None):
    c = c or colors()
    ui = resource_path('ui').replace('\\', '/')
    return f"""
        QDialog, QMessageBox, QStackedWidget, QScrollArea, #page {{ background: {c['window']}; }}
        QWidget {{ color: {c['text']}; font-family: 'Segoe UI'; font-size: {px(13)}px; }}
        QLabel {{ background: transparent; }}
        QLabel#title {{ font-size: {px(22)}px; font-weight: 600; }}
        QLabel#cardTitle {{ font-size: {px(14)}px; font-weight: 600; }}
        QLabel#muted {{ color: {c['muted']}; }}
        QLabel#error {{ color: {c['error']}; }}
        QToolTip {{ background: {c['card']}; color: {c['text']}; border: 1px solid {c['border']}; padding: 4px; }}

        #sidebar {{ background: {c['sidebar']}; border-right: 1px solid {c['border']}; }}
        #sidebar QPushButton {{ text-align: left; border: none; background: transparent;
            padding: {px(9)}px {px(12)}px; border-radius: {px(6)}px; font-size: {px(14)}px; }}
        #sidebar QPushButton:hover {{ background: {c['hover']}; }}
        #sidebar QPushButton:checked {{ background: {c['accent_soft']}; color: {c['accent_text']};
            font-weight: 600; }}
        #sidebar QPushButton:focus {{ border: 1px solid {c['accent']}; }}

        #card {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: {px(8)}px; }}

        QPushButton {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: {px(6)}px;
            padding: {px(6)}px {px(14)}px; min-height: {px(18)}px; }}
        QPushButton:hover {{ background: {c['hover']}; }}
        QPushButton:focus {{ border-color: {c['accent']}; }}
        QPushButton:disabled {{ color: {c['muted']}; }}
        QPushButton#primary {{ background: {c['accent']}; border-color: {c['accent']}; color: #ffffff; }}
        QPushButton#primary:hover {{ background: {c['accent_hover']}; }}
        QPushButton#icon {{ padding: 0; font-family: 'Segoe UI Symbol'; font-size: {px(17)}px; }}

        QGroupBox {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: {px(8)}px;
            margin-top: {px(26)}px; padding: {px(10)}px; }}
        QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left;
            padding: {px(4)}px 0; font-weight: 600; }}

        QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QListWidget, QTextEdit {{
            background: {c['field']}; border: 1px solid {c['border']}; border-radius: {px(6)}px;
            padding: {px(5)}px {px(8)}px; selection-background-color: {c['accent']};
            selection-color: #ffffff; }}
        QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{ min-height: {px(18)}px; }}
        QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QListWidget:focus {{
            border-color: {c['accent']}; }}
        QListWidget::item {{ padding: {px(5)}px; border-radius: {px(4)}px; }}
        QListWidget::item:selected {{ background: {c['accent']}; color: #ffffff; }}
        QComboBox::drop-down {{ border: none; width: {px(24)}px; }}
        QComboBox::down-arrow {{ image: url("{ui}/chevron-down.svg"); width: {px(14)}px; height: {px(14)}px; }}
        QComboBox QAbstractItemView {{ background: {c['card']}; border: 1px solid {c['border']};
            selection-background-color: {c['accent']}; selection-color: #ffffff; outline: 0; }}
        QSpinBox::up-button, QDoubleSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::down-button {{
            border: none; background: transparent; width: {px(20)}px; }}
        QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url("{ui}/chevron-up.svg");
            width: {px(11)}px; height: {px(11)}px; }}
        QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url("{ui}/chevron-down.svg");
            width: {px(11)}px; height: {px(11)}px; }}

        QCheckBox {{ background: transparent; spacing: {px(8)}px; }}
        QCheckBox::indicator {{ width: {px(16)}px; height: {px(16)}px; border: 1px solid {c['off']};
            border-radius: {px(4)}px; background: {c['field']}; }}
        QCheckBox::indicator:checked {{ background: {c['accent']}; border-color: {c['accent']};
            image: url("{ui}/check.svg"); }}
        QCheckBox:focus {{ color: {c['accent_text']}; }}

        QProgressBar {{ border: none; border-radius: {px(3)}px; background: {c['hover']};
            max-height: {px(6)}px; }}
        QProgressBar::chunk {{ background: {c['accent']}; border-radius: {px(3)}px; }}

        QScrollArea {{ border: none; }}
        QScrollBar:vertical {{ width: {px(10)}px; background: transparent; margin: 0; }}
        QScrollBar::handle:vertical {{ background: {c['off']}; border-radius: {px(4)}px;
            min-height: {px(30)}px; margin: 0 1px; }}
        QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
        QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    """


class _TitleBar(QObject):
    """Kleurt de titelbalk mee zodra het venster verschijnt."""

    def eventFilter(self, window, event):
        if event.type() == QEvent.Type.Show and window.isWindow() and sys.platform == 'win32':
            value = ctypes.c_int(int(is_dark()))
            try:  # 20 = DWMWA_USE_IMMERSIVE_DARK_MODE
                ctypes.WinDLL('dwmapi').DwmSetWindowAttribute(
                    ctypes.c_void_p(int(window.winId())), 20, ctypes.byref(value), ctypes.sizeof(value))
            except OSError:
                pass
        return False


def style_window(window):
    """Geef een venster (en alles erin) de huisstijl."""
    c = colors()
    palette = QPalette()
    for role, name in ((QPalette.ColorRole.Window, 'window'), (QPalette.ColorRole.Base, 'field'),
                       (QPalette.ColorRole.Button, 'card'), (QPalette.ColorRole.WindowText, 'text'),
                       (QPalette.ColorRole.Text, 'text'), (QPalette.ColorRole.ButtonText, 'text'),
                       (QPalette.ColorRole.PlaceholderText, 'muted'), (QPalette.ColorRole.Link, 'accent_text')):
        palette.setColor(role, QColor(c[name]))
    window.setPalette(palette)
    window.setStyleSheet(stylesheet(c))
    if not hasattr(window, '_title_bar_filter'):
        window._title_bar_filter = _TitleBar(window)
        window.installEventFilter(window._title_bar_filter)


def link(url, text):
    """Aanklikbare link in de kleur van het thema."""
    return f'<a href="{url}" style="color: {colors()["accent_text"]};">{text}</a>'


class Switch(QAbstractButton):
    """Schuifje om iets aan of uit te zetten."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(self.sizeHint())

    def sizeHint(self):
        return QSize(px(40), px(22))

    def paintEvent(self, event):
        c = colors()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setOpacity(1.0 if self.isEnabled() else 0.4)
        track = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        radius = track.height() / 2
        painter.setPen(QColor(c['text']) if self.hasFocus() else Qt.PenStyle.NoPen)
        painter.setBrush(QColor(c['accent'] if self.isChecked() else c['off']))
        painter.drawRoundedRect(track, radius, radius)
        knob = track.height() - 6
        x = track.right() - knob - 3 if self.isChecked() else track.left() + 3
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor('#ffffff'))
        painter.drawEllipse(QRectF(x, track.top() + 3, knob, knob))


class IconTile(QLabel):
    """Gekleurd vlakje met een symbool, vooraan op een kaart."""

    def __init__(self, symbol, parent=None):
        super().__init__(symbol, parent)
        self.setFixedSize(px(40), px(40))
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(f"background: {colors()['accent_soft']}; border-radius: {px(8)}px;"
                           f"font-family: 'Segoe UI Emoji'; font-size: {px(19)}px;")


class ColorButton(QPushButton):
    """Knop die een kleur toont en er een laat kiezen. Lees de keuze uit met color()."""

    def __init__(self, color='#ffffff', parent=None):
        super().__init__(parent)
        self.setFixedWidth(px(80))
        self.clicked.connect(self._choose)
        self.set_color(color)

    def color(self):
        return self._color

    def set_color(self, color):
        self._color = color
        self.setStyleSheet(f"QPushButton {{ background-color: {color}; }}")
        self.setToolTip(color)

    def _choose(self):
        chosen = QColorDialog.getColor(QColor(self._color), self.window())
        if chosen.isValid():
            self.set_color(chosen.name())

