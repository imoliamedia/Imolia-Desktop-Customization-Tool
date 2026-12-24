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

import hashlib
import json
import logging
import os
import re
import shutil
import sys

from src.config import APP_NAME

logger = logging.getLogger('DesktopCustomizer.WidgetSeeder')

_WIDGET_ENTRY_POINT_RE = re.compile(r'Widget\s*=\s*\w+|^class Widget\b', re.MULTILINE)


def find_bundled_widgets_dir():
    """Zoek de map met de meegeleverde standaard-widgets.

    Werkt zowel vanuit source (de 'widgets'-map naast main.py) als vanuit
    een PyInstaller-executable, waar diezelfde map als data is meegebouwd
    (naast de exe in een onedir-build, of onder sys._MEIPASS in een
    onefile-build).

    Returns:
        str or None: pad naar de widgets-bronmap, of None als die nergens
        gevonden kon worden.
    """
    candidates = []

    if getattr(sys, 'frozen', False):
        candidates.append(os.path.join(os.path.dirname(sys.executable), 'widgets'))
        meipass = getattr(sys, '_MEIPASS', None)
        if meipass:
            candidates.append(os.path.join(meipass, 'widgets'))
    else:
        # src/utils/widget_seeder.py -> projectroot/widgets
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        candidates.append(os.path.join(project_root, 'widgets'))

    for candidate in candidates:
        if os.path.isdir(candidate):
            return candidate

    return None


def _looks_like_widget_file(file_path):
    """Zelfde check als WidgetManager.is_valid_widget_file, hier los
    gehouden om geen afhankelijkheid richting widget_loader.py nodig te
    hebben (die op zijn beurt PyQt6 importeert)."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return bool(_WIDGET_ENTRY_POINT_RE.search(f.read()))
    except OSError:
        return False


def _content_hash(path):
    """Hash van een bestand, los van Windows- of Unix-regeleinden."""
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read().replace(b'\r\n', b'\n')).hexdigest()


def default_state_path():
    """Hier onthoudt de app welke versie van elke standaard-widget hij heeft neergezet."""
    folder = os.path.join(os.getenv('APPDATA') or os.path.expanduser('~'), APP_NAME)
    return os.path.join(folder, 'default_widgets.json')


def _load_json(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_state(path, state):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2)
    except OSError as e:
        logger.error(f"Kon {path} niet opslaan: {e}")


def seed_default_widgets(target_dir, state_path=None, restore_missing=False):
    """Zet de meegeleverde standaard-widgets in de widgetmap en houd ze bij.

    - Ontbreekt een widget die nog nooit is neergezet, dan wordt hij gekopieerd.
    - Heeft de gebruiker een widget verwijderd, dan blijft hij weg (tenzij
      restore_missing: de knop "Standaardwidgets terugzetten").
    - Is een widget ongewijzigd sinds een eerdere versie, dan wordt hij bijgewerkt.
    - Heeft de gebruiker het bestand zelf aangepast, dan blijft het altijd staan.

    Args:
        target_dir (str): De (al bestaande) widgetmap van de gebruiker.
        state_path (str, optional): Bestand waarin de neergezette versies worden onthouden.
        restore_missing (bool): Ook door de gebruiker verwijderde widgets terugzetten.

    Returns:
        list: Namen (zonder extensie) van widgets die zijn toegevoegd of bijgewerkt.
    """
    source_dir = find_bundled_widgets_dir()
    if not source_dir:
        logger.warning("Geen meegeleverde widgets-map gevonden om te seeden")
        return []

    state = _load_json(state_path) if state_path else {}
    new_state = dict(state)
    # Versies van vóór 1.2.1, toen de app nog niet onthield wat hij neerzette.
    known_versions = _load_json(os.path.join(source_dir, 'known_versions.json'))

    seeded = []
    try:
        # Een lege map (nieuw, of helemaal gewist) geldt als een verse installatie.
        if not any(name.endswith('.py') for name in os.listdir(target_dir)):
            restore_missing = True

        for entry in sorted(os.listdir(source_dir)):
            widget_source_dir = os.path.join(source_dir, entry)
            if not os.path.isdir(widget_source_dir):
                continue

            for filename in os.listdir(widget_source_dir):
                file_path = os.path.join(widget_source_dir, filename)
                if not filename.endswith('.py') or not _looks_like_widget_file(file_path):
                    continue
                target_path = os.path.join(target_dir, filename)

                try:
                    source_hash = _content_hash(file_path)
                    if os.path.exists(target_path):
                        current_hash = _content_hash(target_path)
                        if current_hash == source_hash:
                            new_state[filename] = source_hash
                            continue
                        if current_hash != state.get(filename) and \
                                current_hash not in known_versions.get(filename, []):
                            logger.info(f"{filename} is zelf aangepast en wordt niet bijgewerkt")
                            continue
                    elif filename in state and not restore_missing:
                        continue  # door de gebruiker verwijderd

                    # Eerst naast het bestand schrijven: zo blijft er nooit een half bestand achter.
                    temp_path = target_path + '.new'
                    shutil.copyfile(file_path, temp_path)
                    os.replace(temp_path, target_path)
                    new_state[filename] = source_hash
                    seeded.append(os.path.splitext(filename)[0])
                    logger.info(f"Standaard-widget geïnstalleerd of bijgewerkt: {filename}")
                except OSError as e:
                    logger.error(f"Kon widget {filename} niet kopiëren naar {target_path}: {e}")
    except OSError as e:
        logger.error(f"Fout bij het seeden van standaard-widgets vanuit {source_dir}: {e}")

    if state_path and new_state != state:
        _save_state(state_path, new_state)
    return seeded
