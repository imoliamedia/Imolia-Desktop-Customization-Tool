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

import functools
import logging
import sys

from PyQt6.QtCore import QPoint, QRectF, Qt, QThread, QTimer
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (QApplication, QColorDialog, QDialog, QFormLayout, QGroupBox, QHBoxLayout,
                             QPushButton, QSpinBox, QVBoxLayout, QWidget)

from src.config import resource_path
from src.gui.theme import ColorButton, px, style_window
from src.utils.i18n import pick, tr

logger = logging.getLogger('DesktopCustomizer.DraggableWidget')

# Zo lang moet het stil zijn voordat een gewijzigde configuratie echt naar schijf gaat.
SAVE_DELAY_MS = 400

# Het uiterlijk dat alle meegeleverde widgets delen: een donker paneel met afgeronde hoeken.
PANEL_COLOR = '#14161c'
PANEL_RADIUS = 12
ACCENT_COLOR = '#4aa3ff'


def draw_panel(painter, rect, opacity=100):
    """Teken de achtergrond van een widget; opacity is de dekking in procent."""
    color = QColor(PANEL_COLOR)
    color.setAlphaF(max(0, min(100, opacity)) / 100)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color)
    painter.drawRoundedRect(QRectF(rect), PANEL_RADIUS, PANEL_RADIUS)


def panel_stylesheet(text_color='#ffffff'):
    """Stijl voor knoppen, velden en lijsten op zo'n paneel."""
    color = QColor(text_color)
    text = f'rgb({color.red()}, {color.green()}, {color.blue()})'
    dim = f'rgba({color.red()}, {color.green()}, {color.blue()}, 150)'
    images = resource_path('ui').replace('\\', '/')
    return f"""
        QLabel, QCheckBox {{ color: {text}; background: transparent; font: 13px 'Segoe UI'; }}
        QLabel#title {{ font-size: 15px; font-weight: bold; }}
        QLabel#dim {{ color: {dim}; font-size: 12px; }}
        QPushButton {{
            color: {text}; background-color: rgba(255, 255, 255, 25); border: none; border-radius: 6px;
            padding: 6px 10px; font: 13px 'Segoe UI';
        }}
        QPushButton:hover {{ background-color: rgba(255, 255, 255, 45); }}
        QPushButton:pressed {{ background-color: rgba(255, 255, 255, 65); }}
        QPushButton:disabled {{ color: rgba(255, 255, 255, 70); background-color: rgba(255, 255, 255, 12); }}
        QPushButton#accent {{ color: #0b1220; background-color: {ACCENT_COLOR}; font-weight: bold; }}
        QPushButton#accent:hover {{ background-color: #74b8ff; }}
        QLineEdit, QTextEdit, QComboBox, QListWidget {{
            color: {text}; background-color: rgba(255, 255, 255, 16); border: none; border-radius: 8px;
            selection-color: #0b1220; selection-background-color: {ACCENT_COLOR}; font: 13px 'Segoe UI';
        }}
        QLineEdit, QComboBox {{ padding: 6px 8px; }}
        QComboBox::drop-down {{ border: none; width: 24px; }}
        QComboBox::down-arrow {{ image: url("{images}/chevron-down.svg"); width: 14px; height: 14px; }}
        QComboBox QAbstractItemView, QMenu {{
            color: #ffffff; background-color: #262a33; border: 1px solid #3a3f4b;
            selection-color: #0b1220; selection-background-color: {ACCENT_COLOR};
        }}
        QMenu::item:selected {{ color: #0b1220; background-color: {ACCENT_COLOR}; }}
        QListWidget {{ padding: 4px; outline: none; }}
        QListWidget::item {{ padding: 5px; border-radius: 6px; }}
        QListWidget::item:hover {{ background-color: rgba(255, 255, 255, 12); }}
        QListWidget::item:selected {{ color: {text}; background-color: rgba(255, 255, 255, 28); }}
        QListWidget::indicator {{
            width: 14px; height: 14px; border: 1px solid rgba(255, 255, 255, 110); border-radius: 4px;
        }}
        QListWidget::indicator:checked {{
            background-color: {ACCENT_COLOR}; border-color: {ACCENT_COLOR}; image: url("{images}/check.svg");
        }}
        QScrollBar:vertical {{ background: transparent; width: 8px; margin: 0; }}
        QScrollBar::handle:vertical {{ background: rgba(255, 255, 255, 60); border-radius: 4px; min-height: 24px; }}
        QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{
            background: none; height: 0;
        }}
        QMessageBox {{ background-color: {PANEL_COLOR}; }}
        QToolTip {{ color: #ffffff; background-color: #262a33; border: 1px solid #3a3f4b; }}
    """


