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

import sys
import os

# Configureer embedded Python als we in een PyInstaller executable zijn
if getattr(sys, 'frozen', False):
    # We zijn in een PyInstaller executable
    base_dir = os.path.dirname(sys.executable)

    # Zoek de embedded Python-map. In een onedir-build van PyInstaller 6.x+
    # staan gebundelde datas (zoals embedded_python) niet meer los naast de
    # exe, maar onder een '_internal'-submap (sys._MEIPASS) - vandaar dat
    # ook die locatie gecheckt wordt.
    _candidate_embedded_python_dirs = [os.path.join(base_dir, "embedded_python")]
    _meipass = getattr(sys, '_MEIPASS', None)
    if _meipass:
        _candidate_embedded_python_dirs.append(os.path.join(_meipass, "embedded_python"))

    embedded_python_dir = next(
        (p for p in _candidate_embedded_python_dirs if os.path.exists(p)),
        _candidate_embedded_python_dirs[0]
    )
    if os.path.exists(embedded_python_dir):
        # Voeg de embedded Python toe aan PATH
        os.environ['PATH'] = f"{embedded_python_dir};{os.environ.get('PATH', '')}"
        # Voeg embedded Python Scripts toe aan PATH
        scripts_dir = os.path.join(embedded_python_dir, "Scripts")
        if os.path.exists(scripts_dir):
            os.environ['PATH'] = f"{scripts_dir};{os.environ.get('PATH', '')}"

# Zorg ervoor dat alle Python modules beschikbaar zijn
if getattr(sys, 'frozen', False):
    # We runnen vanuit een PyInstaller executable
    base_dir = os.path.dirname(os.path.abspath(sys.executable))
else:
    # We runnen vanuit een Python script
    base_dir = os.path.dirname(os.path.abspath(__file__))

# Voeg base_dir toe aan sys.path voor imports
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

# QtWebEngine (ESP32 Web Dashboard widget) gebruikt GPU-compositing
# (Chromium/ANGLE) die kan botsen met de doorzichtige, randloze overlay
# waarin widgets zitten: bij interactie met de webweergave kon de Windows
# bureaubladcompositie (DWM) in de war raken, met een zwart scherm en een
# verdwenen taakbalk tot gevolg. Software-rendering forceren voor Chromium
# voorkomt dit conflict. Moet gezet worden vóórdat QtWebEngineWidgets voor
# het eerst wordt geladen, dus hier op module-niveau, ruim op tijd.
os.environ.setdefault(
    'QTWEBENGINE_CHROMIUM_FLAGS',
    '--disable-gpu --disable-gpu-compositing --disable-software-rasterizer'
)

# Laat Qt de webweergave ook zelf in software tekenen. Standaard schakelt
# QWebEngineView het HELE overlayvenster over op OpenGL; elke hertekening van
# een andere widget (klok, System Overview, ...) ging dan langs de videodriver,
# en daar lekte bij elke keer wat geheugen: ruim 400 MB per uur.
os.environ.setdefault('QT_QUICK_BACKEND', 'software')

# Qt 6 schaalt standaard alles mee met de schermschaal van Windows (125%, 150%, ...). Alle
# bewaarde plaatsen en maten van widgets zijn in echte pixels; met die schaling zouden ze
# verspringen en groter worden. De vensters van de app schalen zelf mee (src/gui/theme.py).
os.environ.setdefault('QT_ENABLE_HIGHDPI_SCALING', '0')

import traceback
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import QLockFile, Qt
from src.core.overlay import Overlay
from src.config import APP_NAME, app_data_dir
from src.core.tray_icon import SystemTrayIcon
from src.gui.theme import app_icon, prepare_application
from src.utils.i18n import AUTO, set_language, tr
from src.utils.settings import Settings
from src.utils.logger import setup_logger

# Moet gezet worden VÓÓRDAT er ergens een QApplication-instantie wordt
# aangemaakt (dus hier, op module-niveau, vóór main() draait). Widgets
# worden pas ná het aanmaken van de QApplication dynamisch geladen, dus we
# kunnen niet wachten tot een widget PyQt6.QtWebEngineWidgets zelf
# importeert - dan is het al te laat en faalt die import met:
# "QtWebEngineWidgets must be imported or Qt.ApplicationAttribute.AA_ShareOpenGLContexts must be
# set before a QCoreApplication instance is created". Dit trof de ESP32
# Web Dashboard widget, die QtWebEngineWidgets pas laadt op het moment dat
# hij wordt geactiveerd.
QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)

_logger = None  # wordt gezet in main(), gebruikt door de excepthook

# Onthoud welke fouten al een melding hebben getoond, zodat een fout die
# blijft terugkomen (bv. een widget-timer die elke seconde opnieuw faalt)
# niet elke keer opnieuw een pop-up geeft. Elke fout wordt wel altijd
# gelogd - alleen de zichtbare melding wordt per uniek probleem één keer
# getoond.
_notified_error_signatures = set()


