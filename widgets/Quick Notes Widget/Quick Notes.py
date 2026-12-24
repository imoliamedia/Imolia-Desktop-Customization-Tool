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
Quick Notes Widget for Imolia Desktop Customizer

Dependencies:
PyQt6>=6.5

"""

import json
import logging
import os

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QFontComboBox, QLabel, QSpinBox, QTextEdit, QVBoxLayout

from src.utils.draggable_widget import PanelSettingsDialog, PanelWidget
from src.utils.i18n import translator

WIDGET_NAME = {'en': 'Quick notes', 'nl': 'Notities'}
WIDGET_DESCRIPTION = {'en': 'Notes on your desktop. Saves by itself.',
                      'nl': 'Notities op je bureaublad. Bewaart vanzelf.'}
WIDGET_ICON = '📝'

t = translator(nl={
    'Type your notes here…': 'Typ hier je notities…',
    'Text': 'Tekst',
    'Font:': 'Lettertype:',
    'Size:': 'Grootte:',
    'Notes': 'Notities',
})

logger = logging.getLogger('DesktopCustomizer.QuickNotesWidget')

DEFAULT_CONFIG = {
    'panel_text_color': '#ffffff',
    'bg_opacity': 100,
    'font_family': 'Segoe UI',
    'font_size': 13,
    'size': (250, 300),
    'position': (100, 100),
    'content': '',
}


def _path(filename):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


class QuickNotesWidget(PanelWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 14)
        layout.setSpacing(8)

        title = QLabel(t('Notes'))  # hieraan versleep je de notitie
        title.setObjectName('title')
        layout.addWidget(title)

        self.notes_edit = QTextEdit()
        self.notes_edit.setAcceptRichText(False)
        self.notes_edit.setPlaceholderText(t('Type your notes here…'))
        self.notes_edit.setPlainText(self.config['content'])
        self.notes_edit.textChanged.connect(self.save_notes)
        layout.addWidget(self.notes_edit)

        self.setMinimumSize(140, 110)
        self.resize(*self.config['size'])
        self.move(*self.config['position'])
        self.updateStyle()

    def load_config(self):
        config = dict(DEFAULT_CONFIG)
        try:
            with open(_path('quick_notes_widget_config.json'), encoding='utf-8') as f:
                config.update(json.load(f))
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as e:
            logger.error(f"Kon de instellingen niet lezen: {e}")
        return config

    def save_config(self):
        try:
            # Eerst naast het bestand schrijven: zo gaat een notitie nooit half verloren.
            path = _path('quick_notes_widget_config.json')
            with open(path + '.new', 'w', encoding='utf-8') as f:
                json.dump(self.config, f)
            os.replace(path + '.new', path)
        except OSError as e:
            logger.error(f"Kon de instellingen niet opslaan: {e}")

    def updateStyle(self):
        super().updateStyle()
        # Lettertypen kunnen aanhalingstekens in hun naam hebben; die breken de stijlregel.
        family = self.config['font_family'].replace("'", '').replace('\\', '')
        size = max(1, int(self.config['font_size']))
        self.notes_edit.setStyleSheet(f"QTextEdit {{ font: {size}px '{family}'; padding: 4px; }}")

    def save_notes(self):
        self.config['content'] = self.notes_edit.toPlainText()
        self.save_config()

    def openSettings(self):
        QuickNotesSettingsDialog(self).exec()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def moveEvent(self, event):
        super().moveEvent(event)
        self.config['position'] = (self.x(), self.y())
        self.save_config()


class QuickNotesSettingsDialog(PanelSettingsDialog):
    def add_behavior_section(self, layout):
        config = self.widget.config
        form = self.form_section(layout, t('Text'))
        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(QFont(config['font_family']))
        form.addRow(t('Font:'), self.font_combo)
        self.size_spin = QSpinBox()
        self.size_spin.setRange(6, 96)
        self.size_spin.setSuffix(' px')
        self.size_spin.setValue(int(config['font_size']))
        form.addRow(t('Size:'), self.size_spin)

    def get_config(self):
        config = super().get_config()
        config.update(font_family=self.font_combo.currentFont().family(), font_size=self.size_spin.value())
        return config


# Important: The class must be named 'Widget' for the loader to recognize it
Widget = QuickNotesWidget
