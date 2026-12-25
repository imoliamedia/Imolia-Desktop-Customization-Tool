# Zelf een widget maken

*[English version](WIDGET_DEVELOPMENT.md)*

Een widget is één Python-bestand. Je zet het in de widgetmap van Imolia Desktop Customizer, en het programma toont het op je bureaublad. Met een beetje Python kom je al ver.

**Snel beginnen?** Neem het [voorbeeldbestand](examples/voorbeeld_widget.py). Daar zitten de belangrijkste delen al in: tekst, een knop, een klok, een instellingenvenster en het bewaren van je instellingen. Klik op GitHub rechtsboven het bestand op **Download raw file**.

## Inhoud
1. [Je eerste widget](#1-je-eerste-widget)
2. [Het voorbeeldbestand](#2-het-voorbeeldbestand)
3. [Naam, uitleg en icoon](#3-naam-uitleg-en-icoon)
4. [Het uitzicht](#4-het-uitzicht)
5. [Instellingen bewaren](#5-instellingen-bewaren)
6. [Een instellingenvenster](#6-een-instellingenvenster)
7. [Iets regelmatig bijwerken](#7-iets-regelmatig-bijwerken)
8. [Gegevens ophalen zonder je bureaublad te blokkeren](#8-gegevens-ophalen-zonder-je-bureaublad-te-blokkeren)
9. [Extra pakketten](#9-extra-pakketten)
10. [Wachtwoorden en sleutels](#10-wachtwoorden-en-sleutels)
11. [Meerdere talen](#11-meerdere-talen)
12. [Fouten zoeken](#12-fouten-zoeken)
13. [Werken vanuit de broncode](#13-werken-vanuit-de-broncode)
14. [Je widget delen](#14-je-widget-delen)
15. [Widgets om van te leren](#15-widgets-om-van-te-leren)

## 1. Je eerste widget

Je hoeft Python niet te installeren: het zit in het programma. Een gewone teksteditor is genoeg, bijvoorbeeld Kladblok.

1. Klik met rechts op het icoon naast de klok en kies **Instellingen…**.
2. Klik op **Map openen**. Dat is de map `Documents\Imolia Desktop Customizer Widgets` in je gebruikersmap.
3. Maak daar een nieuw bestand `mijn_widget.py` met deze inhoud:

```python
"""Hallo-widget"""
from PyQt6.QtWidgets import QLabel, QVBoxLayout
from src.utils.draggable_widget import PanelWidget

WIDGET_NAME = {'nl': 'Mijn widget', 'en': 'My widget'}
WIDGET_ICON = '👋'

class MijnWidget(PanelWidget):
    def load_config(self):
        return {'panel_text_color': '#ffffff', 'bg_opacity': 100}

    def __init__(self):
        super().__init__()
        QVBoxLayout(self).addWidget(QLabel('Hallo!'))
        self.resize(200, 100)
        self.updateStyle()

Widget = MijnWidget
```

4. Klik in de instellingen op **Vernieuwen**. Je widget staat in de lijst.
5. Zet hem aan. Je kan hem meteen verslepen, en groter maken aan de hoek rechtsonder.

**Iets gewijzigd?** Bewaar het bestand en start het programma opnieuw (klik met rechts op het icoon, kies **Afsluiten**, en open het programma weer). Vernieuwen alleen is niet genoeg voor een widget die al aan stond.

Let op:
- Bewaar het bestand als UTF-8. Kladblok doet dat vanzelf.
- Het bestand moet eindigen op `.py`. Kladblok maakt er soms `.py.txt` van: kies bij het opslaan **Alle bestanden**.
- Zet het rechtstreeks in de widgetmap. In submappen wordt niet gezocht.
- Geef het bestand niet de naam van iets dat al in Python zit, zoals `calendar.py`, `random.py` of `json.py`. Je widget laadt dan niet, en andere widgets kunnen ermee in de problemen komen. Met `mijn_` ervoor zit je goed.
- De regel `Widget = MijnWidget` is verplicht. Zo herkent het programma je bestand.

Deze korte widget onthoudt zijn plaats nog niet als je het programma afsluit. Het voorbeeldbestand doet dat wel.

## 2. Het voorbeeldbestand

[`voorbeeld_widget.py`](examples/voorbeeld_widget.py) toont een begroeting, de datum met het uur, en een teller met een knop. In het bestand staan zeven genummerde stukken:

| Nr. | Stuk | Wat het doet |
|---|---|---|
| 1 | `WIDGET_NAME`, `WIDGET_DESCRIPTION`, `WIDGET_ICON` | Wat je in de lijst van de instellingen ziet |
| 2 | `QTimer` | Elke seconde iets bijwerken |
| 3 | `load_config()` en `save_config()` | Instellingen lezen en bewaren |
| 4 | `build()` | Wat er in de widget staat |
| 5 | `add_one()` | Wat er gebeurt als je op de knop klikt |
| 6 | `openSettings()` en `MijnWidgetSettings` | Het venster achter het tandwiel |
| 7 | `Widget = MijnWidget` | De verplichte regel |

Geef het bestand een eigen naam, zet het in de widgetmap en verander het stuk per stuk. Wat je niet nodig hebt, mag weg. Laat stuk 7 altijd staan.

## 3. Naam, uitleg en icoon

```python
WIDGET_NAME = 'Mijn widget'
WIDGET_DESCRIPTION = 'Wat je widget doet, in één zin.'
WIDGET_ICON = '👋'
```

Het programma leest deze regels zonder je widget te starten. Gebruik er dus alleen gewone tekst, geen berekeningen of functies. Zonder `WIDGET_NAME` toont de lijst de naam van het bestand.

Je mag ook per taal een tekst geven: `{'nl': 'Mijn widget', 'en': 'My widget'}`.

## 4. Het uitzicht

Kies `PanelWidget` als basis, zoals `class MijnWidget(PanelWidget)`. Dan krijg je het donkere paneel met ronde hoeken, en passende labels, knoppen, velden en lijsten. Verslepen en vergroten werken vanzelf.

- `label.setObjectName('title')` maakt van een tekst een titel, `'dim'` maakt hem minder opvallend.
- `button.setObjectName('accent')` maakt een knop blauw. Doe dat voor één knop per widget.
- Roep op het einde van `__init__` altijd `self.updateStyle()` op. Dan pas krijgt alles zijn stijl.
- Wil je iets extra, voeg dan een stukje stijl toe:

  ```python
  def updateStyle(self):
      super().updateStyle()
      self.setStyleSheet(self.styleSheet() + 'QLabel#title { font-size: 24px; }')
  ```

- Geef `QWidget` geen eigen achtergrond in je stijl, want die bedekt het paneel.
- Teken je alles zelf met `QPainter`? Roep dan eerst `draw_panel(painter, self.rect(), opacity)` op, en gebruik `ACCENT_COLOR` voor accenten.

Wil je geen paneel, zoals bij de klok? Neem dan `DraggableWidget` als basis. Die tekent alleen het hoekje om de widget groter te maken.

Het programma gebruikt **PyQt6**. Vind je online een voorbeeld voor PyQt5, dan zijn dit de verschillen die je het vaakst tegenkomt:

| PyQt5 | PyQt6 |
|---|---|
| `Qt.AlignCenter`, `QFont.Bold` | `Qt.AlignmentFlag.AlignCenter`, `QFont.Weight.Bold` |
| `dialog.exec_()` | `dialog.exec()` |
| `event.globalPos()` | `event.globalPosition().toPoint()` |
| `QAction` in `QtWidgets` | `QAction` in `QtGui` |
| `QDesktopWidget` | `QGuiApplication.screens()` |

Een widget die `PyQt5` importeert, werkt meestal ook. Gebruik `PyQt5` en `PyQt6` niet door elkaar in één widget.

## 5. Instellingen bewaren

Alles wat je widget moet onthouden, staat in `self.config`.

- `load_config()` geeft de standaardwaarden terug, aangevuld met wat eerder bewaard is. Het programma roept hem op in `super().__init__()`.
- `save_config()` schrijft `self.config` naar een bestand.

Kopieer die twee uit het voorbeeldbestand. Dan bewaart de widget ook zijn plaats en grootte: de basis zet ze in `position` en `size`, en het programma gebruikt ze bij de volgende start.

Goed om te weten:
- Je mag `self.save_config()` zo vaak oproepen als je wil. Het programma wacht tot het 0,4 seconden stil is en schrijft dan één keer. Bij het afsluiten wordt altijd nog bewaard.
- Moet het meteen op de schijf staan, gebruik dan `self.flush_config()`.
- Schrijf je een eigen `closeEvent`, `resizeEvent` of `mouseMoveEvent`? Roep daarin ook die van de basis op, bijvoorbeeld `super().closeEvent(event)`.
- Laat de naam van het instellingenbestand afhangen van de naam van je widgetbestand, zoals in het voorbeeld. Dan kan je je widget kopiëren, en heeft elke kopie zijn eigen instellingen.

## 6. Een instellingenvenster

Staat je widget aan, dan verschijnt er een tandwiel in de lijst. Dat opent `openSettings()`. Maak een venster op basis van `PanelSettingsDialog`, dan staan de tekstkleur en de dekking van de achtergrond er al in, net als **Opslaan** en **Annuleren**:

```python
class MijnWidgetSettings(PanelSettingsDialog):
    def add_custom_section(self, layout):
        form = self.form_section(layout, 'Begroeting')
        self.name_input = QLineEdit(self.widget.config['name'])
        form.addRow('Naam:', self.name_input)
        self.add_appearance_section(layout)

    def get_config(self):
        return {**super().get_config(), 'name': self.name_input.text()}
```

- `form_section()` maakt een blok met een titel. Met `addRow()` zet je er een veld in.
- `get_config()` geeft de nieuwe waarden terug. Bij **Opslaan** gaan die naar `updateConfig()` van je widget, die ze bewaart.
- Verander `self.widget.config` nooit in het venster zelf, want dan werkt **Annuleren** niet meer.
- Voor een kleur is er `ColorButton`, uit `src.utils.draggable_widget`. Met `color()` vraag je de gekozen kleur op.

Gebruik je `WidgetSettingsDialog` in plaats van `PanelSettingsDialog`, dan krijg je een blok **Gedrag** waarin de gebruiker kiest om de hoeveel seconden je widget ververst (`update_interval`).

## 7. Iets regelmatig bijwerken

```python
self.timer = QTimer(self)
self.timer.timeout.connect(self.show_time)
self.timer.start(1000)  # elke 1000 milliseconden, dus elke seconde
```

Houd de functie die je oproept snel. Loopt er iets fout, dan gebeurt dat bij elke tik opnieuw. Vang fouten dus op met `try` en `except`.

## 8. Gegevens ophalen zonder je bureaublad te blokkeren

Alle widgets draaien samen in één programma. Wacht jouw widget op een antwoord van het internet, dan **staan alle widgets stil**. Doe traag werk daarom op de achtergrond, en geef het resultaat terug met een signaal:

```python
import threading
from PyQt6.QtCore import pyqtSignal

class MijnWidget(PanelWidget):
    result_ready = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self._busy = False
        self.result_ready.connect(self.on_result)

    def refresh(self):
        if self._busy:  # nooit twee keer tegelijk
            return
        self._busy = True
        threading.Thread(target=self._work, daemon=True).start()

    def _work(self):  # op de achtergrond: raak hier niets van de widget op het scherm aan
        try:
            data = haal_gegevens_op()  # jouw trage functie
        except Exception as e:
            data = e
        try:
            self.result_ready.emit(data)
        except RuntimeError:  # de widget is intussen gesloten
            pass

    def on_result(self, data):  # terug op de voorgrond: hier pas je het scherm aan
        self._busy = False
        if isinstance(data, Exception):
            return  # toon bijvoorbeeld de vorige gegevens
        ...
```

Geef een aanvraag op het internet altijd een tijdslimiet, bijvoorbeeld `requests.get(adres, timeout=10)`. Blijf de vorige gegevens tonen zolang er geen nieuwe zijn.

## 9. Extra pakketten

Heeft je widget een Python-pakket nodig, zet het dan bovenaan in je bestand, op een eigen regel onder `Dependencies:`

```python
"""
Mijn widget

Dependencies:
PyQt6>=6.5
requests>=2.28
"""
```

- Zet er niets meer onder. Elke regel na `Dependencies:` telt als een pakket.
- Is een pakket er nog niet, dan toont de lijst een knop **Installeren** in plaats van de schakelaar. Je hoeft zelf niets te installeren in je code.
- Schrijf liever een minimumversie (`>=`) dan een exacte versie. Een exacte versie kan van PyPI verdwijnen.
- Het gewone programma kan alleen pakketten installeren waarvan een kant-en-klare versie (een *wheel*) voor Windows bestaat. Dat is bij de meeste zo.
- Meldt het programma `ModuleNotFoundError` voor iets dat bij Python zelf hoort? Dan zit dat onderdeel niet in het programma. Meld het op GitHub, dan kan het erbij.

## 10. Wachtwoorden en sleutels

Bewaar een wachtwoord of API-sleutel nooit als gewone tekst in je instellingenbestand. De Gmail-widget versleutelt ze met Windows (DPAPI), zodat alleen jouw gebruiker op deze pc ze kan lezen. Kijk naar `encrypt_password()` in [die widget](../widgets/gmail_inbox_widget/gmail_inbox_widget.py), en neem ook dit over:

- Maak een eigen `ctypes.WinDLL('crypt32')`, en gebruik niet het gedeelde `ctypes.windll.crypt32`. Anders kunnen widgets elkaars instellingen overschrijven.
- Zet nooit een wachtwoord, of iets wat de gebruiker typte, in het logbestand.

Deel je je widget, vertel er dan bij welke gegevens hij waarheen stuurt.

## 11. Meerdere talen

Voor je eigen widget is dit niet nodig: schrijf je teksten gewoon in het Nederlands. Wil je hem in het Nederlands en het Engels, schrijf dan de Engelse tekst in je code en zet de Nederlandse ernaast:

```python
from src.utils.i18n import translator

t = translator(nl={'{count} unread': '{count} ongelezen'})

label.setText(t('{count} unread', count=5))
```

- Gebruik geen f-string binnen `t()`, want dan wordt de vertaling niet gevonden.
- Vertaal bij het opbouwen van je widget, niet bovenaan in het bestand. Kiest de gebruiker een andere taal, dan bouwt het programma alle widgets opnieuw op.
- `native_locale()` geeft de namen van dagen en maanden in de gekozen taal.

## 12. Fouten zoeken

Het logbestand vertelt meestal wat er scheelt. Je vindt het via **Instellingen > Algemeen > Logbestanden > Map openen**, in het bestand `app.log`.

Wil je er zelf iets in schrijven? Begin de naam met `DesktopCustomizer`, anders komt het niet in het bestand:

```python
import logging

logger = logging.getLogger('DesktopCustomizer.MijnWidget')
logger.info('Dit komt in app.log')
```

Gebruik `info`, `warning` of `error`; `debug` komt niet in het bestand. Roep nooit `logging.basicConfig()` op, want dat verandert het logboek van het hele programma.

| Wat je ziet | Wat je kan doen |
|---|---|
| Je widget staat niet in de lijst | Staat het bestand rechtstreeks in de widgetmap, eindigt het op `.py`, en staat `Widget = MijnWidget` erin? Klik dan op **Vernieuwen**. |
| Er staat een knop **Installeren** | Je widget heeft een pakket nodig. Klik erop, met een internetverbinding. |
| De widget kon niet worden geladen | Er zit een fout in de code. In `app.log` staat op welke regel. |
| Je wijziging is niet te zien | Start het programma opnieuw. |
| Tekst zonder stijl of zonder paneel | Roep je `self.updateStyle()` op, en gebruik je `PanelWidget`? |
| Instellingen of plaats worden niet onthouden | Heeft je widget een `load_config()` én een `save_config()`? |
| Een kopie neemt de instellingen van het origineel over | Laat de naam van het instellingenbestand afhangen van je bestandsnaam, zie [hoofdstuk 5](#5-instellingen-bewaren). |
| Het hele bureaublad hapert | Traag werk hoort op de achtergrond, zie [hoofdstuk 8](#8-gegevens-ophalen-zonder-je-bureaublad-te-blokkeren). |

## 13. Werken vanuit de broncode

Dit is alleen nodig als je aan het programma zelf wil werken, of je fouten meteen in een venster wil zien. Je hebt [Python](https://www.python.org/downloads/) 3.10 of nieuwer nodig, en Git.

```
git clone https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool.git
cd Imolia-Desktop-Customization-Tool
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Sluit eerst het gewone programma af: het kan maar één keer tegelijk draaien. Beide gebruiken dezelfde widgetmap. Hoe het programma in elkaar zit, lees je in [ARCHITECTURE.md](ARCHITECTURE.md) (Engels).

## 14. Je widget delen

Iets gemaakt dat anderen ook kunnen gebruiken? Stel hem voor op GitHub:

- **Eerst overleggen of een idee?** Open een [issue](https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/issues/new/choose). Dat mag in het Nederlands.
- **Meteen toevoegen?** Maak een *fork* van het project en dien een *pull request* in, met een map `widgets/<naam_van_je_widget>/`. Daarin zitten je widget, een `README.md` en een schermafbeelding.

Een widget die met het programma wordt meegeleverd, moet in het Nederlands en het Engels werken en de GPL-licentie hebben. De volledige lijst staat in [widgets/README.md](../widgets/README.md#contributing-widgets-to-the-project) (Engels). Hoe je tests schrijft, staat in [tests/README.md](../tests/README.md) (Engels).

Haal wachtwoorden, sleutels en privégegevens uit je bestand voor je het deelt.

## 15. Widgets om van te leren

Alle meegeleverde widgets staan in de map [widgets](../widgets):

- **Klok**: kort en volledig, met een timer en een instellingenvenster.
- **Rekenmachine, takenlijst, notities en Pomodoro-timer**: kleine widgets met het gewone uitzicht.
- **Google Agenda**: gegevens van het internet, op de achtergrond opgehaald.
- **Systeemoverzicht**: zelf getekende grafieken.
- **Webdashboard**: een webpagina in een widget, met een lijst van toestellen.
- **Gmail-inbox**: de uitgebreidste, met versleutelde wachtwoorden en eigen tekenwerk.
