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
Pomodoro Timer Widget for Imolia Desktop Customizer

Dependencies:
PyQt6>=6.5
"""

import json
import logging
import os
import time

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (QApplication, QCheckBox, QHBoxLayout, QLabel, QPushButton, QSpinBox, QVBoxLayout)

from src.utils.draggable_widget import ColorButton, DraggableWidget, WidgetSettingsDialog
from src.utils.i18n import translator

WIDGET_NAME = {'en': 'Pomodoro timer', 'nl': 'Pomodoro-timer'}
WIDGET_DESCRIPTION = {'en': 'Work in blocks, with a short break in between.',
                      'nl': 'Werk in blokken, met telkens een korte pauze.'}
WIDGET_ICON = '🍅'

t = translator(nl={
    'Ready to start': 'Klaar om te beginnen',
    'Work': 'Werken',
    'Break': 'Pauze',
    'Long break': 'Lange pauze',
    '{phase} (paused)': '{phase} (gepauzeerd)',
    'Start': 'Start',
    'Pause': 'Pauzeren',
    'Resume': 'Verder',
    'Stop': 'Stoppen',
    'Finished today: {count}': 'Vandaag klaar: {count}',
    'Duration': 'Duur',
    'Work:': 'Werken:',
    'Break:': 'Pauze:',
    'Long break:': 'Lange pauze:',
    'Long break after:': 'Lange pauze na:',
    ' blocks': ' blokken',
    'Other': 'Overig',
    'Play a sound when a block ends': 'Geluid afspelen als een blok voorbij is',
    'Color:': 'Kleur:',
})

logger = logging.getLogger('DesktopCustomizer.PomodoroWidget')

DEFAULT_CONFIG = {
    'work_duration': 25,
    'break_duration': 5,
    'long_break_duration': 15,
    'blocks_before_long_break': 4,
    'sound': True,
    'color': '#FF6347',
    'size': (250, 170),
    'position': (100, 100),
}
WORK, BREAK, LONG_BREAK = 'Work', 'Break', 'Long break'
_DURATION_KEYS = {WORK: 'work_duration', BREAK: 'break_duration', LONG_BREAK: 'long_break_duration'}


def _path(filename):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


class PomodoroTimer(DraggableWidget):
    def __init__(self):
        super().__init__()
        self.phase = None           # None = gestopt
        self.blocks_done = 0
        self.blocks_date = time.localtime()[:3]
        self.remaining_time = 0
        self._ends_at = None        # None = gepauzeerd of gestopt
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)
        self.initUI()

    def load_config(self):
        config = dict(DEFAULT_CONFIG)
        try:
            with open(_path('pomodoro_timer_config.json'), encoding='utf-8') as f:
                config.update(json.load(f))
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as e:
            logger.error(f"Kon de instellingen niet lezen: {e}")
        return config

    def save_config(self):
        try:
            with open(_path('pomodoro_timer_config.json'), 'w', encoding='utf-8') as f:
                json.dump(self.config, f)
        except OSError as e:
            logger.error(f"Kon de instellingen niet opslaan: {e}")

    def initUI(self):
        # Eén geheel in plaats van losse blokjes: teken de achtergrond uit updateStyle().
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, False)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        layout = QVBoxLayout(self)
        self.timer_label = QLabel()
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.timer_label.setStyleSheet('font-size: 36px; font-weight: bold;')
        layout.addWidget(self.timer_label)
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        self.count_label = QLabel()
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.count_label)

        buttons = QHBoxLayout()
        self.start_button = QPushButton()
        self.start_button.clicked.connect(self.start_or_pause)
        buttons.addWidget(self.start_button)
        self.stop_button = QPushButton(t('Stop'))
        self.stop_button.clicked.connect(self.stop_timer)
        buttons.addWidget(self.stop_button)
        layout.addLayout(buttons)

        self.setMinimumSize(200, 150)
        self.resize(*self.config['size'])
        self.move(*self.config['position'])
        self.updateStyle()
        self.update_display()

    def updateStyle(self):
        color = self.config['color']
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {color};
                color: white;
                border-radius: 10px;
            }}
            QPushButton {{
                background-color: white;
                color: {color};
                border: none;
                padding: 5px 10px;
                border-radius: 5px;
            }}
            QPushButton:hover {{
                background-color: #f0f0f0;
            }}
            QPushButton:disabled {{
                background-color: #cccccc;
                color: #666666;
            }}
        """)

    def _begin(self, phase):
        self.phase = phase
        self.remaining_time = self.config[_DURATION_KEYS[phase]] * 60
        self._run()

    def _run(self):
        # Met een eindtijd in plaats van aftellen: zo blijft de timer juist lopen,
        # ook als de pc het even te druk heeft voor een tik.
        self._ends_at = time.monotonic() + self.remaining_time
        self.timer.start(250)
        self.update_display()

    def start_or_pause(self):
        if self.phase is None:
            self._begin(WORK)
        elif self._ends_at is None:
            self._run()
        else:
            self.update_timer()
            self.timer.stop()
            self._ends_at = None
            self.update_display()

    def stop_timer(self):
        self.timer.stop()
        self.phase = self._ends_at = None
        self.update_display()

    def update_timer(self):
        if self._ends_at is None:
            return
        self.remaining_time = max(0, round(self._ends_at - time.monotonic()))
        if self.remaining_time <= 0:
            self.switch_phase()
        self.update_display()

    def switch_phase(self):
        if self.phase == WORK:
            today = time.localtime()[:3]
            if today != self.blocks_date:
                self.blocks_date, self.blocks_done = today, 0
            self.blocks_done += 1
            is_long = self.blocks_done % self.config['blocks_before_long_break'] == 0
            self._begin(LONG_BREAK if is_long else BREAK)
        else:
            self._begin(WORK)
        if self.config['sound']:
            QApplication.beep()

    def update_display(self):
        seconds = self.config['work_duration'] * 60 if self.phase is None else self.remaining_time
        self.timer_label.setText(f'{seconds // 60:02d}:{seconds % 60:02d}')
        if self.phase is None:
            status, action = t('Ready to start'), t('Start')
        elif self._ends_at is None:
            status, action = t('{phase} (paused)', phase=t(self.phase)), t('Resume')
        else:
            status, action = t(self.phase), t('Pause')
        self.status_label.setText(status)
        self.start_button.setText(action)
        self.stop_button.setEnabled(self.phase is not None)
        self.count_label.setText(t('Finished today: {count}', count=self.blocks_done))

    def updateConfig(self, new_config):
        self.config.update(new_config)
        self.updateStyle()
        self.update_display()
        self.save_config()

    def openSettings(self):
        PomodoroSettingsDialog(self).exec()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def moveEvent(self, event):
        super().moveEvent(event)
        self.config['position'] = (self.x(), self.y())
        self.save_config()