def _debounced(original):
    """Maak van de save_config() van een widget een versie die schrijfacties bundelt.

    Tijdens slepen of schalen komt er per muisbeweging een save_config()-aanroep
    binnen, vaak zelfs meerdere (de basisklasse én de widget zelf). Zonder bundelen
    betekende dat tientallen keer per seconde het configbestand herschrijven. Nu
    wordt pas SAVE_DELAY_MS na de laatste aanroep geschreven, en altijd nog bij
    sluiten van de widget en bij afsluiten van de app (zie flush_config()).
    """
    @functools.wraps(original)
    def save_config(self, *args, **kwargs):
        self._request_save(original, args, kwargs)

    save_config._is_debounced = True
    return save_config


class DraggableWidget(QWidget):
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        own = cls.__dict__.get('save_config')
        if own is not None and not getattr(own, '_is_debounced', False):
            cls.save_config = _debounced(own)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.dragging = False
        self.resizing = False
        self.offset = QPoint()
        self.resize_handle_size = 10  # Kleinere resize handle
        self.setMouseTracking(True)
        self.config = self.load_config()

    def load_config(self):
        # Deze methode moet worden overschreven door kindklassen
        return {}

    def save_config(self):
        # Deze methode moet worden overschreven door kindklassen
        pass

    def _request_save(self, original, args, kwargs):
        # Alleen op de UI-thread bundelen; een QTimer starten vanuit een andere
        # thread werkt niet, dus dan gewoon direct schrijven.
        if QThread.currentThread() != self.thread():
            original(self, *args, **kwargs)
            return
        self._pending_save = (original, args, kwargs)
        timer = getattr(self, '_save_timer', None)
        if timer is None:
            timer = QTimer(self)
            timer.setSingleShot(True)
            timer.timeout.connect(self.flush_config)
            self._save_timer = timer
            app = QApplication.instance()
            if app is not None:
                app.aboutToQuit.connect(self.flush_config)
        timer.start(SAVE_DELAY_MS)

    def flush_config(self):
        """Schrijf een nog openstaande (uitgestelde) configuratiewijziging meteen weg."""
        pending = getattr(self, '_pending_save', None)
        self._pending_save = None
        timer = getattr(self, '_save_timer', None)
        if timer is not None:
            timer.stop()
        if pending:
            original, args, kwargs = pending
            try:
                original(self, *args, **kwargs)
            except Exception:
                logger.exception("Configuratie opslaan mislukt")

    def closeEvent(self, event):
        self.flush_config()
        super().closeEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.isInResizeArea(event.pos()):
                self.resizing = True
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            else:
                self.dragging = True
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.offset = event.pos()

    def mouseMoveEvent(self, event):
        if self.resizing:
            global_pos = event.globalPosition().toPoint()
            top_left = self.mapToGlobal(QPoint(0, 0))
            new_size = global_pos - top_left
            self.resize(max(new_size.x(), self.minimumWidth()), 
                        max(new_size.y(), self.minimumHeight()))
            event.accept()
        elif self.dragging:
            new_pos = self.mapToParent(event.pos() - self.offset)
            self.move(new_pos)
            self.config['position'] = (new_pos.x(), new_pos.y())
            self.save_config()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.resizing = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def enterEvent(self, event):
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def leaveEvent(self, event):
        self.setCursor(Qt.CursorShape.ArrowCursor)

    def isInResizeArea(self, pos):
        return (self.width() - self.resize_handle_size <= pos.x() <= self.width() and
                self.height() - self.resize_handle_size <= pos.y() <= self.height())

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        right, bottom, size = self.width(), self.height(), self.resize_handle_size
        # Bijna onzichtbaar vlak: op volledig doorzichtige punten laat Windows klikken door.
        painter.fillRect(right - size, bottom - size, size, size, QColor(255, 255, 255, 2))
        painter.setPen(QPen(QColor(200, 200, 200, 150), 1.4))
        for offset in (4, 8):
            painter.drawLine(right - 3 - offset, bottom - 3, right - 3, bottom - 3 - offset)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def updateConfig(self, new_config):
        self.config.update(new_config)
        self.save_config()
        if 'color' in new_config:
            self.update()

    def openSettings(self):
        WidgetSettingsDialog(self).exec()


