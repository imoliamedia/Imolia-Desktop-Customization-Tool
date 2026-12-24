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

"""Het instellingenvenster: links de onderdelen, rechts de inhoud.

Wijzigingen gelden meteen; er is geen aparte knop om op te slaan.
"""

import os

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QButtonGroup, QComboBox, QDialog, QFrame, QHBoxLayout, QLabel, QMessageBox,
                             QProgressBar, QPushButton, QScrollArea, QStackedWidget, QVBoxLayout, QWidget)

from src.config import APP_NAME, APP_VERSION, GITHUB_URL, PUBLISHER, WEBSITE_URL, app_data_dir
from src.gui.theme import IconTile, Switch, app_icon, link, px, style_window
from src.utils.i18n import AUTO, LANGUAGES, set_language, tr
from src.utils.widget_seeder import default_state_path, seed_default_widgets

DEFAULT_SYMBOL = '🧩'


def _label(text, name=None, wrap=False):
    label = QLabel(text)
    if name:
        label.setObjectName(name)
    label.setWordWrap(wrap)
    return label


def _breakable(path):
    """Laat een lang pad na elke map afbreken; anders duwt het de knoppen uit beeld."""
    return path.replace('\\', '\\\u200b')


def _button(text, handler, name=None, tooltip=''):
    button = QPushButton(text)
    if name:
        button.setObjectName(name)
    button.setToolTip(tooltip)
    button.setAutoDefault(False)
    button.clicked.connect(lambda: handler())
    return button


class Card(QFrame):
    """Kader met symbool, titel en uitleg; rechts is plaats voor bediening."""

    def __init__(self, title, description='', symbol=None):
        super().__init__()
        self.setObjectName('card')
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(px(14), px(12), px(14), px(12))
        self.row.setSpacing(px(12))
        if symbol:
            self.row.addWidget(IconTile(symbol), 0, Qt.AlignmentFlag.AlignTop)
        self.texts = QVBoxLayout()
        self.texts.setSpacing(px(2))
        self.title = _label(title, 'cardTitle')
        self.texts.addWidget(self.title)
        if description:
            self.texts.addWidget(_label(description, 'muted', wrap=True))
        self.row.addLayout(self.texts, 1)


class WidgetCard(Card):
    """Eén widget in de lijst: aan/uit, zijn instellingen en zo nodig een installatieknop."""

    def __init__(self, window, info, active, ready):
        super().__init__(info.title(), info.description(), info.symbol or DEFAULT_SYMBOL)
        self.window_ = window
        self.name = info.name
        self.ready = ready

        self.status = _label('', 'error', wrap=True)
        self.status.hide()
        self.texts.addWidget(self.status)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.hide()
        self.texts.addWidget(self.progress)

        self.settings_button = _button('⚙', lambda: window.open_widget_settings(self.name), 'icon',
                                       tr('Settings of this widget'))
        self.settings_button.setFixedSize(px(34), px(34))
        self.settings_button.setAccessibleName(f"{tr('Settings of this widget')}: {info.title()}")
        self.install_button = _button(tr('Install'), lambda: window.install_widget(self.name))
        self.switch = Switch()
        self.switch.setAccessibleName(info.title())
        self.switch.setChecked(active)
        self.switch.clicked.connect(lambda checked: window.set_widget_active(self.name, checked))
        for control in (self.settings_button, self.install_button, self.switch):
            self.row.addWidget(control)
        if not ready:
            self.show_status(tr('This widget needs extra packages before you can use it.'), error=False)
        self.update_controls()

    def update_controls(self):
        self.settings_button.setVisible(self.switch.isChecked())
        self.install_button.setVisible(not self.ready)
        self.switch.setVisible(self.ready)

    def show_status(self, text, error):
        self.status.setObjectName('error' if error else 'muted')
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
        self.status.setText(text)
        self.status.setVisible(bool(text))

    def set_installing(self, busy):
        self.install_button.setEnabled(not busy)
        self.progress.setVisible(busy)
        if busy:
            self.progress.setRange(0, 0)  # onbepaald


