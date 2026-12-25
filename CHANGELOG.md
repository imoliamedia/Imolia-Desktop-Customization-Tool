# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Added
- The guide for making your own widget is now also available in Dutch, with an example
  file to start from (`docs/examples/voorbeeld_widget.py`).

## [2.0.1] - 2026-12-24
### Fixed
- The clock had a dark panel behind the digits since 2.0.0. It is always transparent
  again, and the setting for its background opacity is gone.

## [2.0.0] - 2026-12-24
### Added
- **English and Dutch.** The program and all bundled widgets follow the language
  of Windows, or the language you choose under Settings > General.
- **A new settings window**: every widget with an icon and a description, a
  switch that works at once, and pages for general settings and information
  (including who makes the program, with a link to the website). It follows the light
  or dark mode of Windows.
- **An installer**, next to the zip: no administrator rights needed, in English and
  Dutch, with a Start menu entry and the choice to start with Windows.
- Pomodoro timer: pause and resume, a long break, a sound at the end of a block,
  and a count of the blocks you finished today.
- To-do list: real tick boxes, dragging tasks into another order, and removing
  all finished tasks at once.
- Bundled widgets are updated automatically when a new version of the program
  starts. Files you edited yourself are never overwritten.
- **Restore** in the settings window brings back bundled widgets you deleted.
- Screenshots of every widget in the documentation.

### Changed
- **The program now uses Qt 6** (PyQt6) instead of Qt 5, which no longer gets
  updates. Widgets written for PyQt5 keep working.
- Running from source needs Python 3.10 or newer.
- Updated the calendar libraries, PyInstaller and the bundled Python (3.13.17).
- **All widgets share one look**: a dark panel with rounded corners. Each has a text
  color and a background opacity to choose; the separate colors for buttons, lists
  and borders are gone. The clock can still be shown without a background.
- Google Calendar shows the color of a calendar as a line in front of an event, and
  the to-do list shows how many tasks are open.
- The calculator moves by its display; the separate handle is gone.
- All settings dialogs have the same look, and **Cancel** really cancels.
- Updated `requests`, `urllib3` and `certifi`; the old versions had known
  vulnerabilities. A widget that asks for an exact version also accepts a newer
  one with the same major number.
- The program can only run once at a time.
- Routine messages no longer fill the log.

### Removed
- The widgets **System Monitor** (System overview shows more) and **LLM Chat**
  (it used an outdated interface of OpenAI). If you have them, their files stay
  in your widgets folder.

### Fixed
- To-do list: changing the text of a task was not saved.
- Google Calendar: the refresh interval you set was limited to 5 minutes.
- Web dashboard: saving the settings switched back to the first device.
- Memory use grew by about 400 MB per hour while the Web dashboard widget
  was active, because every repaint of the overlay went through the video driver.
- Google Calendar: events are shown in local time instead of UTC, today's
  all-day events are listed, a day with both all-day and timed events no longer
  gives an error, events of several days are shown on each day, and the
  selected day moves along at midnight.
- A bundled widget you deleted no longer comes back at every start.
- A widget you switch off really stops; its timers kept running.
- Installing extra packages in the packaged program: packages are fetched for the
  right Python version and are recognised once installed.

### Security
- The calculator no longer runs its input as program code.
- The secret iCal address of a calendar is no longer written to the log, and is
  removed from existing log files at the first start.

## [1.2.0] - 2026-11-21
### Added
- New **Gmail Inbox** widget: the unread mail of several Gmail accounts at
  once, checked every X minutes. Give each account a display name so no
  address is visible on screen. Click a mail to read it **inside the widget**
  (text, or a simplified, safe version of formatted mails: images are never
  loaded and scripts, frames and forms are removed), mark it as read or move
  it to the trash from there. Choose your own notification sound and use the
  do-not-disturb button. Signs in with Google app passwords over IMAP; the
  passwords are stored encrypted with Windows DPAPI.
- New **System Overview** widget: a Task Manager-style dashboard showing CPU,
  memory, GPU, GPU memory, network and disk at once, each with a live graph.
  Includes GPU temperature and power draw (NVIDIA); CPU temperature is shown
  when LibreHardwareMonitor/OpenHardwareMonitor is running.
- New documents: `docs/TROUBLESHOOTING.md`, `docs/ARCHITECTURE.md`,
  `docs/RELEASING.md`, `tests/README.md`, `embedded_python/README.md`,
  `SECURITY.md`, a feature-request issue template and a pull request template.
  READMEs and screenshots for the widgets that had none, and a screenshot of a
  desktop in the main README.
- A `release/README.md` for the download and release notes per version in
  `docs/releases/`.

### Changed
- Documentation overhaul: the User Guide, all widget READMEs, the Widget
  Development Guide, CONTRIBUTING and the issue template were checked against
  the program and corrected (for example the settings window has no "Widgets"
  tab, the tray menu opens with a right-click, and the overlay sits behind
  normal windows). The Code of Conduct is now Contributor Covenant 2.1. The
  ESP32 README is in English. The product is called "Imolia Desktop Customizer"
  throughout. The contact address is info@imoliamedia.be.