class PanelWidget(DraggableWidget):
    """Widget in de gedeelde stijl, met een instelbare tekstkleur en dekking van de achtergrond."""

    def text_color(self):
        return self.config.get('panel_text_color', '#ffffff')

    def updateStyle(self):
        self.setStyleSheet(panel_stylesheet(self.text_color()))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        draw_panel(painter, self.rect(), self.config.get('bg_opacity', 100))
        painter.end()
        super().paintEvent(event)

    def updateConfig(self, new_config):
        self.config.update(new_config)
        self.updateStyle()
        self.save_config()


def display_name(widget):
    """Naam van een widget in de gekozen taal: zijn WIDGET_NAME, anders de naam van de klasse."""
    module = sys.modules.get(type(widget).__module__)
    return pick(getattr(module, 'WIDGET_NAME', None), type(widget).__name__)


class WidgetSettingsDialog(QDialog):
    """Basis voor het instellingenvenster van een widget.

    Vul add_custom_section() in met eigen velden (form_section() maakt een net blok) en
    get_config() met de waarden. Opslaan geeft die door aan updateConfig() van de widget.
    """

    def __init__(self, widget, parent=None):
        super().__init__(parent)
        self.widget = widget
        self.setWindowTitle(tr('{name} settings', name=display_name(widget)))
        style_window(self)
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()

        self.add_behavior_section(layout)
        self.add_custom_section(layout)
        layout.addStretch()

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        cancel_button = QPushButton(tr('Cancel'))
        cancel_button.setAutoDefault(False)
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        save_button = QPushButton(tr('Save'))
        save_button.setObjectName('primary')
        save_button.setDefault(True)
        save_button.clicked.connect(self.save_settings)
        button_layout.addWidget(save_button)

        layout.addLayout(button_layout)
        self.setLayout(layout)
        self.setMinimumWidth(px(420))

    def form_section(self, layout, title):
        """Voeg een blok met titel toe en geef het formulier erin terug (gebruik addRow)."""
        group = QGroupBox(title)
        form = QFormLayout(group)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.FieldsStayAtSizeHint)
        layout.addWidget(group)
        return form

    def add_behavior_section(self, layout):
        form = self.form_section(layout, tr('Behavior'))
        self.update_interval = QSpinBox()
        self.update_interval.setRange(1, 3600)
        self.update_interval.setSuffix(' s')
        self.update_interval.setValue(int(self.widget.config.get('update_interval', 60)))
        form.addRow(tr('Update interval:'), self.update_interval)

    def add_custom_section(self, layout):
        # Deze methode kan door specifieke widgets worden overschreven
        pass

    def choose_color(self):
        color = QColorDialog.getColor(parent=self)
        if color.isValid():
            self.color_button.setStyleSheet(f"background-color: {color.name()};")

    def save_settings(self):
        new_config = self.get_config()
        self.widget.updateConfig(new_config)
        self.accept()

    def get_config(self):
        config = {}
        button = getattr(self, 'color_button', None)
        if isinstance(button, ColorButton):
            config['color'] = button.color()
        elif button is not None:
            config['color'] = button.palette().button().color().name()
        if hasattr(self, 'update_interval'):
            config['update_interval'] = self.update_interval.value()
        return config


class PanelSettingsDialog(WidgetSettingsDialog):
    """Instellingenvenster voor een PanelWidget, met het blok Uiterlijk al ingevuld."""

    def add_behavior_section(self, layout):
        pass

    def add_custom_section(self, layout):
        self.add_appearance_section(layout)

    def add_appearance_section(self, layout):
        form = self.form_section(layout, tr('Appearance'))
        self.text_color_button = ColorButton(self.widget.text_color())
        form.addRow(tr('Text color:'), self.text_color_button)
        self.bg_opacity = QSpinBox()
        self.bg_opacity.setRange(10, 100)
        self.bg_opacity.setSuffix(' %')
        self.bg_opacity.setValue(int(self.widget.config.get('bg_opacity', 100)))
        form.addRow(tr('Background opacity:'), self.bg_opacity)
        return form

    def get_config(self):
        return {'panel_text_color': self.text_color_button.color(), 'bg_opacity': self.bg_opacity.value()}
