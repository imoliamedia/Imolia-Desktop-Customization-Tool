# Imolia Desktop Customizer

![Imolia Media Logo](https://www.imoliamedia.be/assets/img/favicon/android-chrome-192x192.png)

A powerful, open-source desktop customization tool for Windows, developed by Imolia Media. It puts small, always-visible widgets - clock, system graphs, your inbox, a to-do list, and more - on your desktop, and lets you write your own.

![A desktop with several Imolia widgets](docs/images/desktop-overview.png)

![The settings window](docs/images/settings-window.png)

*(The repository is called `Imolia-Desktop-Customization-Tool`; the program itself is called **Imolia Desktop Customizer**.)*

## Features

- A transparent overlay across all your monitors that holds your widgets; clicks outside the widgets go straight to your desktop
- One clear settings window: switch widgets on and off, with a light and a dark look that follows Windows
- Widgets in one matching style, each with its own text color and background opacity (the clock is always transparent)
- **English and Dutch**: the program and its widgets follow the language of Windows, or the one you choose
- Nine widgets included (see below), and an easy way to write your own; widgets written for older versions (PyQt5) keep working
- System tray icon: left-click shows/hides everything, right-click opens the menu
- Widget dependencies are installed from the settings window with one click

## Requirements

- Windows (developed and tested on Windows 11; Windows 10 should work too)
- To run the downloaded program: nothing else
- To run from source: Python 3.10 or newer (tested on 3.10 and 3.12)

## Installation

**Download the newest version** from the [Releases page](https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/releases/latest):

- **Installer (recommended):** `Imolia.Desktop.Customizer.Setup.<version>.exe`. It needs no administrator rights, adds the program to the Start menu and can start it with Windows.
- **Without installing:** the `.zip`. Unzip it, keep the files together and run `Imolia Desktop Customizer.exe`.

Windows may warn about an unknown publisher, because the program has no paid digital signature. Choose **More info > Run anyway** if you downloaded it from the page above. The [CHANGELOG](CHANGELOG.md) lists what is in each version.

**Or run from source:**

```
git clone https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool.git
cd Imolia-Desktop-Customization-Tool
pip install -r requirements.txt
python main.py
```

Then right-click the tray icon, choose **Settings** and switch on the widgets you want. The [User Guide](docs/USER_GUIDE.md) explains everything step by step.

## Bundled widgets

| Widget | File | What it does |
|---|---|---|
| [Clock](widgets/clock_widget/README.md) | `clock_widget.py` | The time, with your choice of format, font and color |
| [Calculator](widgets/calculator/README.md) | `calculator.py` | A small calculator; also works with your keyboard |
| [To-do list](widgets/modern_todo_widget/README.md) | `modern_todo_widget.py` | A task list that is saved between sessions |
| [Pomodoro Timer](widgets/Pomodoro%20Productivity%20Timer%20Widget/README.md) | `Pomodoro Productivity Timer.py` | A work/break timer with pause, long breaks and a sound |
| [Quick Notes](widgets/Quick%20Notes%20Widget/README.md) | `Quick Notes.py` | Notes that save themselves |
| [System Overview](widgets/system_overview_widget/README.md) | `system_overview_widget.py` | Task Manager-style live graphs for CPU, memory, GPU, GPU memory, network and disk, all at once |
| [Google Calendar](widgets/google_calendar_widget/README.md) | `google_calendar_widget.py` | A calendar and your upcoming events from one or more Google Calendars |
| [Gmail Inbox](widgets/gmail_inbox_widget/README.md) | `gmail_inbox_widget.py` | Unread mail of several Gmail accounts at once; read, trash and mark mail in the widget |
| [Web dashboard](widgets/ESP32%20Web%20Dashboard%20Widget/README.md) | `esp32_web_dashboard.py` | The web page of a device on your network (an ESP32 project, a 3D printer's Mainsail/Fluidd page, ...) as a desktop widget |

### What they look like

| [**System overview**](widgets/system_overview_widget/README.md) | [**Gmail inbox**](widgets/gmail_inbox_widget/README.md) | [**Google Calendar**](widgets/google_calendar_widget/README.md) |
|:---:|:---:|:---:|
| [![System overview](widgets/system_overview_widget/screenshots/system_overview_widget_screenshot.png)](widgets/system_overview_widget/README.md) | [![Gmail inbox](widgets/gmail_inbox_widget/screenshots/gmail_inbox_widget_screenshot.png)](widgets/gmail_inbox_widget/README.md) | [![Google Calendar](widgets/google_calendar_widget/screenshots/multiple-Google-Calendars.png)](widgets/google_calendar_widget/README.md) |
| [**Web dashboard**](widgets/ESP32%20Web%20Dashboard%20Widget/README.md) | [**To-do list**](widgets/modern_todo_widget/README.md) | [**Calculator**](widgets/calculator/README.md) |
| [![Web dashboard](widgets/ESP32%20Web%20Dashboard%20Widget/screenshots/web_dashboard_widget_screenshot.png)](widgets/ESP32%20Web%20Dashboard%20Widget/README.md) | [![To-do list](widgets/modern_todo_widget/screenshots/modern_todo_widget_screenshot.png)](widgets/modern_todo_widget/README.md) | [![Calculator](widgets/calculator/screenshots/calculator_widget_screenshot.png)](widgets/calculator/README.md) |
| [**Quick notes**](widgets/Quick%20Notes%20Widget/README.md) | [**Pomodoro timer**](widgets/Pomodoro%20Productivity%20Timer%20Widget/README.md) | [**Clock**](widgets/clock_widget/README.md) |
| [![Quick notes](widgets/Quick%20Notes%20Widget/screenshots/quick_notes_widget_screenshot.png)](widgets/Quick%20Notes%20Widget/README.md) | [![Pomodoro timer](widgets/Pomodoro%20Productivity%20Timer%20Widget/screenshots/pomodoro_widget_screenshot.png)](widgets/Pomodoro%20Productivity%20Timer%20Widget/README.md) | [![Clock](widgets/clock_widget/screenshots/clock_widget_screenshot.png)](widgets/clock_widget/README.md) |

*(The images show made-up demo data. Click one to read more about the widget.)*

More about the widgets folder, adding your own and contributing one: [widgets/README.md](widgets/README.md).

## Documentation

| Document | For |
|---|---|
| [User Guide](docs/USER_GUIDE.md) | Installing, using and managing the program |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | When something does not work; where the log is |
| [Widget Development Guide](docs/WIDGET_DEVELOPMENT.md) ([Nederlands](docs/WIDGET_DEVELOPMENT.nl.md)) | Writing your own widget |
| [Architecture](docs/ARCHITECTURE.md) | How the program is put together |
| [Releasing](docs/RELEASING.md) | Building, checking and publishing a release |
| [Testing](tests/README.md) | Running and writing tests |
| [Changelog](CHANGELOG.md) | What changed in which version |
| [Contributing](CONTRIBUTING.md), [Code of Conduct](CODE_OF_CONDUCT.md), [Security](SECURITY.md) | Taking part in the project |

## Building the Windows executable

The distributable build is produced from `Imolia Desktop Customizer.spec`.

```
pip install -r requirements.txt
pip install pyinstaller
pyinstaller --noconfirm "Imolia Desktop Customizer.spec"
```

This requires the `embedded_python` folder (a portable Python build, [see its README](embedded_python/README.md)) in the project root - it is bundled as-is via the spec's `datas`, not processed by PyInstaller.

The result is `dist/Imolia Desktop Customizer/`. **Distribute the entire folder**, not just the `.exe` file inside it. [docs/RELEASING.md](docs/RELEASING.md) lists the checks to do before you publish a build, and how to make the installer from it (`installer/Imolia Desktop Customizer.iss`).

## Running the tests

```
python -m unittest discover tests
```

See [tests/README.md](tests/README.md).

## Contributing

We welcome contributions! Please see our [Contribution Guidelines](CONTRIBUTING.md). Want to write a widget? Start with the [Widget Development Guide](docs/WIDGET_DEVELOPMENT.md).

## License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

## About Imolia Media

Imolia Media is committed to creating innovative, user-friendly software solutions. Learn more about us at [www.imoliamedia.be](https://www.imoliamedia.be).
