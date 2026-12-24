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

"""
Clock Widget for Imolia Desktop Customization Tool

Dependencies:
PyQt6>=6.5

"""

import json
import os
from PyQt6.QtCore import QTime, QTimer, Qt
from PyQt6.QtGui import QFont, QFontMetrics
from PyQt6.QtWidgets import QComboBox, QFontComboBox, QLabel, QSpinBox, QVBoxLayout
from src.utils.draggable_widget import ColorButton, PanelSettingsDialog, PanelWidget
from src.utils.i18n import translator

WIDGET_NAME = {'en': 'Clock', 'nl': 'Klok'}
WIDGET_DESCRIPTION = {'en': 'The time, in your own font and color.',
                      'nl': 'De tijd, in je eigen lettertype en kleur.'}
WIDGET_ICON = '🕒'

t = translator(nl={
    'Appearance': 'Uiterlijk',
    'Time format:': 'Tijdnotatie:',
    'Font:': 'Lettertype:',
    'Style:': 'Stijl:',
    'Normal': 'Normaal',
    'Bold': 'Vet',
    'Italic': 'Cursief',
    'Bold Italic': 'Vet cursief',
    'Color:': 'Kleur:',
    'Background opacity:': 'Dekking achtergrond:',
    'none': 'geen',
})
FONT_STYLES = ('Normal', 'Bold', 'Italic', 'Bold Italic')


class ClockWidget(PanelWidget):
    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.resize_handle_size = 10
        self._fitting_to_content = False
        self.initUI()

    def load_config(self):
        config_path = os.path.join(os.path.dirname(__file__), 'clock_widget_config.json')
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        return {
            'color': '#FFFFFF',  # White color by default
            'time_format': 'hh:mm:ss',
            'size': (250, 100),
            'position': (100, 100),
            'bg_opacity': 100,
            'font_family': 'Segoe UI',
            'font_style': 'Normal'
        }

    def save_config(self):
        config_path = os.path.join(os.path.dirname(__file__), 'clock_widget_config.json')
        with open(config_path, 'w') as f:
            json.dump(self.config, f)

    def initUI(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.time_label = QLabel()
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.time_label)
        self.setLayout(layout)

        self.setMinimumSize(110, 50)
        size = self.config.get('size', (250, 100))
        self.resize(*size)
        position = self.config.get('position', (100, 100))
        self.move(*position)

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.updateStyle()
        
        timer = QTimer(self)
        timer.timeout.connect(self.update_time)
        timer.start(1000)
        
        self.update_time()

    def update_time(self):
        current_time = QTime.currentTime()
        time_format = self.config.get('time_format', 'hh:mm:ss')
        time_text = current_time.toString(time_format)
        self.time_label.setText(time_text)
        self.adjustFont()

    def updateStyle(self):
        color = self.config.get('color', '#FFFFFF')
        self.time_label.setStyleSheet(f"color: {color}; background-color: transparent;")
        self.adjustFont()
        self.update()

    def adjustFont(self):
        font = QFont(self.config.get('font_family', 'Arial'))
        font_style = self.config.get('font_style', 'Normal')
        if font_style == 'Bold':
            font.setBold(True)
        elif font_style == 'Italic':
            font.setItalic(True)
        elif font_style == 'Bold Italic':
            font.setBold(True)
            font.setItalic(True)

        # Het lettertype schaalt puur op de hoogte die je zelf instelt -
        # die hoogte wordt door deze methode nooit aangepast, anders
        # ontstaat een lus (kleinere doos -> kleiner lettertype -> nog
        # kleinere doos -> ...) waardoor de klok bij het slepen zichzelf
        # steeds verder verkleint.
        pixel_size = max(1, int(self.height() * 0.7))
        font.setPixelSize(pixel_size)
        self.time_label.setFont(font)

        # Alleen de breedte volgt de tekst, zodat er nooit een groot leeg
        # gebied naast de klok overblijft waar de resize-hendel dan ver
        # van de zichtbare tijd af zou komen te staan.
        if not self._fitting_to_content:
            text = self.time_label.text() or QTime.currentTime().toString(
                self.config.get('time_format', 'hh:mm:ss'))
            metrics = QFontMetrics(font)
            # Bij cursieve stijlen steken de laatste letters door hun
            # schuine vorm verder naar rechts uit dan de cursor-breedte
            # (horizontalAdvance) aangeeft - de echte inkt-rechthoek
            # (boundingRect) meenemen voorkomt dat die dan afgesneden
            # worden.
            bounding_rect = metrics.boundingRect(text)
            text_width = max(metrics.horizontalAdvance(text), bounding_rect.x() + bounding_rect.width())
            needed_width = max(self.minimumWidth(), text_width + 32)
            if abs(needed_width - self.width()) > 2:
                self._fitting_to_content = True
                try:
                    self.resize(needed_width, self.height())
                finally:
                    self._fitting_to_content = False
                # Tijdens een resizeEvent werkt de layout nog met de oude breedte.
                QTimer.singleShot(0, self._center_text)

    def _center_text(self):
        self.layout().setGeometry(self.rect())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.adjustFont()
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def moveEvent(self, event):
        super().moveEvent(event)
        self.config['position'] = (self.x(), self.y())
        self.save_config()

    def updateConfig(self, new_config):
        self.config.update(new_config)
        self.updateStyle()
        self.update_time()
        self.save_config()

    def openSettings(self):
        ClockSettingsDialog(self).exec()


class ClockSettingsDialog(PanelSettingsDialog):
    def add_behavior_section(self, layout):
        pass  # de klok loopt altijd per seconde

    def add_custom_section(self, layout):
        config = self.widget.config
        form = self.form_section(layout, t('Appearance'))

        self.format_combo = QComboBox()
        self.format_combo.addItems(['hh:mm', 'hh:mm:ss', 'hh:mm:ss ap'])
        self.format_combo.setCurrentText(config.get('time_format', 'hh:mm:ss'))
        form.addRow(t('Time format:'), self.format_combo)

        self.font_family_combo = QFontComboBox()
        self.font_family_combo.setCurrentFont(QFont(config.get('font_family', 'Arial')))
        form.addRow(t('Font:'), self.font_family_combo)

        self.font_style_combo = QComboBox()
        for style in FONT_STYLES:
            self.font_style_combo.addItem(t(style), style)
        self.font_style_combo.setCurrentIndex(
            max(0, self.font_style_combo.findData(config.get('font_style', 'Normal'))))
        form.addRow(t('Style:'), self.font_style_combo)

        self.color_button = ColorButton(config.get('color', '#FFFFFF'))
        form.addRow(t('Color:'), self.color_button)

        self.bg_opacity = QSpinBox()
        self.bg_opacity.setRange(0, 100)
        self.bg_opacity.setSuffix(' %')
        self.bg_opacity.setSpecialValueText(t('none'))  # 0: alleen de cijfers
        self.bg_opacity.setValue(int(config.get('bg_opacity', 100)))
        form.addRow(t('Background opacity:'), self.bg_opacity)

    def get_config(self):
        return {
            'time_format': self.format_combo.currentText(),
            'font_family': self.font_family_combo.currentFont().family(),
            'font_style': self.font_style_combo.currentData(),
            'color': self.color_button.color(),
            'bg_opacity': self.bg_opacity.value(),
        }


# Important: The Widget class must be named 'Widget' for the loader to recognize it
Widget = ClockWidget