def _show_fatal_error(message):
    """Toon een zichtbare foutmelding i.p.v. dat de app stil verdwijnt."""
    try:
        app = QApplication.instance() or QApplication(sys.argv)
        QMessageBox.critical(None, f"{APP_NAME} - {tr('Error')}", message)
    except Exception:
        # Als zelfs Qt niet meer werkt, val terug op een print zodat er in
        # ieder geval iets zichtbaar is als de app vanuit een console draait.
        print(message, file=sys.stderr)


def _handle_uncaught_exception(exc_type, exc_value, exc_traceback):
    """Globale excepthook voor fouten die tijdens het draaien optreden
    (bv. in een Qt-signaal/timer-callback van een widget), buiten de
    expliciete try/except rond het opstarten in main().

    Belangrijk: dit soort fouten sluit de applicatie in de praktijk NIET
    af (Qt's event loop blijft gewoon draaien na een fout in een slot) -
    dus wordt dat hier ook niet meer beweerd. Om te voorkomen dat een
    widget die telkens opnieuw dezelfde fout geeft (bv. een kapotte
    update-timer) de gebruiker bestookt met een pop-up per seconde, wordt
    een identieke fout maar één keer zichtbaar gemeld; alle herhalingen
    worden wel gewoon gelogd.
    """
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    formatted = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))

    # Signature op basis van type + herkomst (laatste frame), niet de volledige
    # boodschap, zodat bv. dezelfde fout met een net iets andere waarde nog
    # steeds als "dezelfde" fout wordt herkend.
    last_frame = exc_traceback
    while last_frame and last_frame.tb_next:
        last_frame = last_frame.tb_next
    origin = (last_frame.tb_frame.f_code.co_filename, last_frame.tb_lineno) if last_frame else (None, None)
    signature = (exc_type.__name__, origin)
    already_notified = signature in _notified_error_signatures

    if _logger:
        level = _logger.error if already_notified else _logger.critical
        level(f"Onverwachte fout opgetreden:\n{formatted}")
    else:
        print(formatted, file=sys.stderr)

    if already_notified:
        return
    _notified_error_signatures.add(signature)

    _show_fatal_error(tr(
        'An unexpected error occurred.\n\n{error}\n\nThe program keeps running; this message is shown only '
        'once for the same error. You can find details in the log file:\n{log}',
        error=exc_value, log=_log_path()))


def _log_path():
    return os.path.join(app_data_dir(), 'logs', 'app.log')


def acquire_instance_lock(path=None):
    """Zorg dat het programma maar één keer tegelijk draait.

    Twee exemplaren tonen alles dubbel en overschrijven elkaars instellingen.
    Geeft (lock, mag_starten) terug; bewaar de lock zolang het programma draait.
    Blijft er na een crash een lockbestand achter, dan herkent QLockFile dat.
    """
    if path is None:
        folder = app_data_dir()
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, 'app.lock')
    lock = QLockFile(path)
    lock.setStaleLockTime(0)  # nooit verouderd zolang het andere proces nog leeft
    if lock.tryLock(100):
        return lock, True
    # Alleen weigeren als er echt een ander exemplaar draait, niet als het
    # lockbestand om een andere reden (bv. rechten) niet gemaakt kan worden.
    return lock, lock.error() != QLockFile.LockError.LockFailedError


def main():
    global _logger

    sys.excepthook = _handle_uncaught_exception

    # Initialize application
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)
    prepare_application(app)

    # Setup logger
    logger = setup_logger()
    _logger = logger

    # Load settings (for application-wide settings, not widget-specific)
    settings = Settings()
    set_language(settings.get('language', AUTO))

    instance_lock, may_start = acquire_instance_lock()  # variabele bewaren: anders vervalt de lock
    if not may_start:
        logger.warning("Er draait al een exemplaar; dit exemplaar stopt")
        QMessageBox.information(
            None, APP_NAME,
            tr('{app} is already running.\n\nYou can find its icon in the system tray, next to the clock '
               '(perhaps behind the ^ arrow).', app=APP_NAME))
        sys.exit(0)

    logger.info("Applicatie wordt gestart")
    logger.info(f"Python versie: {sys.version}")
    logger.info(f"Systeem: {sys.platform}")

    if getattr(sys, 'frozen', False):
        logger.info(f"Applicatie draait als PyInstaller executable")
        logger.info(f"Executable pad: {sys.executable}")
        # Log embedded Python pad (zie ook de PATH-configuratie bovenaan dit
        # bestand voor waarom zowel de map naast de exe als _MEIPASS gecheckt worden)
        if os.path.exists(embedded_python_dir):
            logger.info(f"Embedded Python gevonden op: {embedded_python_dir}")
        else:
            logger.warning(f"Geen embedded Python gevonden in: {embedded_python_dir}")
    else:
        logger.info(f"Applicatie draait als Python script")

    try:
        # Create and show overlay
        overlay = Overlay(settings)
        overlay.initUI()
        overlay.show()  # Make the overlay visible by default

        tray_icon = SystemTrayIcon(app_icon(), overlay, settings)
        tray_icon.show()
    except Exception:
        logger.exception("Fout tijdens opstarten van de applicatie")
        _show_fatal_error(tr(
            'The program could not be started.\n\nYou can find details in the log file:\n{log}', log=_log_path()))
        sys.exit(1)

    # Start the application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
