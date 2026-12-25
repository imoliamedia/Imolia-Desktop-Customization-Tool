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
Voorbeeldwidget: een begroeting, de datum en een teller.

Zo gebruik je dit bestand:
1. Geef het een eigen naam, bijvoorbeeld mijn_widget.py.
2. Zet het in de widgetmap (Instellingen > Map openen).
3. Klik op Vernieuwen en zet de widget aan.
4. Pas aan wat je wil, en start het programma daarna opnieuw.

Uitleg: docs/WIDGET_DEVELOPMENT.nl.md

Dependencies:
PyQt6>=6.5
"""

import json
import logging
import os

from PyQt6.QtCore import QDateTime, QTimer
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout

from src.utils.draggable_widget import PanelSettingsDialog, PanelWidget
from src.utils.i18n import native_locale

# 1. Naam, uitleg en icoon. Die zie je in de lijst van de instellingen.
WIDGET_NAME = 'Mijn widget'
WIDGET_DESCRIPTION = 'Een begroeting, de datum en een teller.'
WIDGET_ICON = '👋'

# Hier komen de instellingen: naast dit bestand, met dezelfde naam en _config.json erachter.
CONFIG_FILE = os.path.splitext(os.path.abspath(__file__))[0] + '_config.json'

# Meldingen komen in app.log (Instellingen > Algemeen > Logbestanden).
logger = logging.getLogger('DesktopCustomizer.MijnWidget')


class MijnWidget(PanelWidget):
    """PanelWidget geeft het donkere paneel, en zorgt voor verslepen en vergroten."""

    def __init__(self):
        super().__init__()  # leest ook load_config(), het resultaat staat in self.config
        self.build()
        self.updateStyle()
        self.show_values()

        # 2. Iets herhalen: elke seconde de datum en het uur bijwerken.
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.show_time)
        self.timer.start(1000)

    # 3. Instellingen lezen en bewaren. Plaats en grootte komen er vanzelf bij.
    def load_config(self):
        config = {
            'name': 'wereld',
            'count': 0,
            'panel_text_color': '#ffffff',
            'bg_opacity': 100,
            'size': (280, 130),
        }
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, encoding='utf-8') as f:
                    config.update(json.load(f))
            except (OSError, ValueError) as e:
                logger.warning(f'Instellingen niet gelezen: {type(e).__name__}')
        return config

    def save_config(self):
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.config, f)

    # 4. Wat er in de widget staat.
    def build(self):
        self.title = QLabel()
        self.title.setObjectName('title')  # vet, voor een titel
        self.time = QLabel()
        self.time.setObjectName('dim')  # lichter, voor minder belangrijke tekst
        self.counter = QLabel()
        button = QPushButton('+1')
        button.setObjectName('accent')  # blauw, voor de belangrijkste knop
        button.clicked.connect(self.add_one)

        row = QHBoxLayout()
        row.addWidget(self.counter)
        row.addStretch()
        row.addWidget(button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 16)
        layout.addWidget(self.title)
        layout.addWidget(self.time)
        layout.addStretch()
        layout.addLayout(row)
        self.setMinimumSize(220, 120)

    def show_values(self):
        self.title.setText(f"Hallo, {self.config['name']}!")
        self.counter.setText(f"Teller: {self.config['count']}")
        self.show_time()

    def show_time(self):
        self.time.setText(native_locale().toString(QDateTime.currentDateTime(), 'dddd d MMMM, HH:mm'))

    # 5. Iets doen als er op de knop geklikt wordt.
    def add_one(self):
        self.config['count'] += 1
        self.save_config()
        self.show_values()

    # 6. Het instellingenvenster, achter het tandwiel in de lijst.
    def openSettings(self):
        MijnWidgetSettings(self).exec()

    def updateConfig(self, new_config):
        super().updateConfig(new_config)  # bewaart de waarden en past de kleuren toe
        self.show_values()


class MijnWidgetSettings(PanelSettingsDialog):
    def add_custom_section(self, layout):
        form = self.form_section(layout, 'Begroeting')
        self.name_input = QLineEdit(self.widget.config['name'])
        form.addRow('Naam:', self.name_input)
        self.add_appearance_section(layout)  # tekstkleur en dekking van de achtergrond

    def get_config(self):
        return {**super().get_config(), 'name': self.name_input.text()}


# 7. Deze regel is verplicht: zo herkent het programma dit bestand als widget.
Widget = MijnWidget
