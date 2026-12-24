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

"""Nederlandse teksten van de app. De Engelse tekst uit de code is de sleutel (zie src/utils/i18n.py)."""

TEXTS = {
    # Systeemvak en meldingen
    'Settings…': 'Instellingen…',
    'Show or hide widgets': 'Widgets tonen of verbergen',
    'Exit': 'Afsluiten',
    'Error': 'Fout',
    'Error: {error}': 'Foutmelding: {error}',
    "The widget '{name}' could not be loaded.": "De widget '{name}' kon niet worden geladen.",
    '{app} is already running.\n\nYou can find its icon in the system tray, next to the clock '
    '(perhaps behind the ^ arrow).':
        '{app} draait al.\n\nJe vindt het icoon in het systeemvak, naast de klok '
        '(mogelijk achter het pijltje ^).',
    'An unexpected error occurred.\n\n{error}\n\nThe program keeps running; this message is shown only '
    'once for the same error. You can find details in the log file:\n{log}':
        'Er is een onverwachte fout opgetreden.\n\n{error}\n\nHet programma blijft actief; deze melding '
        'verschijnt niet opnieuw voor dezelfde fout. Details staan in het logbestand:\n{log}',
    'The program could not be started.\n\nYou can find details in the log file:\n{log}':
        'Het programma kon niet worden gestart.\n\nDetails staan in het logbestand:\n{log}',

    # Instellingenvenster
    'Settings': 'Instellingen',
    'Widgets': 'Widgets',
    'General': 'Algemeen',
    'About': 'Over',
    'Version {version}': 'Versie {version}',
    'Refresh': 'Vernieuwen',
    'Look for new widgets in the folder': 'Zoek naar nieuwe widgets in de map',
    'Open folder': 'Map openen',
    'Settings of this widget': 'Instellingen van deze widget',
    'Install': 'Installeren',
    'This widget needs extra packages before you can use it.':
        'Deze widget heeft eerst extra pakketten nodig.',
    'There are no widgets in the folder yet.': 'Er staan nog geen widgets in de map.',
    'Switch on what you want to see on your desktop. {count} of {total} are on.':
        'Zet aan wat je op je bureaublad wilt zien. {count} van de {total} staan aan.',
    'Settings for the whole program.': 'Instellingen voor het hele programma.',
    'Language': 'Taal',
    'The language of the program and of the bundled widgets.':
        'De taal van het programma en van de meegeleverde widgets.',
    'Automatic (Windows)': 'Automatisch (Windows)',
    'Widgets folder': 'Widgetmap',
    'Bundled widgets': 'Meegeleverde widgets',
    'Bring back bundled widgets that you deleted. Your own changes are kept.':
        'Zet meegeleverde widgets terug die je hebt verwijderd. Je eigen aanpassingen blijven staan.',
    'Restore': 'Terugzetten',
    'Restore bundled widgets': 'Meegeleverde widgets terugzetten',
    'Restored: {names}': 'Teruggezet: {names}',
    'All bundled widgets are already there.': 'Alle meegeleverde widgets staan er al.',
    'Log files': 'Logbestanden',
    'Useful when something does not work.': 'Handig als er iets niet werkt.',
    '{app} puts movable widgets on your Windows desktop.':
        '{app} zet verplaatsbare widgets op je Windows-bureaublad.',
    'Appearance': 'Uiterlijk',
    'Text color:': 'Tekstkleur:',
    'Background opacity:': 'Dekking achtergrond:',
    'Made by {name}': 'Gemaakt door {name}',
    'Websites and custom web apps, from Belgium.': 'Websites en webapps op maat, uit België.',
    'Free and open source.': 'Gratis en open source.',
    'Check for new versions': 'Nieuwe versies bekijken',
    'More widgets': 'Meer widgets',
    'Download widgets or learn how to make your own.': 'Download widgets of leer er zelf een te maken.',
    'View on GitHub': 'Bekijken op GitHub',
    'Problem or idea?': 'Probleem of idee?',
    'Report it on GitHub.': 'Meld het op GitHub.',
    'Open GitHub': 'GitHub openen',
    'License': 'Licentie',
    'Read the license': 'Licentie lezen',

    # Pakketten installeren
    'Preparing installation…': 'Installatie voorbereiden…',
    'Installing {name}…': '{name} installeren…',
    'Could not install {name}: {error}': 'Kon {name} niet installeren: {error}',
    'Installed. You can switch the widget on now.': 'Geïnstalleerd. Je kunt de widget nu aanzetten.',
    'Installation failed: {error}': 'Installeren mislukt: {error}',

    # Instellingenvenster van een widget
    '{name} settings': 'Instellingen {name}',
    'Behavior': 'Gedrag',
    'Update interval:': 'Verversen elke:',
    'Save': 'Opslaan',
    'Cancel': 'Annuleren',
}
