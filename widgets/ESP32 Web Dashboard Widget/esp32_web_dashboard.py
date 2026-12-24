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
ESP32 Web Dashboard Widget voor Imolia Desktop Customizer

Toont de webinterface van een lokaal netwerkapparaat (bv. een ESP32-project
met een ingebouwde webserver, zoals een klimaatkast, hydrocultuursysteem of
elk ander DIY-dashboard) rechtstreeks op je desktop. Je kunt meerdere
systemen configureren (naam + IP-adres of URL) en ertussen wisselen via de
dropdown bovenaan.

Dependencies:
PyQt6>=6.5
PyQt6-WebEngine>=6.5

"""

import json
import os
import logging

logger = logging.getLogger('DesktopCustomizer.ESP32WebDashboard')

from PyQt6.QtCore import QEvent, QPointF, QUrl, Qt
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout
# Probeer QtWebEngine te importeren met foutafhandeling
try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    HAS_WEBENGINE = True
except ImportError as e:
    HAS_WEBENGINE = False
    # De volledige foutmelding loggen (niet alleen "ontbreekt") is belangrijk:
    # dit kan ook een DLL-laadfout zijn terwijl PyQtWebEngine wél
    # geïnstalleerd is (bv. in een gepackagede executable).
    logger.error(f"PyQt6.QtWebEngineWidgets kon niet geladen worden: {e}")

from src.utils.draggable_widget import PanelSettingsDialog, PanelWidget
from src.utils.i18n import translator

WIDGET_NAME = {'en': 'Web dashboard', 'nl': 'Webdashboard'}
WIDGET_DESCRIPTION = {'en': 'Shows the web page of a device in your home, such as an ESP32 or a printer.',
                      'nl': 'Toont de webpagina van een toestel in huis, zoals een ESP32 of een printer.'}
WIDGET_ICON = '📡'

t = translator(nl={
    'Device:': 'Toestel:',
    'Reload': 'Herlaad',
    'The web view is not available: PyQt6-WebEngine is missing.': 'De webweergave is niet beschikbaar: PyQt6-WebEngine ontbreekt.',
    'No devices yet': 'Nog geen toestellen',
    'Add one in the settings of this widget (name and local IP address).': 'Voeg er een toe in de instellingen van deze widget (naam en lokaal IP-adres).',
    'Devices': 'Toestellen',
    'Add': 'Toevoegen',
    'Remove': 'Verwijderen',
    'Name:': 'Naam:',
    'e.g. 192.168.1.50': 'bv. 192.168.1.50',
    'IP address:': 'IP-adres:',
    'New device': 'Nieuw toestel',
})

# Gebaseerd op de eigen bestandsnaam (niet een vaste string!) zodat je dit
# widget-bestand kan kopiëren onder een andere naam om meerdere,
# onafhankelijke instanties tegelijk te tonen (bv. één per apparaat). Met
# een vaste bestandsnaam zouden alle kopieën hetzelfde configuratiebestand
# delen en elkaars instellingen (systemen, positie, grootte) overschrijven
# zodra er iets bewaard wordt - zichtbaar pas bij de volgende herstart.
CONFIG_FILENAME = os.path.splitext(os.path.basename(__file__))[0] + '_config.json'


class ESP32WebDashboardWidget(PanelWidget):
    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.systems = self.config.get('systems', [])
        self.initUI()

    def load_config(self):
        config_dir = os.path.dirname(__file__)
        config_path = os.path.join(config_dir, CONFIG_FILENAME)

        # Eenmalige migratie: dit bestand heette voorheen altijd
        # 'esp32_web_dashboard_widget_config.json', ongeacht de eigen
        # bestandsnaam. Bestaande installaties (dit widget-bestand nog
        # niet gekopieerd/hernoemd) zouden hun geconfigureerde systemen
        # anders kwijtraken zodra ze naar het nieuwe, per-bestand
        # configuratiebestand overschakelen.
        legacy_config_path = os.path.join(config_dir, 'esp32_web_dashboard_widget_config.json')
        if not os.path.exists(config_path) and os.path.exists(legacy_config_path):
            try:
                import shutil
                shutil.copyfile(legacy_config_path, config_path)
                logger.info(f"Configuratie gemigreerd van {legacy_config_path} naar {config_path}")
            except OSError as e:
                logger.warning(f"Kon oude configuratie niet migreren: {e}")

        default_config = {
            'systems': [],
            'current_system': 0,
            'size': (800, 600),
            'position': (100, 100)
        }
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    loaded_config = json.load(f)
                    default_config.update(loaded_config)
            except Exception as e:
                logger.error(f"Fout bij laden configuratie: {e}")
        return default_config

    def save_config(self):
        config_path = os.path.join(os.path.dirname(__file__), CONFIG_FILENAME)
        try:
            with open(config_path, 'w') as f:
                json.dump(self.config, f, indent=4)
            logger.info("Configuratie opgeslagen")
        except Exception as e:
            logger.error(f"Fout bij opslaan configuratie: {e}")

    def initUI(self):
        # Maak layout
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 10, 12, 14)
        layout.setSpacing(8)

        # Controls layout bovenaan
        controls_layout = QHBoxLayout()

        # System selector
        self.system_selector = QComboBox()
        self.update_system_selector()
        self.system_selector.currentIndexChanged.connect(self.change_system)
        controls_layout.addWidget(QLabel(t('Device:')))
        controls_layout.addWidget(self.system_selector, 1)

        # Reload button
        reload_button = QPushButton(t('Reload'))
        reload_button.clicked.connect(self.reload_page)
        controls_layout.addWidget(reload_button)

        layout.addLayout(controls_layout)

        # WebEngineView voor de webinterface (indien beschikbaar)
        if HAS_WEBENGINE:
            self.web_view = QWebEngineView()
            self.web_view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)  # Contextmenu uitschakelen
            # De webweergave vangt alle muisklikken zelf af (nodig om
            # knoppen/links op de webpagina te kunnen bedienen), waardoor
            # je de widget anders alleen via de smalle bovenbalk kon
            # verslepen. Met dit filter kan dat ook overal op de
            # webweergave, zolang je Alt ingedrukt houdt.
            self.web_view.installEventFilter(self)
            self._alt_dragging_from_webview = False
            layout.addWidget(self.web_view)
        else:
            # Fallback als WebEngine niet beschikbaar is
            self.web_view = QLabel(t('The web view is not available: PyQt6-WebEngine is missing.'))
            self.web_view.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(self.web_view)

        self.updateStyle()

        # Laad de huidige pagina
        self.load_current_system()

        self.setLayout(layout)

        # Stel grootte en positie in vanuit configuratie
        size = self.config.get('size', (800, 600))
        self.resize(*size)

        position = self.config.get('position', (100, 100))
        self.move(*position)

    def eventFilter(self, obj, event):
        """Laat de widget overal verslepen als Alt ingedrukt wordt gehouden.

        De webweergave (QWebEngineView) verwerkt muisklikken zelf, zodat
        knoppen/links op de ESP32-pagina blijven werken - zonder dit filter
        zou de widget dus alleen via de smalle bovenbalk te verslepen zijn.
        Zonder Alt gebeurt hier niets en werkt de webpagina zoals gewoonlijk.
        """
        if HAS_WEBENGINE and obj is self.web_view and event.type() in (
            QEvent.Type.MouseButtonPress, QEvent.Type.MouseMove, QEvent.Type.MouseButtonRelease
        ):
            if event.type() == QEvent.Type.MouseButtonPress and event.modifiers() & Qt.KeyboardModifier.AltModifier:
                self._alt_dragging_from_webview = True

            if self._alt_dragging_from_webview:
                local_pos = QPointF(self.mapFromGlobal(event.globalPosition().toPoint()))
                translated = QMouseEvent(
                    event.type(), local_pos, QPointF(event.globalPosition().toPoint()),
                    event.button(), event.buttons(), event.modifiers()
                )
                if event.type() == QEvent.Type.MouseButtonPress:
                    self.mousePressEvent(translated)
                elif event.type() == QEvent.Type.MouseMove:
                    self.mouseMoveEvent(translated)
                elif event.type() == QEvent.Type.MouseButtonRelease:
                    self.mouseReleaseEvent(translated)
                    self._alt_dragging_from_webview = False
                return True  # Niet ook nog eens door de webpagina laten verwerken

        return super().eventFilter(obj, event)

    def update_system_selector(self):
        """Update de systeem selector met de beschikbare systemen"""
        # Zonder blockSignals springt de keuze tijdens het vullen terug naar het eerste systeem.
        self.system_selector.blockSignals(True)
        self.system_selector.clear()
        for system in self.systems:
            self.system_selector.addItem(system['name'])
        self.system_selector.setCurrentIndex(self.config.get('current_system', 0))
        self.system_selector.blockSignals(False)

    def change_system(self, index):
        """Wissel naar een ander systeem"""
        if 0 <= index < len(self.systems):
            self.config['current_system'] = index
            self.save_config()
            self.load_current_system()

    def load_current_system(self):
        """Laad het huidige systeem in de webview"""
        if not self.systems:
            # Toon een bericht als er geen systemen zijn geconfigureerd
            if HAS_WEBENGINE:
                self.web_view.setHtml(
                    '<body style="font-family: Segoe UI, sans-serif; margin: 2em; color: #fff; background: #1f222a">'
                    f"<h2>{t('No devices yet')}</h2>"
                    f"<p>{t('Add one in the settings of this widget (name and local IP address).')}</p></body>")
            return

        current_index = self.config.get('current_system', 0)
        if current_index >= len(self.systems):
            current_index = 0
            self.config['current_system'] = 0
            self.save_config()

        # Zorg ervoor dat de combo box de juiste index heeft
        if self.system_selector.currentIndex() != current_index:
            self.system_selector.setCurrentIndex(current_index)

        # Laad het systeem
        system = self.systems[current_index]
        url = system['ip']
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url

        logger.info(f"Laden van systeem: {system['name']} op URL: {url}")

        if HAS_WEBENGINE:
            self.web_view.load(QUrl(url))

    def reload_page(self):
        """Herlaad de huidige pagina"""
        if HAS_WEBENGINE:
            self.load_current_system()  # niet reload(): dat herhaalt een mislukte foutpagina
            logger.info("Pagina herladen")

    def resizeEvent(self, event):
        """Verwerk resize event en sla nieuwe afmetingen op"""
        super().resizeEvent(event)
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def moveEvent(self, event):
        """Verwerk move event en sla nieuwe positie op"""
        super().moveEvent(event)
        self.config['position'] = (self.x(), self.y())
        self.save_config()

    def updateConfig(self, new_config):
        """Werk configuratie bij"""
        super().updateConfig(new_config)
        self.systems = self.config.get('systems', [])
        self.update_system_selector()
        self.load_current_system()

    def openSettings(self):
        """Open instellingen dialoog"""
        ESP32WebDashboardSettingsDialog(self).exec()


class ESP32WebDashboardSettingsDialog(PanelSettingsDialog):
    def add_behavior_section(self, layout):
        pass  # de webpagina ververst zichzelf

    def add_custom_section(self, layout):
        # Een eigen kopie, zodat Annuleren echt niets wijzigt.
        self.systems = [dict(system) for system in self.widget.systems]

        form = self.form_section(layout, t('Devices'))
        row = QHBoxLayout()
        self.systems_list = QComboBox()
        self.systems_list.setMinimumWidth(200)
        row.addWidget(self.systems_list, 1)
        add_button = QPushButton(t('Add'))
        add_button.clicked.connect(self.add_system)
        row.addWidget(add_button)
        self.delete_button = QPushButton(t('Remove'))
        self.delete_button.clicked.connect(self.delete_system)
        row.addWidget(self.delete_button)
        for button in (add_button, self.delete_button):
            button.setAutoDefault(False)
        form.addRow(row)

        self.system_name = QLineEdit()
        self.system_name.setMinimumWidth(240)
        form.addRow(t('Name:'), self.system_name)
        self.system_ip = QLineEdit()
        self.system_ip.setMinimumWidth(240)
        self.system_ip.setPlaceholderText(t('e.g. 192.168.1.50'))
        form.addRow(t('IP address:'), self.system_ip)

        # Wat je typt geldt meteen voor het gekozen toestel; er is geen aparte knop nodig.
        self.system_name.textEdited.connect(self._name_edited)
        self.system_ip.textEdited.connect(self._ip_edited)
        self.systems_list.currentIndexChanged.connect(self._show_system)
        self._fill_list(min(self.widget.config.get('current_system', 0), len(self.systems) - 1))
        self.add_appearance_section(layout)

    def _fill_list(self, index):
        self.systems_list.blockSignals(True)
        self.systems_list.clear()
        self.systems_list.addItems([system['name'] for system in self.systems])
        self.systems_list.setCurrentIndex(index)
        self.systems_list.blockSignals(False)
        self._show_system(index)

    def _show_system(self, index):
        exists = 0 <= index < len(self.systems)
        self.system_name.setText(self.systems[index]['name'] if exists else '')
        self.system_ip.setText(self.systems[index]['ip'] if exists else '')
        for control in (self.systems_list, self.system_name, self.system_ip, self.delete_button):
            control.setEnabled(exists)

    def _name_edited(self, text):
        index = self.systems_list.currentIndex()
        self.systems[index]['name'] = text
        self.systems_list.setItemText(index, text)

    def _ip_edited(self, text):
        self.systems[self.systems_list.currentIndex()]['ip'] = text.strip()

    def add_system(self):
        self.systems.append({'name': t('New device'), 'ip': ''})
        self._fill_list(len(self.systems) - 1)
        self.system_name.setFocus()
        self.system_name.selectAll()

    def delete_system(self):
        index = self.systems_list.currentIndex()
        if 0 <= index < len(self.systems):
            del self.systems[index]
            self._fill_list(min(index, len(self.systems) - 1))

    def get_config(self):
        systems = [s for s in self.systems if s['ip']]
        # Het toestel dat nu getoond wordt blijft gekozen, ook als er een ander verwijderd is.
        current = self.widget.config.get('current_system', 0)
        shown = self.widget.systems[current]['ip'] if current < len(self.widget.systems) else None
        index = next((i for i, s in enumerate(systems) if s['ip'] == shown), 0)
        return {**super().get_config(), 'systems': systems, 'current_system': index}


# De Widget-klasse moet deze naam hebben voor de loader
Widget = ESP32WebDashboardWidget
