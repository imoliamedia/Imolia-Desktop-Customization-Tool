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

import logging
import os
import re
from logging.handlers import RotatingFileHandler

# Een logbestand mag niet onbeperkt groeien: een fout die elke seconde terugkomt
# (zoals de oude recursiefout in het widgetbeheer) maakte van app.log 93 MB.
# Nu blijft het bij maximaal 2 MB + 3 oudere bestanden van elk 2 MB.
LOG_MAX_BYTES = 2 * 1024 * 1024
LOG_BACKUP_COUNT = 3

# Een geheim agenda-adres (".../calendar/ical/<adres>/private-<code>/basic.ics") geeft
# iedereen die het heeft leestoegang tot de agenda en hoort dus nooit in een logbestand.
_SECRET_URL_RE = re.compile(r'(calendar/ical/)[^\s\'"<>)]+')


def redact(text):
    """Vervang geheime agenda-adressen door ***."""
    return _SECRET_URL_RE.sub(r'\1***', text)


class RedactingFormatter(logging.Formatter):
    """Werkt op de volledige tekst, dus ook op tracebacks en op meldingen van (oude) widgets."""

    def format(self, record):
        return redact(super().format(record))


def _redact_existing_logs(log_file):
    """Versie 1.2.0 en ouder schreven het geheime agenda-adres in het log. Haal het daar uit."""
    for path in [log_file] + [f'{log_file}.{i}' for i in range(1, LOG_BACKUP_COUNT + 1)]:
        temp_path = path + '.tmp'
        try:
            if not os.path.exists(path):
                continue
            with open(path, 'r', encoding='utf-8', errors='replace', newline='') as f:
                text = f.read()
            cleaned = redact(text)
            if cleaned != text:
                with open(temp_path, 'w', encoding='utf-8', newline='') as f:
                    f.write(cleaned)
                os.replace(temp_path, path)
        except OSError:
            # Bv. nog in gebruik; de volgende start probeert het opnieuw.
            try:
                os.remove(temp_path)
            except OSError:
                pass


def setup_logger():
    logger = logging.getLogger('DesktopCustomizer')
    if logger.handlers:
        return logger  # al ingesteld; opnieuw aanroepen mag geen dubbele regels geven
    logger.setLevel(logging.DEBUG)

    # Creëer logs directory in AppData
    log_dir = os.path.join(os.getenv('APPDATA'), 'Imolia Desktop Customizer', 'logs')
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, 'app.log')

    _redact_existing_logs(log_file)

    try:
        # File handler
        file_handler = RotatingFileHandler(log_file, maxBytes=LOG_MAX_BYTES,
                                           backupCount=LOG_BACKUP_COUNT, encoding='utf-8')
        file_handler.setLevel(logging.INFO)  # DEBUG vulde het log met routinemeldingen

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        # Formatter
        formatter = RedactingFormatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        # Add handlers to logger
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
    except PermissionError:
        print("Kon het logbestand niet aanmaken. Gebruik alleen console logging.")
        logger.addHandler(logging.StreamHandler())

    return logger