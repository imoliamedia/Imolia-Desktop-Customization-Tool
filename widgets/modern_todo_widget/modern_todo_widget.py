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
from PyQt6.QtWidgets import (QAbstractItemView, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                             QPushButton, QVBoxLayout)

from src.utils.draggable_widget import PanelSettingsDialog, PanelWidget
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
    '{count} open': '{count} open',
})

logger = logging.getLogger('DesktopCustomizer.ModernTodoWidget')

DEFAULT_CONFIG = {
    'panel_text_color': '#ffffff',
    'bg_opacity': 100,
    'size': (300, 400),
    'position': (100, 100),
}


def _path(filename):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


class ModernToDoWidget(PanelWidget):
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
        self._show_count()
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
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 10, 12, 14)

        header = QHBoxLayout()
        self.title = QLabel(t('To do'))
        self.title.setObjectName('title')
        header.addWidget(self.title)
        header.addStretch()
        self.count_label = QLabel()
        self.count_label.setObjectName('dim')
        header.addWidget(self.count_label)
        layout.addLayout(header)

        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText(t('Enter a new task…'))
        self.input_field.returnPressed.connect(self.add_task)
        input_layout.addWidget(self.input_field)
        self.add_button = QPushButton(t('Add'))
        self.add_button.setObjectName('accent')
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

        self.setMinimumSize(230, 250)
        self.resize(*self.config['size'])
        self.move(*self.config['position'])

        self.updateStyle()
        for task in self.tasks:
            self._add_item(task['text'], task.get('completed', False))
        self._show_count()
        # Afvinken, hernoemen en verslepen worden allemaal meteen bewaard.
        self.task_list.itemChanged.connect(self._on_item_changed)
        self.task_list.model().rowsMoved.connect(lambda *_: self.save_tasks())

    def _show_count(self):
        count = sum(self.task_list.item(row).checkState() != Qt.CheckState.Checked
                    for row in range(self.task_list.count()))
        self.count_label.setText(t('{count} open', count=count))

    def resizeEvent(self, event):
        super().resizeEvent(event)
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

    def openSettings(self):
        ModernToDoSettingsDialog(self).exec()


class ModernToDoSettingsDialog(PanelSettingsDialog):
    pass


# Important: The class must be named 'Widget' for the loader to recognize it
Widget = ModernToDoWidget
