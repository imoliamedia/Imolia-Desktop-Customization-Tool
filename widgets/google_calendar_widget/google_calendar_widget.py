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
Google Calendar Widget voor Imolia Desktop Customizer

Dependencies:
PyQt6>=6.5
icalendar>=5.0.7
recurring_ical_events>=2.0.2
requests>=2.28.1

"""

import json
import os
import logging
import threading
from datetime import datetime, timedelta, date
import traceback
from urllib.parse import urlsplit

from PyQt6.QtCore import QDate, QLocale, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QIcon, QPainter, QPalette, QPixmap, QTextCharFormat
from PyQt6.QtWidgets import (QCalendarWidget, QComboBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                             QListWidgetItem, QMessageBox, QPushButton, QSpinBox, QTableView, QToolButton,
                             QVBoxLayout, QWidget)

import icalendar
import recurring_ical_events
import requests

from src.utils.draggable_widget import ACCENT_COLOR, PANEL_COLOR, ColorButton, PanelSettingsDialog, PanelWidget
from src.utils.i18n import language, native_locale, translator

WIDGET_NAME = {'en': 'Google Calendar', 'nl': 'Google Agenda'}
WIDGET_DESCRIPTION = {'en': 'A month calendar with your upcoming appointments.',
                      'nl': 'Een maandkalender met je volgende afspraken.'}
WIDGET_ICON = '📅'

t = translator(nl={
    'Refresh calendar': 'Agenda verversen',
    'No calendars yet': "Nog geen agenda's",
    'Add a calendar in the settings of this widget.': 'Voeg een agenda toe in de instellingen van deze widget.',
    'Loading appointments…': 'Afspraken laden…',
    'Could not load the calendar. Trying again soon.': 'Kon de agenda niet laden. Zo meteen een nieuwe poging.',
    'Could not load the calendar': 'Agenda ophalen mislukt',
    '{server} answered with error code {code}': '{server} gaf foutcode {code}',
    'The address at {server} is not a valid iCalendar calendar': 'Het adres bij {server} is geen geldige iCalendar-agenda',
    'No connection to {server}: {error}': 'Geen verbinding met {server}: {error}',
    'Could not read the calendar of {server}: {error}': 'Kon de agenda van {server} niet lezen: {error}',
    'All day': 'Hele dag',
    'No appointments on this day.': 'Geen afspraken op deze dag.',
    'No appointments found.': 'Geen afspraken gevonden.',
    'No upcoming appointments.': 'Geen komende afspraken.',
    'Could not show the appointments.': 'Kon de afspraken niet tonen.',
    'Calendars': "Agenda's",
    "Paste the secret iCal address of each calendar. In Google Calendar you find it under Settings, choose the calendar, 'Integrate calendar'.": "Plak het geheime iCal-adres van elke agenda. In Google Agenda vind je dat bij Instellingen, kies de agenda, 'Agenda integreren'.",
    'Add another calendar': 'Nog een agenda toevoegen',
    'Display': 'Weergave',
    'Refresh every:': 'Verversen elke:',
    'Appointments in the list:': 'Afspraken in de lijst:',
    'Date format:': 'Datumnotatie:',
    'Remove': 'Verwijderen',
})
# Logger instellen
logger = logging.getLogger('DesktopCustomizer.GoogleCalendarWidget')


DEFAULT_EVENT_COLOR = '#FFB347'
CALENDAR_COLOR = '#23252b'  # zoals de lijst eronder; de kalender van Qt kan niet doorzichtig zijn
DEFAULT_INTERVAL_MS = 5 * 60 * 1000


def color_icon(color):
    """Een gekleurd streepje dat toont bij welke agenda een afspraak hoort."""
    pixmap = QPixmap(16, 16)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(color))
    painter.drawRoundedRect(6, 1, 4, 14, 2, 2)
    painter.end()
    return QIcon(pixmap)


def day_background(color):
    """De agendakleur, gemengd met het donkere paneel zodat witte cijfers leesbaar blijven."""
    color, panel = QColor(color), QColor(PANEL_COLOR)
    return QColor(*(round(c * 0.45 + p * 0.55) for c, p in zip(color.getRgb()[:3], panel.getRgb()[:3])))


def calendar_label(url):
    """Naam voor in meldingen en logs. Een iCal-adres is geheim (wie het heeft, kan de
    agenda lezen), dus alleen de servernaam wordt getoond."""
    return urlsplit(url).hostname or 'calendar'


def without_url(text, url):
    """Haal het geheime adres uit een foutmelding; requests zet het pad er ook los in."""
    path = urlsplit(url).path
    text = str(text).replace(url, calendar_label(url))
    return text.replace(path, '/***') if len(path) > 1 else text


def to_local(value):
    """Tijdstip zonder tijdzone, in de tijd van deze pc. Een datum (hele dag) blijft een datum.

    Google levert gewone afspraken in UTC aan; enkel de tijdzone weglaten toonde ze
    een uur (in de zomer twee uur) te vroeg.
    """
    if isinstance(value, datetime) and value.tzinfo is not None:
        return value.astimezone().replace(tzinfo=None)
    return value


def event_start(event):
    return to_local(event.get('DTSTART').dt)


def is_all_day(event):
    return not isinstance(event_start(event), datetime)


def event_days(event):
    """(eerste dag, laatste dag) van een afspraak."""
    start = event_start(event)
    first = start.date() if isinstance(start, datetime) else start
    end_property = event.get('DTEND')
    if end_property is None:
        return first, first
    end = to_local(end_property.dt)
    # Het einde telt zelf niet mee: een hele dag eindigt volgens iCal op de dag erna.
    if isinstance(end, datetime):
        last = (end - timedelta(microseconds=1)).date()
    else:
        last = end - timedelta(days=1)
    return first, max(first, last)


def sort_key(event):
    """Hele-dagafspraken en afspraken met een uur zijn niet rechtstreeks te vergelijken."""
    start = event_start(event)
    return start if isinstance(start, datetime) else datetime.combine(start, datetime.min.time())


class GoogleCalendarWidget(PanelWidget):
    # (events of None bij mislukken, foutmeldingen, show_errors) - vanuit de achtergrondthread
    events_fetched = pyqtSignal(object, list, bool)

    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.events_loaded = False  # Bijhouden of events zijn geladen
        # Het downloaden van de agenda's gebeurt in een achtergrondthread. Eerder
        # gebeurde dat op de UI-thread (met een time-out van 10 s per agenda),
        # waardoor je bureaublad vastliep bij weinig of geen internet, en bij
        # elke klik op een datum opnieuw. Nu houdt de widget de laatst opgehaalde
        # events in een cache en tonen alle lijsten die.
        self._events = None          # None = nog niet geladen
        self._fetching = False
        self._refetch_requested = None
        self.events_fetched.connect(self._on_events_fetched)
        self.initUI()
        self.setupUpdateTimer()
        
        # Startupbericht toevoegen om beter te kunnen debuggen
        logger.info("Google Calendar Widget geïnitialiseerd, directe update van agenda gepland...")
        
        # De eerste updateCalendar aanroep uitstellen om ervoor te zorgen dat de widget volledig is geïnitialiseerd
        QTimer.singleShot(500, self.initialCalendarUpdate)

    def initialCalendarUpdate(self):
        """Initiële kalenderupdate met betere foutafhandeling"""
        logger.info("Eerste kalenderupdate uitvoeren...")
        try:
            # Start het ophalen op de achtergrond. De herpoging bij een mislukte
            # eerste update zit in _on_events_fetched().
            self.updateCalendar(show_errors=bool(self.config['ical_urls']))
        except Exception as e:
            logger.error(f"Onverwachte fout bij initiële kalenderupdate: {e}")
            logger.error(traceback.format_exc())

    def load_config(self):
        """Laad configuratie uit bestand of gebruik standaardwaarden."""
        config_path = os.path.join(os.path.dirname(__file__), 'google_calendar_widget_config.json')
        default_config = {
            'ical_urls': [],
            'colors': {},
            'update_interval': DEFAULT_INTERVAL_MS,
            'num_events': 5,
            'panel_text_color': '#ffffff',
            'bg_opacity': 100,
            'date_format': 'dd/mm/yyyy',
            'size': (400, 600),
            'position': (100, 100)
        }
        
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    loaded_config = json.load(f)
                    logger.info(f"Configuratie geladen uit: {config_path}")
                    # Update default_config met instellingen uit bestand
                    default_config.update(loaded_config)
            except Exception as e:
                logger.error(f"Fout bij laden configuratie: {e}")
                logger.error(traceback.format_exc())

            # Tot versie 2.0 stond hier standaard een uur, maar werd er toch elke 5 minuten
            # ververst. Nu telt de instelling echt; oude configuraties houden hun 5 minuten.
            if not default_config.get('interval_is_exact'):
                default_config['update_interval'] = min(default_config['update_interval'], DEFAULT_INTERVAL_MS)
        else:
            logger.info(f"Geen configuratiebestand gevonden, standaardinstellingen worden gebruikt")
        
        default_config['interval_is_exact'] = True
        return default_config

    def save_config(self):
        """Sla configuratie op in bestand."""
        config_path = os.path.join(os.path.dirname(__file__), 'google_calendar_widget_config.json')
        try:
            with open(config_path, 'w') as f:
                json.dump(self.config, f, indent=4)
            logger.info(f"Configuratie opgeslagen naar: {config_path}")
        except Exception as e:
            logger.error(f"Fout bij opslaan configuratie: {e}")
            logger.error(traceback.format_exc())

    def initUI(self):
        """Initialiseer gebruikersinterface."""
        try:
            layout = QVBoxLayout(self)
            layout.setContentsMargins(12, 10, 12, 14)
            layout.setSpacing(8)
            
            self.calendar = QCalendarWidget()
            self.calendar.setLocale(native_locale())
            self.calendar.setFirstDayOfWeek(Qt.DayOfWeek.Monday if language() == 'nl' else QLocale().firstDayOfWeek())
            self.calendar.setSelectedDate(QDate.currentDate())
            self.calendar.selectionChanged.connect(self.updateEventList)
            layout.addWidget(self.calendar)
            
            self.eventList = QListWidget()
            self.eventList.setWordWrap(True)
            layout.addWidget(self.eventList)
            
            # Voeg een handmatige vernieuwknop toe om events direct te kunnen bijwerken
            refresh_button = QPushButton(t('Refresh calendar'))
            refresh_button.clicked.connect(lambda: self.updateCalendar(show_errors=True))
            layout.addWidget(refresh_button)
            
            self.setLayout(layout)
            
            # Stel grootte en positie in vanuit configuratie
            size = self.config.get('size', (400, 600))
            self.resize(*size)
            
            position = self.config.get('position', (100, 100))
            self.move(*position)
            
            # Pas stijl aan
            self.updateStyle()
            
            logger.info("UI geïnitialiseerd")
        except Exception as e:
            logger.error(f"Fout bij initialiseren UI: {e}")
            logger.error(traceback.format_exc())

    def setupUpdateTimer(self):
        """Stel timer in voor automatisch verversen van kalendergebeurtenissen."""
        try:
            self.timer = QTimer(self)
            self.timer.timeout.connect(self.updateCalendar)
            
            update_interval = self.config['update_interval']
            self.timer.start(update_interval)
            logger.info(f"Update timer ingesteld op {update_interval} ms")

            # Om middernacht moet de lijst mee naar de nieuwe dag.
            self._today = date.today()
            self.day_timer = QTimer(self)
            self.day_timer.timeout.connect(self._check_new_day)
            self.day_timer.start(60000)
        except Exception as e:
            logger.error(f"Fout bij instellen update timer: {e}")
            logger.error(traceback.format_exc())

    def _check_new_day(self):
        today = date.today()
        if today == self._today:
            return
        previous, self._today = self._today, today
        if self.calendar.selectedDate().toPyDate() == previous:
            # Stond "vandaag" geselecteerd, dan schuift de selectie mee.
            # Dat ververst via selectionChanged ook de lijst.
            self.calendar.setSelectedDate(QDate(today.year, today.month, today.day))
        else:
            self.updateEventList()

    def updateCalendar(self, show_errors=False):
        """Start het ophalen van de agenda's op de achtergrond; de UI blijft bruikbaar.

        Het resultaat komt binnen in _on_events_fetched(). Geeft False terug als er
        niets te doen is (geen agenda-URL's), anders True.
        """
        try:
            if not self.config['ical_urls']:
                logger.info("Geen iCal URLs geconfigureerd, kan agenda niet bijwerken")
                self._events = None
                self.eventList.clear()
                self.eventList.addItem(t('Add a calendar in the settings of this widget.'))
                if show_errors:
                    QMessageBox.warning(self, t('No calendars yet'),
                                       t('Add a calendar in the settings of this widget.'))
                return False

            if self._fetching:
                # Er loopt al een download (misschien nog met oude instellingen):
                # daarna meteen opnieuw, zodat een wijziging niet verloren gaat.
                self._refetch_requested = show_errors
                return True

            logger.debug("Kalender bijwerken gestart (op de achtergrond)...")
            self._fetching = True
            if self._events is None and self.eventList.count() == 0:
                self.eventList.addItem(t('Loading appointments…'))

            threading.Thread(target=self._fetch_in_background,
                             args=(list(self.config['ical_urls']), show_errors),
                             name='GoogleCalendarFetch', daemon=True).start()
            return True
        except Exception as e:
            self._fetching = False
            logger.error(f"Fout bij starten kalenderupdate: {e}")
            logger.error(traceback.format_exc())
            return False

    def _fetch_in_background(self, urls, show_errors):
        events, error_messages = self._download_events(urls)
        # Alles mislukt (en er is ook niets opgehaald) geldt als een fout.
        result = None if (not events and error_messages) else events
        try:
            self.events_fetched.emit(result, error_messages, show_errors)
        except RuntimeError:
            pass  # widget is intussen afgesloten

    def _on_events_fetched(self, events, error_messages, show_errors):
        """Draait op de UI-thread zodra de achtergrondthread klaar is."""
        self._fetching = False
        try:
            if events is None:
                logger.warning("Agenda's ophalen mislukt: " + "; ".join(error_messages))
                if self._events is None:
                    # Er is nog nooit iets geladen: toon dat, en probeer het zo nog eens.
                    self.eventList.clear()
                    self.eventList.addItem(t('Could not load the calendar. Trying again soon.'))
                    if not self.events_loaded:
                        QTimer.singleShot(10000, lambda: self.updateCalendar(show_errors=False))
                # Is er al een eerdere (oudere) versie, dan blijft die gewoon zichtbaar.
                if show_errors:
                    QMessageBox.warning(self, t('Could not load the calendar'),
                                        "\n".join(error_messages))
            else:
                self._events = events
                self.events_loaded = True
                self.updateCalendarWithEvents(events)
                self.updateEventList()
                logger.debug("Kalender succesvol bijgewerkt")
        except Exception as e:
            logger.error(f"Fout bij verwerken van opgehaalde agenda: {e}")
            logger.error(traceback.format_exc())

        again, self._refetch_requested = self._refetch_requested, None
        if again is not None:
            self.updateCalendar(show_errors=again)

    def fetchEvents(self, show_errors=False):
        """De laatst opgehaalde events (uit de cache). Doet zelf geen netwerkverkeer meer."""
        return self._events or []

    def _download_events(self, urls):
        """Haal de events op van alle iCal-URL's. Blokkeert, dus alleen in een achtergrondthread
        aanroepen. Raakt de UI niet aan. Geeft (events, foutmeldingen) terug."""
        all_events = []
        error_messages = []

        for url in urls:
            try:
                label = calendar_label(url)
                logger.debug(f"Events ophalen van {label}")
                response = requests.get(url, timeout=10)

                if response.status_code != 200:
                    error_msg = t('{server} answered with error code {code}', server=label, code=response.status_code)
                    logger.error(error_msg)
                    error_messages.append(error_msg)
                    continue

                cal_text = response.text
                if not cal_text.startswith('BEGIN:VCALENDAR'):
                    error_msg = t('The address at {server} is not a valid iCalendar calendar', server=label)
                    logger.error(error_msg)
                    error_messages.append(error_msg)
                    continue

                cal = icalendar.Calendar.from_ical(cal_text)
                start_date = datetime.now().date()
                end_date = start_date + timedelta(days=365)
                events = recurring_ical_events.of(cal).between(start_date, end_date)

                for event in events:
                    event['CALENDAR_URL'] = url

                all_events.extend(events)
                logger.debug(f"{len(events)} events opgehaald van {label}")
            except requests.exceptions.RequestException as e:
                error_msg = t('No connection to {server}: {error}', server=label, error=without_url(e, url))
                logger.error(error_msg)
                error_messages.append(error_msg)
            except Exception as e:
                error_msg = t('Could not read the calendar of {server}: {error}', server=label, error=without_url(e, url))
                logger.error(error_msg)
                logger.error(without_url(traceback.format_exc(), url))
                error_messages.append(error_msg)

        return all_events, error_messages

    def updateCalendarWithEvents(self, events):
        """Werk kalender bij met events en markeer datums met gebeurtenissen."""
        try:
            # Reset alle datums naar standaard stijl
            self.calendar.setDateTextFormat(QDate(), QTextCharFormat())
            
            if not events:
                logger.info("Geen events om kalender mee bij te werken")
                return
                
            for event in events:
                # Maak een tekstopmaak voor deze datum
                format = QTextCharFormat()
                event_color = self.config['colors'].get(event['CALENDAR_URL'], DEFAULT_EVENT_COLOR)
                format.setBackground(day_background(event_color))
                format.setForeground(QColor('#ffffff'))
                
                # Stel de opmaak in voor elke dag van de afspraak
                day, last_day = event_days(event)
                while day <= last_day:
                    self.calendar.setDateTextFormat(QDate(day.year, day.month, day.day), format)
                    day += timedelta(days=1)
            
            logger.debug(f"Kalender bijgewerkt met {len(events)} events")
        except Exception as e:
            logger.error(f"Fout bij bijwerken kalender met events: {e}")
            logger.error(traceback.format_exc())

    def updateEventList(self):
        """Werk eventlijst bij voor geselecteerde datum."""
        try:
            selected_date = self.calendar.selectedDate().toPyDate()
            
            # Als vandaag is geselecteerd, toon aankomende events
            if selected_date == datetime.now().date():
                self.showUpcomingEvents()
                return
            
            # Wis de huidige lijst
            self.eventList.clear()

            if self._events is None:
                self.eventList.addItem(t('Loading appointments…'))
                return

            # Filter de gecachte events op de geselecteerde datum
            events = self._events

            if not events:
                self.eventList.addItem(t('No appointments found.'))
                return
                
            events_on_date = []
            
            for e in events:
                first_day, last_day = event_days(e)
                if first_day <= selected_date <= last_day:
                    events_on_date.append(e)
            
            # Sorteer op starttijd
            events_on_date.sort(key=sort_key)
            
            # Voeg events toe aan lijst (beperkt tot ingesteld aantal)
            if events_on_date:
                for event in events_on_date[:self.config['num_events']]:
                    start_time = event_start(event)
                    if isinstance(start_time, datetime):
                        start_time_str = start_time.strftime('%H:%M')
                    else:
                        start_time_str = t('All day')
                        
                    summary = event.get('SUMMARY', '')
                    item = QListWidgetItem(f"{start_time_str} - {summary}")
                    
                    # De kleur van de agenda, als streepje voor de afspraak
                    color = self.config['colors'].get(event['CALENDAR_URL'], DEFAULT_EVENT_COLOR)
                    item.setIcon(color_icon(color))
                    
                    self.eventList.addItem(item)
            else:
                self.eventList.addItem(t('No appointments on this day.'))
                
            logger.debug(f"{len(events_on_date)} events getoond voor {selected_date}")
        except Exception as e:
            logger.error(f"Fout bij bijwerken eventlijst: {e}")
            logger.error(traceback.format_exc())
            self.eventList.clear()
            self.eventList.addItem(t('Could not show the appointments.'))

    def showUpcomingEvents(self):
        """Toon aankomende gebeurtenissen in de eventlijst."""
        try:
            self.eventList.clear()

            if self._events is None:
                self.eventList.addItem(t('Loading appointments…'))
                return

            events = self._events

            if not events:
                self.eventList.addItem(t('No upcoming appointments.'))
                return
                
            now = datetime.now()

            # Afspraken die nog moeten beginnen. Een hele-dagafspraak telt mee
            # tot en met zijn laatste dag, dus ook die van vandaag.
            upcoming_events = []
            for e in events:
                if (event_days(e)[1] >= now.date()) if is_all_day(e) else (event_start(e) >= now):
                    upcoming_events.append((sort_key(e), e))
            
            # Sorteer op startdatum/-tijd
            upcoming_events.sort(key=lambda x: x[0])
            
            # Voorkom dubbele events
            displayed_events = []
            
            # Toon events in de lijst
            if upcoming_events:
                for start_time, event in upcoming_events:
                    if len(displayed_events) >= self.config['num_events']:
                        break
                    
                    # Maak een unieke sleutel voor dit event
                    event_key = (start_time, event.get('SUMMARY', ''))
                    
                    # Voeg toe als dit event nog niet is weergegeven
                    if event_key not in displayed_events:
                        displayed_events.append(event_key)
                        
                        # Formatteer de datum/tijd
                        start_time_str = self.format_date(event_start(event))
                        
                        # Maak een nieuw item
                        item = QListWidgetItem(f"{start_time_str} - {event.get('SUMMARY', '')}")
                        
                        # De kleur van de agenda, als streepje voor de afspraak
                        item.setIcon(color_icon(self.config['colors'].get(event['CALENDAR_URL'], DEFAULT_EVENT_COLOR)))
                        
                        # Voeg toe aan lijst
                        self.eventList.addItem(item)
            else:
                self.eventList.addItem(t('No upcoming appointments.'))
                    
            logger.debug(f"{len(displayed_events)} aankomende events getoond")
        except Exception as e:
            logger.error(f"Fout bij tonen aankomende events: {e}")
            logger.error(traceback.format_exc())
            self.eventList.clear()
            self.eventList.addItem(t('Could not show the appointments.'))

    def format_date(self, date_obj):
        """Formatteer datum volgens ingesteld formaat."""
        try:
            date_format = self.config['date_format']
            if date_format == 'dd/mm/yyyy':
                return date_obj.strftime('%d/%m/%Y %H:%M') if isinstance(date_obj, datetime) else date_obj.strftime('%d/%m/%Y')
            elif date_format == 'mm/dd/yyyy':
                return date_obj.strftime('%m/%d/%Y %H:%M') if isinstance(date_obj, datetime) else date_obj.strftime('%m/%d/%Y')
            else:  # yyyy-mm-dd
                return date_obj.strftime('%Y-%m-%d %H:%M') if isinstance(date_obj, datetime) else date_obj.strftime('%Y-%m-%d')
        except Exception as e:
            logger.error(f"Fout bij formatteren datum: {e}")
            logger.error(traceback.format_exc())
            # Fallback formaat
            return str(date_obj)

    def updateStyle(self):
        """Pas styling van de widget aan op basis van de configuratie."""
        try:
            super().updateStyle()
            self.setStyleSheet(self.styleSheet() + """
                QWidget#qt_calendar_navigationbar { background-color: %s; }
                QCalendarWidget QToolButton {
                    color: %s; background: transparent; border: none; border-radius: 6px;
                    padding: 4px 8px; font: bold 14px 'Segoe UI';
                }
                QCalendarWidget QToolButton:hover { background-color: rgba(255, 255, 255, 30); }
                QCalendarWidget QToolButton::menu-indicator { image: none; }
                QCalendarWidget QTableView {
                    background-color: %s; border: none; outline: none; font: 12px 'Segoe UI';
                    selection-color: #0b1220; selection-background-color: %s;
                }
            """ % (CALENDAR_COLOR, self.text_color(), CALENDAR_COLOR, ACCENT_COLOR))
            # Pas nadat Qt de stijl heeft toegepast, anders zet die deze kleuren weer terug.
            QTimer.singleShot(0, self._style_calendar)
            logger.info("Widget stijl bijgewerkt")
        except Exception as e:
            logger.error(f"Fout bij bijwerken stijl: {e}")
            logger.error(traceback.format_exc())

    def _style_calendar(self):
        """De kalender van Qt haalt een deel van zijn kleuren niet uit de stijl, maar hieruit."""
        text, dim = QColor(self.text_color()), QColor(self.text_color())
        dim.setAlpha(140)
        faint = QColor(text)
        faint.setAlpha(70)
        for table in self.calendar.findChildren(QTableView):
            palette = table.palette()
            palette.setColor(QPalette.ColorRole.Text, text)
            # Dagen van een andere maand tekent Qt als 'uitgeschakeld'.
            palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, faint)
            palette.setColor(QPalette.ColorRole.AlternateBase, QColor(CALENDAR_COLOR))
            table.setPalette(palette)
        header, weekday = QTextCharFormat(), QTextCharFormat()
        header.setForeground(dim)
        header.setBackground(QColor(CALENDAR_COLOR))
        weekday.setForeground(text)
        self.calendar.setHeaderTextFormat(header)
        for day in Qt.DayOfWeek:
            self.calendar.setWeekdayTextFormat(day, weekday)
        for name, symbol in (('qt_calendar_prevmonth', '‹'), ('qt_calendar_nextmonth', '›')):
            button = self.calendar.findChild(QToolButton, name)
            if button:
                button.setIcon(QIcon())
                button.setText(symbol)

    def updateConfig(self, new_config):
        """Werk de configuratie bij en pas de widget aan."""
        try:
            # Update de huidige configuratie
            self.config.update(new_config)
            
            # Pas de stijl aan
            self.updateStyle()
            
            # Sla configuratie op
            self.save_config()
            
            # Werk kalender direct bij
            self.updateCalendar(show_errors=True)
            
            # Pas de update timer aan indien nodig
            if 'update_interval' in new_config:
                self.timer.start(self.config['update_interval'])
                
            logger.info("Configuratie bijgewerkt")
        except Exception as e:
            logger.error(f"Fout bij bijwerken configuratie: {e}")
            logger.error(traceback.format_exc())

    def openSettings(self):
        """Open het instellingenvenster."""
        GoogleCalendarSettingsDialog(self).exec()

    def resizeEvent(self, event):
        """Verwerk resize event en sla nieuwe afmetingen op."""
        try:
            super().resizeEvent(event)
            self.config['size'] = (self.width(), self.height())
            self.save_config()
        except Exception as e:
            logger.error(f"Fout in resizeEvent: {e}")

    def moveEvent(self, event):
        """Verwerk move event en sla nieuwe positie op."""
        try:
            super().moveEvent(event)
            self.config['position'] = (self.x(), self.y())
            self.save_config()
        except Exception as e:
            logger.error(f"Fout in moveEvent: {e}")


class GoogleCalendarSettingsDialog(PanelSettingsDialog):
    def add_behavior_section(self, layout):
        config = self.widget.config
        self.url_rows = []  # (adresveld, kleurknop, rij)

        form = self.form_section(layout, t('Calendars'))
        help_label = QLabel(t("Paste the secret iCal address of each calendar. In Google Calendar you find it under "
                              "Settings, choose the calendar, 'Integrate calendar'."))
        help_label.setObjectName('muted')
        help_label.setWordWrap(True)
        form.addRow(help_label)
        self.url_layout = QVBoxLayout()
        form.addRow(self.url_layout)
        for url in config['ical_urls'] or ['']:
            self.add_url_row(url)
        add_button = QPushButton(t('Add another calendar'))
        add_button.setAutoDefault(False)
        add_button.clicked.connect(lambda: self.add_url_row())
        form.addRow(add_button)

        form = self.form_section(layout, t('Display'))
        self.update_interval = QSpinBox()
        self.update_interval.setRange(1, 240)
        self.update_interval.setSuffix(' min')
        self.update_interval.setValue(max(1, config['update_interval'] // 60000))
        form.addRow(t('Refresh every:'), self.update_interval)
        self.num_events = QSpinBox()
        self.num_events.setRange(1, 50)
        self.num_events.setValue(config['num_events'])
        form.addRow(t('Appointments in the list:'), self.num_events)
        self.date_format = QComboBox()
        self.date_format.addItems(['dd/mm/yyyy', 'mm/dd/yyyy', 'yyyy-mm-dd'])
        self.date_format.setCurrentText(config['date_format'])
        form.addRow(t('Date format:'), self.date_format)

    def add_url_row(self, url=''):
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        url_input = QLineEdit(url)
        url_input.setMinimumWidth(320)
        url_input.setPlaceholderText('https://calendar.google.com/calendar/ical/…')
        row_layout.addWidget(url_input, 1)
        color_button = ColorButton(self.widget.config['colors'].get(url, DEFAULT_EVENT_COLOR))
        row_layout.addWidget(color_button)
        remove_button = QPushButton(t('Remove'))
        remove_button.setAutoDefault(False)
        remove_button.clicked.connect(lambda: self.remove_url_row(row))
        row_layout.addWidget(remove_button)
        self.url_layout.addWidget(row)
        self.url_rows.append((url_input, color_button, row))

    def remove_url_row(self, row):
        self.url_rows = [entry for entry in self.url_rows if entry[2] is not row]
        self.url_layout.removeWidget(row)
        row.hide()
        row.deleteLater()

    def get_config(self):
        colors = {}
        for url_input, color_button, _ in self.url_rows:
            url = url_input.text().strip()
            if url:
                colors[url] = color_button.color()
        config = super().get_config()
        config.update(ical_urls=list(colors), colors=colors,
                      update_interval=self.update_interval.value() * 60000,
                      num_events=self.num_events.value(),
                      date_format=self.date_format.currentText())
        return config


# De Widget-klasse moet deze naam hebben voor de loader
Widget = GoogleCalendarWidget