- Widgets no longer rewrite their config file on every mouse movement while
  being dragged or resized: changes are bundled and written shortly after
  you stop (and always when the widget closes or the app quits).
- The application log now rotates (2 MB, 3 backups) instead of growing without
  limit - it had reached 93 MB.
- The Calculator, Pomodoro, Quick Notes and Google Calendar widgets now log
  under `DesktopCustomizer.<Name>`, so their messages end up in `app.log`; they
  also no longer call `logging.basicConfig`, which reconfigured logging for the
  whole program.
- The System Monitor settings window shows one update-interval field instead of
  two (the second one was ignored).
- All source files now start with the GPL license header.
- CI tests on Python 3.9 and 3.12 and shows which test failed.
- `setup.py` is up to date (version, Python versions) and its `desktop-customizer`
  command works from an editable install (`pip install -e .`).

### Fixed
- Opening *Widgets Beheren* no longer starts an endless refresh loop
  (`RecursionError`) that flooded the log.
- Clock widget: the color and font pickers now take effect, the text no longer
  overflows when you resize (also for italic), and the resize handle stays at
  the visible text.
- The settings of the Pomodoro and System Monitor widgets no longer crash on
  *Save*, and both now have a working color picker. The To-Do widget now keeps
  the colors you choose instead of always saving the default.
- The Google Calendar widget no longer freezes the desktop while it downloads
  your calendars (up to 10 seconds per calendar on a slow or missing
  connection, and again on every click on a date). It now downloads in the
  background and keeps showing the last loaded events if a refresh fails.
- The LLM Chat widget could not connect at all with the bundled `openai`
  0.27: it only supported the newer API. It now works with both, no longer
  freezes while waiting for an answer, and no longer lists retired
  non-chat models.
- The LLM Chat widget stored your OpenAI API key as plain text in its config
  file and wrote it to a debug log. The key is now stored encrypted with
  Windows DPAPI (an existing plain-text key is converted automatically) and
  is never logged.
- Gmail Inbox and LLM Chat both use Windows DPAPI; when both were active they
  overwrote each other's settings and encryption failed.
- The packaged program now contains the standard-library modules the Gmail
  Inbox widget needs (`imaplib`, `html.parser`, `winsound`); without them the
  widget failed to load.
- The package manager no longer needs `distutils`, which was removed in
  Python 3.12 (it only worked where `setuptools` happened to be installed).
- A stale `settings.json` with test data is no longer tracked in git, and the
  extension modules (`*.pyd`) of the bundled embedded Python are now tracked,
  so a fresh clone can build a complete app.

## [1.1.0] - 2026-09-06
### Added
- New ESP32 Web Dashboard widget: embeds the web interface of any device on
  your local network (an ESP32 project, a 3D printer's Mainsail/Fluidd page,
  etc.) directly on the desktop. Supports multiple systems via a dropdown,
  or copy the widget file under a different name to show several dashboards
  at once, each remembering its own configuration.
- Automated test suite (`tests/`) covering settings, the package manager,
  and widget auto-discovery.
- The real PyInstaller build recipe (`Imolia Desktop Customizer.spec`) is
  now version-controlled, so every build is reproducible.

### Fixed
- The app no longer crashes silently on startup - errors are logged and
  shown in a message box instead.
- A fresh installation no longer shows an empty overlay: bundled widgets
  are now automatically copied into the user's widgets folder.
- Widgets no longer try to reinstall their dependencies (and stall
  startup by several seconds) every time the app launches.
- Fixed a System Monitor crash caused by an outdated `psutil` pin
  incompatible with modern Python.
- The overlay is now properly click-through outside of widgets: it no
  longer intercepts clicks meant for the desktop or taskbar.
- The overlay now spans all connected monitors instead of only the one
  active at startup, so widgets can be placed on any screen.
- Fixed a black-screen/taskbar-disappearing issue caused by Windows'
  fullscreen-detection heuristics.
- `pip install -r requirements.txt` and CI no longer fail (a corrupted
  requirements file, and later a yanked `requests` version, both fixed).

## [1.0.0] - 2025-04-17
### Added
- New Google Calendar widget for displaying events from multiple Google Calendars
- Improved menu display for better user interaction

### Changed
- Enhanced overall user interface for a more modern look
- Updated widget management system for better performance
- Updated project license from MIT to GNU General Public License v3.0

### Removed
- Removed multi-language support to simplify the application
- Removed the option to start automatically with Windows due to system restrictions

### Fixed
- Various bug fixes and performance improvements

## 0.1.0 - 2024-09-26
### Added
- Initial release of the Desktop Customization Tool
- Basic structure for the application
- Transparent overlay functionality
- Clock widget
- System tray icon integration
- Basic settings and configuration options

[Unreleased]: https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/compare/v2.0.1...HEAD
[2.0.1]: https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/compare/v2.0.0...v2.0.1
[2.0.0]: https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/compare/v1.2.0...v2.0.0
[1.2.0]: https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/compare/Beta...v1.1.0
[1.0.0]: https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/releases/tag/Beta
