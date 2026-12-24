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
Modern Todo Widget for Imolia Desktop Customizer

Dependencies:
PyQt6>=6.5

"""

import json
import logging
import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (QAbstractItemView, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                             QPushButton, QVBoxLayout)

from src.utils.draggable_widget import ColorButton, DraggableWidget, WidgetSettingsDialog
from src.utils.i18n import translator

WIDGET_NAME = {'en': 'To-do list', 'nl': 'Takenlijst'}
WIDGET_DESCRIPTION = {'en': 'Keep track of what you still have to do.',
                      'nl': 'Houd bij wat je nog moet doen.'}
WIDGET_ICON = '✅'

t = translator(nl={
    'To do': 'Te doen',
    'Enter a new task…': 'Nieuwe taak…',
    'Add': 'Toevoegen',
    'Remove': 'Verwijderen',
    'Remove finished': 'Afgewerkte wissen',
    'Double-click a task to change it': 'Dubbelklik op een taak om ze te wijzigen',
    'Colors': 'Kleuren',
    'Background:': 'Achtergrond:',
    'Text:': 'Tekst:',
    'Buttons:': 'Knoppen:',
    'List background:': 'Achtergrond lijst:',
    'List text:': 'Tekst lijst:',
})

logger = logging.getLogger('DesktopCustomizer.ModernTodoWidget')

DEFAULT_CONFIG = {
    'bg_color': '#2C3E50',
    'text_color': '#ECF0F1',
    'button_color': '#3498DB',
    'item_bg_color': '#34495E',
    'item_text_color': '#ECF0F1',
    'size': (300, 450),
    'position': (100, 100),
}


def _path(filename):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


class ModernToDoWidget(DraggableWidget):
    def __init__(self):
        super().__init__()
        self.tasks = self.load_tasks()
        self.initUI()

    def load_config(self):
        config = dict(DEFAULT_CONFIG)
        try:
            with open(_path('modern_todo_widget_config.json'), encoding='utf-8') as f:
                config.update(json.load(f))
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as e:
            logger.error(f"Kon de instellingen niet lezen: {e}")
        return config

    def save_config(self):
        try:
            with open(_path('modern_todo_widget_config.json'), 'w', encoding='utf-8') as f:
                json.dump(self.config, f)
        except OSError as e:
            logger.error(f"Kon de instellingen niet opslaan: {e}")

    def load_tasks(self):
        try:
            with open(_path('modern_todo_widget_tasks.json'), encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as e:
            logger.error(f"Kon de taken niet lezen: {e}")
        return []

    def save_tasks(self):
        """Bewaar de lijst zoals ze nu op het scherm staat."""
        self.tasks = []
        for row in range(self.task_list.count()):
            item = self.task_list.item(row)
            self.tasks.append({'text': item.text(), 'completed': item.checkState() == Qt.CheckState.Checked})
        path = _path('modern_todo_widget_tasks.json')
        try:
            # Eerst naast het bestand schrijven: zo raakt de lijst nooit half opgeslagen.
            with open(path + '.new', 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f)
            os.replace(path + '.new', path)
        except OSError as e:
            logger.error(f"Kon de taken niet opslaan: {e}")

    def initUI(self):
        # Eén geheel in plaats van losse blokjes: teken de achtergrond uit updateStyle().
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, False)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        self.title = QLabel(t('To do'))
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title)

        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText(t('Enter a new task…'))
        self.input_field.returnPressed.connect(self.add_task)
        input_layout.addWidget(self.input_field)
        self.add_button = QPushButton(t('Add'))
        self.add_button.clicked.connect(self.add_task)
        input_layout.addWidget(self.add_button)
        layout.addLayout(input_layout)

        self.task_list = QListWidget()
        self.task_list.setSpacing(2)
        self.task_list.setWordWrap(True)
        self.task_list.setToolTip(t('Double-click a task to change it'))
        self.task_list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        layout.addWidget(self.task_list)

        button_layout = QHBoxLayout()
        self.remove_button = QPushButton(t('Remove'))
        self.remove_button.clicked.connect(self.remove_task)
        button_layout.addWidget(self.remove_button)
        self.clear_button = QPushButton(t('Remove finished'))
        self.clear_button.clicked.connect(self.remove_finished)
        button_layout.addWidget(self.clear_button)
        layout.addLayout(button_layout)

        self.setMinimumSize(250, 350)
        self.resize(*self.config['size'])
        self.move(*self.config['position'])

        self.updateStyle()
        for task in self.tasks:
            self._add_item(task['text'], task.get('completed', False))
        # Afvinken, hernoemen en verslepen worden allemaal meteen bewaard.
        self.task_list.itemChanged.connect(self._on_item_changed)
        self.task_list.model().rowsMoved.connect(lambda *_: self.save_tasks())

    def updateStyle(self):
        config = self.config
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {config['bg_color']};
                color: {config['text_color']};
                border-radius: 10px;
            }}
            QLabel {{
                font-weight: bold;
            }}
            QLineEdit {{
                background-color: {config['item_bg_color']};
                color: {config['item_text_color']};
                border: none;
                padding: 5px;
                border-radius: 5px;
            }}
            QPushButton {{
                background-color: {config['button_color']};
                color: {config['text_color']};
                border: none;
                padding: 5px 10px;
                border-radius: 5px;
            }}
            QPushButton:hover {{
                background-color: {self.lighten_color(config['button_color'])};
            }}
            QListWidget {{
                background-color: {config['item_bg_color']};
                color: {config['item_text_color']};
                border: none;
                border-radius: 5px;
            }}
            QListWidget::item {{
                padding: 5px;
                border-radius: 3px;
            }}
            QListWidget::item:selected {{
                background-color: {self.lighten_color(config['item_bg_color'])};
                color: {config['item_text_color']};
            }}
        """)
        self.adjustFontSize()

    @staticmethod
    def lighten_color(color, factor=1.3):
        color = QColor(color)
        return QColor.fromHsl(max(color.hslHue(), 0), color.hslSaturation(),
                              min(round(color.lightness() * factor), 255)).name()

    def adjustFontSize(self):
        font = QFont()
        font.setPixelSize(max(1, int(self.height() * 0.05)))  # 5% van de hoogte
        font.setBold(True)
        self.title.setFont(font)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'title'):
            self.adjustFontSize()
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def moveEvent(self, event):
        super().moveEvent(event)
        self.config['position'] = (self.x(), self.y())
        self.save_config()

    def _add_item(self, text, completed=False):
        item = QListWidgetItem(text)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsEditable | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Checked if completed else Qt.CheckState.Unchecked)
        self._show_completed(item)
        self.task_list.addItem(item)

    @staticmethod
    def _show_completed(item):
        font = item.font()
        font.setStrikeOut(item.checkState() == Qt.CheckState.Checked)
        item.setFont(font)

    def _on_item_changed(self, item):
        self.task_list.blockSignals(True)  # het lettertype aanpassen telt ook als wijziging
        self._show_completed(item)
        self.task_list.blockSignals(False)
        if not item.text().strip():  # leeggemaakt: dan mag de taak weg
            self.task_list.takeItem(self.task_list.row(item))
        self.save_tasks()

    def add_task(self):
        text = self.input_field.text().strip()
        if text:
            self._add_item(text)
            self.input_field.clear()
            self.save_tasks()

    def remove_task(self):
        row = self.task_list.currentRow()
        if row >= 0:
            self.task_list.takeItem(row)
            self.save_tasks()

    def remove_finished(self):
        for row in reversed(range(self.task_list.count())):
            if self.task_list.item(row).checkState() == Qt.CheckState.Checked:
                self.task_list.takeItem(row)
        self.save_tasks()

    def updateConfig(self, new_config):
        self.config.update(new_config)
        self.updateStyle()
        self.save_config()

    def openSettings(self):
        ModernToDoSettingsDialog(self).exec()


class ModernToDoSettingsDialog(WidgetSettingsDialog):
    def add_behavior_section(self, layout):
        pass  # er valt niets te verversen

    def add_custom_section(self, layout):
        form = self.form_section(layout, t('Colors'))
        self.color_buttons = {}
        for key, label in (('bg_color', t('Background:')), ('text_color', t('Text:')),
                           ('button_color', t('Buttons:')), ('item_bg_color', t('List background:')),
                           ('item_text_color', t('List text:'))):
            self.color_buttons[key] = ColorButton(self.widget.config[key])
            form.addRow(label, self.color_buttons[key])

    def get_config(self):
        return {key: button.color() for key, button in self.color_buttons.items()}


# Important: The class must be named 'Widget' for the loader to recognize it
Widget = ModernToDoWidget
