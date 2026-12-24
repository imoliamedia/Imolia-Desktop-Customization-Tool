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

"""Tweetaligheid: Nederlands en Engels.

De Engelse tekst staat in de code en is meteen de sleutel; de vertaling staat in een
woordenboek. Ontbreekt een vertaling, dan verschijnt gewoon de Engelse tekst.

Teksten van de app zelf staan in src/locale/nl.py:

    from src.utils.i18n import tr
    tr('Widget not active')
    tr('Installing {name}…', name='requests')

Een widget heeft zijn vertalingen in zijn eigen bestand, zodat het één los bestand blijft:

    from src.utils.i18n import translator
    t = translator(nl={'Color': 'Kleur'})
    t('Color')
"""

from src.locale.nl import TEXTS as _APP_NL

LANGUAGES = {'nl': 'Nederlands', 'en': 'English'}
AUTO = 'auto'

_current = 'en'


def system_language():
    """De taal van Windows, of Engels als de app die taal niet kent."""
    from PyQt6.QtCore import QLocale
    for name in QLocale.system().uiLanguages():
        code = name.replace('_', '-').split('-')[0].lower()
        if code in LANGUAGES:
            return code
    return 'en'


def set_language(choice):
    """Stel de taal in: 'nl', 'en' of 'auto' (de taal van Windows). Geeft de taal terug."""
    global _current
    _current = choice if choice in LANGUAGES else system_language()
    return _current


def language():
    """De code van de taal die nu gebruikt wordt: 'nl' of 'en'."""
    return _current


def translator(**translations):
    """Maak een vertaalfunctie op basis van woordenboeken per taal, bv. translator(nl={...})."""
    def translate(text, **values):
        text = translations.get(_current, {}).get(text, text)
        return text.format(**values) if values else text

    translate.translations = translations
    return translate


tr = translator(nl=_APP_NL)


def pick(value, default=''):
    """Kies uit {'en': ..., 'nl': ...} de tekst in de huidige taal. Een gewone tekst blijft zoals hij is."""
    if isinstance(value, dict):
        return value.get(_current) or value.get('en') or default
    return value or default


def native_locale():
    """QLocale voor namen van dagen en maanden in de gekozen taal."""
    from PyQt6.QtCore import QLocale
    return QLocale(QLocale.Language.Dutch if _current == 'nl' else QLocale.Language.English)