class SettingsWindow(QDialog):
    language_changed = pyqtSignal()

    def __init__(self, settings, overlay):
        super().__init__()
        self.settings = settings
        self.overlay = overlay
        self.manager = overlay.widget_manager
        self.cards = {}
        self._messages = {}  # widgetnaam -> (bezig, tekst, is_fout) van een installatie

        self.setWindowIcon(app_icon())
        self.resize(px(860), px(640))
        self.setMinimumSize(px(680), px(460))
        self._outer = QHBoxLayout(self)
        self._outer.setContentsMargins(0, 0, 0, 0)
        self._content = None

        self.manager.install_status.connect(self.on_install_status)
        self.manager.install_complete.connect(self.on_install_complete)

    def open_window(self):
        if not self.isVisible():
            self.manager.scan_widgets()
            self.build(0)
        self.show()
        self.raise_()
        self.activateWindow()

    # -- opbouw -----------------------------------------------------------

    def build(self, page):
        """Bouw het venster op in de huidige taal en het huidige thema."""
        style_window(self)
        self.setWindowTitle(f"{APP_NAME} - {tr('Settings')}")
        if self._content:
            self._outer.removeWidget(self._content)
            self._content.hide()
            self._content.deleteLater()
        self._content = QWidget()
        layout = QHBoxLayout(self._content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.pages = QStackedWidget()
        layout.addWidget(self._sidebar())
        layout.addWidget(self.pages, 1)
        self.pages.addWidget(self._widgets_page())
        self.pages.addWidget(self._general_page())
        self.pages.addWidget(self._about_page())
        self._outer.addWidget(self._content)
        self.show_page(page)

    def _sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName('sidebar')
        sidebar.setFixedWidth(px(200))
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(px(12), px(20), px(12), px(16))
        layout.setSpacing(px(4))

        name = _label(APP_NAME, 'cardTitle', wrap=True)
        name.setContentsMargins(px(12), 0, 0, px(12))
        layout.addWidget(name)

        self.nav = QButtonGroup(self._content)
        for index, text in enumerate((tr('Widgets'), tr('General'), tr('About'))):
            button = _button(text, lambda i=index: self.show_page(i))
            button.setCheckable(True)
            self.nav.addButton(button, index)
            layout.addWidget(button)
        layout.addStretch()
        version = _label(tr('Version {version}', version=APP_VERSION), 'muted')
        version.setContentsMargins(px(12), 0, 0, 0)
        layout.addWidget(version)
        return sidebar

    def show_page(self, index):
        self.nav.button(index).setChecked(True)
        self.pages.setCurrentIndex(index)

    @staticmethod
    def _page(title, subtitle):
        """Lege pagina met kop. Geeft (pagina, kop-rij, layout voor de inhoud)."""
        page = QWidget()
        page.setObjectName('page')
        layout = QVBoxLayout(page)
        layout.setContentsMargins(px(28), px(22), px(16), px(16))
        layout.setSpacing(px(14))
        header = QHBoxLayout()
        texts = QVBoxLayout()
        texts.addWidget(_label(title, 'title'))
        subtitle_label = _label(subtitle, 'muted', wrap=True)
        texts.addWidget(subtitle_label)
        header.addLayout(texts, 1)
        header.setContentsMargins(0, 0, px(12), 0)
        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName('page')
        content = QVBoxLayout(inner)
        content.setContentsMargins(0, 0, px(12), 0)
        content.setSpacing(px(8))
        scroll.setWidget(inner)
        layout.addWidget(scroll, 1)
        return page, header, content, subtitle_label

    # -- pagina Widgets ---------------------------------------------------

    def _widgets_page(self):
        page, header, content, self.counter = self._page(tr('Widgets'), ' ')
        header.addWidget(_button(tr('Refresh'), self.refresh_widgets, tooltip=tr('Look for new widgets in the folder')))
        header.addWidget(_button(tr('Open folder'), self.open_widget_folder))

        self.cards = {}
        active = self.active_widgets()
        infos = [self.manager.get_widget_info(name) for name in self.manager.get_available_widgets()]
        infos.sort(key=lambda info: (info.name not in active, info.title().lower()))
        for info in infos:
            ready, _ = self.manager.check_dependencies(info.name)
            card = WidgetCard(self, info, info.name in active, ready)
            self.cards[info.name] = card
            content.addWidget(card)
            if info.name in self._messages:
                self._show_message(info.name)
        if not infos:
            content.addWidget(_label(tr('There are no widgets in the folder yet.'), 'muted'))
        content.addStretch()
        self._update_counter()
        return page

    def active_widgets(self):
        return list(self.settings.get('active_widgets', []))

    def _update_counter(self):
        count = sum(card.switch.isChecked() for card in self.cards.values())
        self.counter.setText(tr('Switch on what you want to see on your desktop. {count} of {total} are on.',
                                count=count, total=len(self.cards)))

    def set_widget_active(self, name, active):
        """Zet een widget meteen aan of uit."""
        names = [n for n in self.active_widgets() if n != name] + ([name] if active else [])
        self.settings.set('active_widgets', names)
        self.overlay.load_active_widgets()
        card = self.cards.get(name)
        if active and name not in self.overlay.widgets:
            # Starten mislukte (de melding is al getoond): niet elke keer opnieuw proberen.
            self.settings.set('active_widgets', [n for n in names if n != name])
            if card:
                card.switch.setChecked(False)
        if card:
            card.update_controls()
        self._update_counter()

    def open_widget_settings(self, name):
        if name in self.overlay.widgets:
            self.overlay.widgets[name].openSettings()

    def refresh_widgets(self):
        self.manager.scan_widgets()
        self.build(0)

    def open_widget_folder(self):
        os.startfile(self.manager.widget_dir)

    def restore_default_widgets(self):
        """Zet meegeleverde widgets terug die de gebruiker eerder heeft verwijderd."""
        restored = seed_default_widgets(self.manager.widget_dir, default_state_path(), restore_missing=True)
        self.manager.scan_widgets()
        names = [info.title() for info in map(self.manager.get_widget_info, restored) if info]
        self.build(1)
        QMessageBox.information(
            self, tr('Restore bundled widgets'),
            tr('Restored: {names}', names=', '.join(names)) if names else tr('All bundled widgets are already there.'))

    # -- installeren van pakketten ----------------------------------------

    def install_widget(self, name):
        self._messages[name] = (True, tr('Preparing installation…'), False)
        self._show_message(name)
        self.manager.install_dependencies(name)

    def on_install_status(self, name, text):
        self._messages[name] = (True, text, False)
        self._show_message(name)

    def on_install_complete(self, name, success, error):
        if success:
            self._messages[name] = (False, tr('Installed. You can switch the widget on now.'), False)
        else:
            self._messages[name] = (False, tr('Installation failed: {error}', error=error.strip()[-400:]), True)
        self._show_message(name)

    def _show_message(self, name):
        card = self.cards.get(name)
        if not card:
            return
        busy, text, is_error = self._messages[name]
        card.show_status(text, is_error)
        card.set_installing(busy)
        if not busy and not is_error:
            card.ready = True
            del self._messages[name]
        card.update_controls()

    # -- pagina's Algemeen en Over ----------------------------------------

    def _general_page(self):
        page, _, content, _ = self._page(tr('General'), tr('Settings for the whole program.'))

        card = Card(tr('Language'), tr('The language of the program and of the bundled widgets.'), '🌐')
        self.language_combo = QComboBox()
        self.language_combo.setAccessibleName(tr('Language'))
        self.language_combo.addItem(tr('Automatic (Windows)'), AUTO)
        for code, name in LANGUAGES.items():
            self.language_combo.addItem(name, code)
        self.language_combo.setCurrentIndex(max(0, self.language_combo.findData(self.settings.get('language', AUTO))))
        self.language_combo.activated.connect(lambda: self.change_language(self.language_combo.currentData()))
        card.row.addWidget(self.language_combo)
        content.addWidget(card)

        card = Card(tr('Widgets folder'), _breakable(self.manager.widget_dir), '📁')
        card.row.addWidget(_button(tr('Open folder'), self.open_widget_folder))
        content.addWidget(card)

        card = Card(tr('Bundled widgets'), tr('Bring back bundled widgets that you deleted. '
                                              'Your own changes are kept.'), '♻️')
        card.row.addWidget(_button(tr('Restore'), self.restore_default_widgets))
        content.addWidget(card)

        card = Card(tr('Log files'), tr('Useful when something does not work.'), '📄')
        card.row.addWidget(_button(tr('Open folder'),
                                   lambda: os.startfile(os.path.join(app_data_dir(), 'logs'))))
        content.addWidget(card)
        content.addStretch()
        return page

    def change_language(self, choice):
        self.settings.set('language', choice)
        set_language(choice)
        self.overlay.reload_widgets()
        self.build(1)
        self.language_changed.emit()

    def _about_page(self):
        page, _, content, _ = self._page(
            tr('About'), tr('{app} puts movable widgets on your Windows desktop.', app=APP_NAME))
        for symbol, title, text, url, label in (
                ('🌐', tr('Made by {name}', name=PUBLISHER), tr('Websites and custom web apps, from Belgium.'),
                 WEBSITE_URL, WEBSITE_URL.removeprefix('https://')),
                ('💾', tr('Version {version}', version=APP_VERSION), tr('Free and open source.'),
                 f'{GITHUB_URL}/releases', tr('Check for new versions')),
                ('🧩', tr('More widgets'), tr('Download widgets or learn how to make your own.'),
                 f'{GITHUB_URL}/tree/main/widgets', tr('View on GitHub')),
                ('💬', tr('Problem or idea?'), tr('Report it on GitHub.'),
                 f'{GITHUB_URL}/issues', tr('Open GitHub')),
                ('⚖️', tr('License'), 'GNU General Public License v3.0',
                 'https://www.gnu.org/licenses/gpl-3.0.html', tr('Read the license'))):
            card = Card(title, text, symbol)
            target = _label(link(url, label))
            target.setOpenExternalLinks(True)
            card.row.addWidget(target)
            content.addWidget(card)
        content.addStretch()
        return page
