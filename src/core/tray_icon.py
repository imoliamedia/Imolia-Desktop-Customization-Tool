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

from PyQt6.QtCore import QCoreApplication
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon

from src.config import APP_NAME
from src.gui.settings_window import SettingsWindow
from src.utils.i18n import tr


class SystemTrayIcon(QSystemTrayIcon):
    def __init__(self, icon, overlay, settings):
        super().__init__(icon)
        self.setToolTip(APP_NAME)
        self.overlay = overlay
        self.settings = settings
        self.settings_window = None
        self.menu = QMenu()
        self.setContextMenu(self.menu)
        self.build_menu()
        self.activated.connect(self.on_tray_icon_activated)

    def build_menu(self):
        """Vul het menu in de huidige taal."""
        self.menu.clear()
        self.menu.addAction(tr('Settings…'), self.open_settings)
        self.menu.addAction(tr('Show or hide widgets'), self.toggle_overlay)
        self.menu.addSeparator()
        self.menu.addAction(tr('Exit'), QCoreApplication.instance().quit)

    def on_tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.toggle_overlay()

    def toggle_overlay(self):
        self.overlay.setVisible(not self.overlay.isVisible())

    def open_settings(self):
        """Eén venster tegelijk; staat het al open, dan komt het naar voren."""
        if self.settings_window is None:
            self.settings_window = SettingsWindow(self.settings, self.overlay)
            self.settings_window.language_changed.connect(self.build_menu)
        self.settings_window.open_window()