class PomodoroSettingsDialog(WidgetSettingsDialog):
    def add_behavior_section(self, layout):
        config = self.widget.config
        form = self.form_section(layout, t('Duration'))
        self.spins = {}
        for key, label, maximum, suffix in (
                ('work_duration', t('Work:'), 120, ' min'),
                ('break_duration', t('Break:'), 60, ' min'),
                ('long_break_duration', t('Long break:'), 120, ' min'),
                ('blocks_before_long_break', t('Long break after:'), 10, t(' blocks'))):
            spin = QSpinBox()
            spin.setRange(1, maximum)
            spin.setSuffix(suffix)
            spin.setValue(int(config[key]))
            form.addRow(label, spin)
            self.spins[key] = spin

    def add_custom_section(self, layout):
        form = self.form_section(layout, t('Other'))
        self.sound_check = QCheckBox(t('Play a sound when a block ends'))
        self.sound_check.setChecked(bool(self.widget.config['sound']))
        form.addRow(self.sound_check)
        self.color_button = ColorButton(self.widget.config['color'])
        form.addRow(t('Color:'), self.color_button)

    def get_config(self):
        config = {key: spin.value() for key, spin in self.spins.items()}
        config.update(sound=self.sound_check.isChecked(), color=self.color_button.color())
        return config


# Important: The class must be named 'Widget' for the loader to recognize it
Widget = PomodoroTimer
