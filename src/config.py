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

import os
import sys

APP_NAME = "Imolia Desktop Customizer"
WIDGETS_FOLDER_NAME = f"{APP_NAME} Widgets"
APP_VERSION = "2.0.1"
PUBLISHER = "Imolia Media"
WEBSITE_URL = "https://www.imoliamedia.be"
GITHUB_URL = "https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool"


def resource_path(*parts):
    """Pad naar een meegeleverd bestand, zowel in de gebouwde app als vanuit de broncode."""
    base = getattr(sys, '_MEIPASS', None) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, 'resources', *parts)


def app_data_dir():
    """Map waarin de app zijn eigen gegevens bewaart (instellingen, logs, pakketten)."""
    return os.path.join(os.getenv('APPDATA') or os.path.expanduser('~'), APP_NAME)
