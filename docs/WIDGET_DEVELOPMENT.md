# Comprehensive Widget Development Guide for Imolia Desktop Customizer

*[Nederlandse versie](WIDGET_DEVELOPMENT.nl.md)*

## Table of Contents
1. [Introduction](#introduction)
2. [Setting Up Your Development Environment](#setting-up-your-development-environment)
3. [Widget Basics](#widget-basics)
4. [Creating Your First Widget](#creating-your-first-widget)
5. [Widget Configuration and Customization](#widget-configuration-and-customization)
6. [Styling Your Widget](#styling-your-widget)
7. [Making Your Widget Resizable and Draggable](#making-your-widget-resizable-and-draggable)
8. [Implementing Regular Updates](#implementing-regular-updates)
9. [Saving Configuration Without Flooding the Disk](#saving-configuration-without-flooding-the-disk)
10. [Doing Slow Work Without Freezing the Desktop](#doing-slow-work-without-freezing-the-desktop)
11. [Storing Secrets](#storing-secrets)
12. [Creating a Widget Settings Dialog](#creating-a-widget-settings-dialog)
13. [Languages](#languages)
14. [Qt 6](#qt-6)
15. [Advanced Widget Features](#advanced-widget-features)
16. [Best Practices](#best-practices)
17. [Testing Your Widget](#testing-your-widget)
18. [Adding Your Widget to the Application](#adding-your-widget-to-the-application)
19. [Handling Dependencies](#handling-dependencies)
20. [Error Handling and Logging](#error-handling-and-logging)
21. [Troubleshooting Common Issues](#troubleshooting-common-issues)
22. [Example Widgets](#example-widgets)

## Introduction
This guide provides comprehensive instructions for developing widgets for the Imolia Desktop Customizer. By following this guide, you'll be able to create custom widgets that seamlessly integrate with the application.

## Setting Up Your Development Environment
1. Ensure you have Python 3.10 or higher installed.
2. Clone the Imolia Desktop Customizer repository:
   ```
   git clone https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool.git
   ```
3. Create and activate a virtual environment (the program is for Windows):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```
5. Run the program with `python main.py`. Your widgets are loaded from `Documents\Imolia Desktop Customizer Widgets`, see [Adding Your Widget to the Application](#adding-your-widget-to-the-application).

For how the program is put together, see [ARCHITECTURE.md](ARCHITECTURE.md).

## Widget Basics
All widgets in the Imolia Desktop Customizer should inherit from the `DraggableWidget` class, which provides essential functionality:
- Dragging and resizing capabilities
- Basic configuration management
- Integration with the main application

Inherit from `PanelWidget` instead to get the look of the bundled widgets as well, see [Styling Your Widget](#styling-your-widget).

Key concepts:
- Widgets are self-contained modules
- Each widget manages its own configuration
- Widgets can be resized and moved by the user
- Widgets should have their own settings dialog
- Calls to your `save_config()` are bundled, see [Saving Configuration Without Flooding the Disk](#saving-configuration-without-flooding-the-disk)

## Creating Your First Widget
Here's a template for a basic widget, following the same
`PanelWidget` + `PanelSettingsDialog` pattern as the bundled
widgets (calculator, to-do list, ...):

```python
"""
MyCustomWidget

Dependencies:
PyQt6>=6.5
"""

import json
import os
from PyQt6.QtWidgets import QLabel, QLineEdit, QVBoxLayout
from src.utils.draggable_widget import PanelSettingsDialog, PanelWidget
from src.utils.i18n import translator

# Shown in the settings window. Read without running your file, so use plain text here.
WIDGET_NAME = {'en': 'My widget', 'nl': 'Mijn widget'}
WIDGET_DESCRIPTION = {'en': 'Says hello.', 'nl': 'Zegt hallo.'}
WIDGET_ICON = '👋'

t = translator(nl={
    'Hello, {name}!': 'Hallo, {name}!',
    'Greeting': 'Begroeting',
    'Name:': 'Naam:',
})

class MyCustomWidget(PanelWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def load_config(self):
        config_path = os.path.join(os.path.dirname(__file__), 'my_custom_widget_config.json')
        default_config = {
            'name': 'world',
            'panel_text_color': '#ffffff',
            'bg_opacity': 100,
            'size': (200, 100),
            'position': (100, 100),
        }
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                loaded_config = json.load(f)
                default_config.update(loaded_config)
        return default_config

    def save_config(self):
        config_path = os.path.join(os.path.dirname(__file__), 'my_custom_widget_config.json')
        with open(config_path, 'w') as f:
            json.dump(self.config, f)

    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 14)
        self.label = QLabel()
        self.label.setObjectName('title')  # bold; 'dim' is for less important text
        layout.addWidget(self.label)

        self.setMinimumSize(100, 50)
        size = self.config.get('size', (200, 100))
        self.resize(*size)

        position = self.config.get('position', (100, 100))
        self.move(*position)

        self.updateStyle()
        self.show_greeting()

    def show_greeting(self):
        self.label.setText(t('Hello, {name}!', name=self.config['name']))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def moveEvent(self, event):
        super().moveEvent(event)
        self.config['position'] = (self.x(), self.y())
        self.save_config()

    def updateConfig(self, new_config):
        super().updateConfig(new_config)  # stores the values and applies the style
        self.show_greeting()

    def openSettings(self):
        MyCustomWidgetSettingsDialog(self).exec()

class MyCustomWidgetSettingsDialog(PanelSettingsDialog):
    def add_custom_section(self, layout):
        form = self.form_section(layout, t('Greeting'))
        self.name_input = QLineEdit(self.widget.config['name'])
        form.addRow(t('Name:'), self.name_input)
        self.add_appearance_section(layout)  # text color and background opacity

    def get_config(self):
        return {**super().get_config(), 'name': self.name_input.text()}

# Important: The class must be named 'Widget' for the loader to recognize it
Widget = MyCustomWidget
```

## Widget Configuration and Customization
- Use a `config` dictionary to store customizable properties.
- Implement `load_config()` and `save_config()` methods for persistent storage.
- Use `updateConfig()` for dynamic updates to the widget's appearance and behavior.

## Styling Your Widget
Give your widget the look of the bundled ones by inheriting from `PanelWidget`:

- It draws the dark panel with rounded corners and styles the labels, buttons, fields and lists on it. Do not set a background on `QWidget` in a style sheet of your own: that covers the panel.
- `setObjectName('title')` makes a label a heading, `'dim'` makes it less prominent, and `'accent'` gives a button the blue color. Use `accent` for one button per widget.
- For something extra, override `updateStyle()`, call `super().updateStyle()`, and add your rules: `self.setStyleSheet(self.styleSheet() + '...')`.
- `PanelSettingsDialog` lets the user choose the text color (`panel_text_color`) and the background opacity (`bg_opacity`).
- If you paint everything yourself with `QPainter`, call `draw_panel(painter, self.rect(), opacity)` first and use `ACCENT_COLOR` for highlights.

You are free to choose another look: inherit from `DraggableWidget`, which draws nothing but the resize grip, and use your own style sheet. A widget that should also run on versions before 2.0 needs that too, because `PanelWidget` does not exist there.

## Making Your Widget Resizable and Draggable
The `DraggableWidget` base class provides basic functionality for resizing and moving. 
- Override `resizeEvent` and `moveEvent` to handle size and position changes.
- Save the new size and position in these events to persist them.

## Implementing Regular Updates
If your widget needs to update regularly (e.g., a clock or system monitor):
1. Set up a QTimer in your `initUI` method:
   ```python
   self.timer = QTimer(self)
   self.timer.timeout.connect(self.update_widget)
   self.timer.start(1000)  # Update every 1000 ms
   ```
2. Implement the `update_widget` method:
   ```python
   def update_widget(self):
       # Update your widget's content here
       pass
   ```

Keep this method fast. Anything that can take a moment (a network request, starting another program, reading many files) must not run here - see [Doing Slow Work Without Freezing the Desktop](#doing-slow-work-without-freezing-the-desktop). Wrap the body in `try/except` and log the error: an exception in a timer callback is raised again at every tick.

## Saving Configuration Without Flooding the Disk
`DraggableWidget` wraps the `save_config()` of every widget that inherits from it so that writes are **bundled**. Calling `self.save_config()` returns immediately; your own `save_config()` runs once, about 0.4 seconds after the *last* call, and writes whatever `self.config` contains at that moment. Pending changes are always written when the widget is closed and when the program quits.

What this means for you:
- You can call `save_config()` freely, for example in `moveEvent`, `resizeEvent` or on every keystroke. Dragging a widget used to rewrite the file for every mouse movement.
- If you need the file on disk right now, call `self.flush_config()`.
- Keep `save_config()` itself simple: it should only write `self.config` (or other state) to disk. Calls made from a thread other than the main thread are executed immediately, not bundled.
- If you override `closeEvent`, call `super().closeEvent(event)` so pending changes are written.

## Doing Slow Work Without Freezing the Desktop
Qt draws and handles the mouse on one thread. If your widget waits for a network answer or a slow program on that thread, **the whole desktop freezes** (the overlay and every other widget share it). Do slow work in a background thread and hand the result back with a **signal**, which Qt delivers on the main thread:

```python
import threading
from PyQt6.QtCore import pyqtSignal

class MyWidget(DraggableWidget):
    result_ready = pyqtSignal(object)          # emitted from the thread, received on the UI thread

    def __init__(self):
        super().__init__()
        self._busy = False
        self.result_ready.connect(self.on_result)

    def refresh(self):
        if self._busy:                         # never start two jobs at once
            return
        self._busy = True
        threading.Thread(target=self._work, daemon=True).start()

    def _work(self):                           # runs in the background: do NOT touch any widget here
        try:
            data = download_something()        # slow
        except Exception as e:
            data = e
        try:
            self.result_ready.emit(data)
        except RuntimeError:                   # the widget was closed in the meantime
            pass

    def on_result(self, data):                 # back on the UI thread: update the interface here
        self._busy = False
        ...
```

Show the last known data while a refresh runs or fails, instead of a blank widget. Examples in this project: the Gmail Inbox, Google Calendar and System Overview widgets.

## Storing Secrets
Never keep passwords or API keys as plain text in your widget's `_config.json`. The Gmail Inbox widget encrypts them with **Windows DPAPI** through `ctypes` (`CryptProtectData` / `CryptUnprotectData`), which ties the secret to the current Windows user on this PC. Look at `encrypt_password()` in that widget. Two things to copy exactly:
- Create your own library object, `ctypes.WinDLL('crypt32')`, instead of using the shared `ctypes.windll.crypt32`. Widgets set `argtypes` on the functions, and the shared object makes two widgets overwrite each other's settings, which breaks the encryption of whichever loaded first.
- Never write a secret, or the content of what the user typed, to the log; log the *type* of an error instead.

Say in your README which data your widget sends where.

## Creating a Widget Settings Dialog
Use `WidgetSettingsDialog` (from `src.utils.draggable_widget`). It gives your dialog the look of the program (light and dark), the **Save** and **Cancel** buttons, and a section with the update interval. You override:

| Method | For |
|---|---|
| `add_behavior_section(layout)` | The section with the update interval (`update_interval` in your config, in seconds). Override it with `pass` if an interval means nothing for your widget. |
| `add_custom_section(layout)` | Your own fields. |
| `get_config()` | Returns a dict with the new values. Call `super().get_config()` first if you kept the interval. |

`self.form_section(layout, title)` adds a framed section and returns a `QFormLayout`:

```python
class MyWidgetSettingsDialog(WidgetSettingsDialog):
    def add_custom_section(self, layout):
        form = self.form_section(layout, t('Appearance'))
        self.name_input = QLineEdit(self.widget.config.get('name', ''))
        form.addRow(t('Name:'), self.name_input)
        self.color_button = ColorButton(self.widget.config['color'])
        form.addRow(t('Text color:'), self.color_button)

    def get_config(self):
        config = super().get_config()
        config.update(name=self.name_input.text(), color=self.color_button.color())
        return config
```

**Save** passes the result of `get_config()` to `widget.updateConfig()`, which merges it into `widget.config` and calls `save_config()`. Never change `widget.config` in the dialog itself: then **Cancel** would not cancel anything. `ColorButton` keeps the chosen color for you (`color()`, `set_color()`).

## Languages
The program is available in English and Dutch, and so are the bundled widgets. For your own widget this is optional.

- Write your texts in English and wrap them in `t(...)`. `translator(nl={...})` holds the Dutch texts. Without a translation the English text is shown.
- Values go in by name: `t('{count} unread', count=5)`. Do not use an f-string inside `t()`: the key would be different every time.
- Do not translate texts you store in the config file.
- When the user changes the language, all widgets are created again. Translate when you build the interface, not at the top of your file.
- `native_locale()` (from `src.utils.i18n`) returns a `QLocale` for the names of days and months.

## Qt 6
The program uses PyQt6. Coming from PyQt5, these are the changes you meet most:

| PyQt5 | PyQt6 |
|---|---|
| `Qt.AlignCenter`, `QFont.Bold` | `Qt.AlignmentFlag.AlignCenter`, `QFont.Weight.Bold` |
| `dialog.exec_()` | `dialog.exec()` |
| `event.globalPos()` | `event.globalPosition().toPoint()` |
| `QAction` in `QtWidgets` | `QAction` in `QtGui` |
| `QDesktopWidget` | `QGuiApplication.screens()` |

Existing widgets that import `PyQt5` keep working: the program gives them PyQt6 with the old names added (see [ARCHITECTURE.md](ARCHITECTURE.md#widgets-for-pyqt5-pyqt5_compatpy)). Do not mix `PyQt5` and `PyQt6` imports in one widget.

## Advanced Widget Features
- Implement custom context menus for additional functionality.
- Use Qt's event system for complex interactions.
- Consider adding keyboard shortcuts for power users.

## Best Practices
- Follow PEP 8 style guidelines.
- Use meaningful variable and function names.
- Comment your code, especially for complex logic.
- Handle errors gracefully, especially when loading/saving configurations.
- Optimize for performance, especially if your widget updates frequently.

## Testing Your Widget
Put tests in `tests/test_<your_widget>.py`; [tests/README.md](../tests/README.md) explains how the test suite works and has more detail. In short:
- A widget is a plain `.py` file, so load it with `importlib.util.spec_from_file_location(...)`. A widget saves its config next to its own file; to keep the repository clean, copy the file to a temporary folder first (`WidgetCase` in `test_small_widgets.py` does this).
- Set `os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')` **before** creating a `QApplication`, so the tests run without a screen (also in CI).
- Create as few Qt widgets as you can - one per test class, in `setUpClass` - and reset their state in `setUp`.
- **Never use the real network.** Patch the function that connects (see how the Gmail tests replace `imaplib.IMAP4_SSL`), and use clearly fake addresses such as `test.persoon@example.com`.
- Do not let timers or threads outlive your test class: a `QTimer.singleShot(...)` started in your widget's `__init__` fires later, during *another* test module. Patch it while creating the widget and stop the widget's timers in the class cleanup.
- Test the logic that does not need Qt (parsing, formatting, encryption) directly, and check it also behaves when an optional module is missing.

## Adding Your Widget to the Application
There are two situations.

**For your own use:**
1. Implement your widget as described in this guide, in a single `.py` file.
2. Ensure the main widget class is aliased as `Widget` (`Widget = MyCustomWidget`). The program recognises a widget by this line.
3. Copy the file **directly** into your widgets folder, `Documents\Imolia Desktop Customizer Widgets` (open it with **Open folder** in the settings window). Subfolders are not scanned.
4. Click **Refresh** in the settings window and switch your widget on. After changing the file of a widget that already ran, restart the program.

**To contribute it to the project:** add a folder `widgets/<widget_name>/` containing the widget file, a `README.md` and a `screenshots/` folder, and follow the checklist in [widgets/README.md](../widgets/README.md#contributing-widgets-to-the-project) - including the GPL license header that the other files start with, and an entry in the [CHANGELOG](../CHANGELOG.md).

The program copies the `.py` files of the bundled widgets into the user's widgets folder at start, and updates them there as long as the user did not edit them.

## Handling Dependencies
Dependencies are declared declaratively, not installed by your own code -
there is no `install_dependencies()` method to implement.

List every dependency on its own line, as `package>=version`, inside a
`Dependencies:` block in your widget file's module docstring:

```python
"""
MyCustomWidget

Dependencies:
PyQt6>=6.5
requests>=2.28.1
"""
```

`WidgetManager` parses this block automatically (see
`parse_dependencies()` in `src/utils/widget_loader.py`). If something is
missing, the settings window shows an **Install** button instead of the switch -
you don't write or call any install logic yourself. `PyQt6` is always there
and doesn't strictly need to be listed, but doing so anyway is the
convention every bundled widget follows.

A few things worth knowing about how this works in practice:
- If the package is already importable in the running
  process - true for anything the app was built with, like `psutil` or
  `requests` - it's used as-is; nothing gets reinstalled. `==2.28.1` also accepts a
  newer 2.x version.
- Otherwise, dependencies are installed into the app's own managed
  packages folder (`%APPDATA%\Imolia Desktop Customizer\packages`) via
  pip, using an embedded Python interpreter when running as a packaged
  `.exe`. This requires internet access and can take a moment the first
  time a genuinely new dependency is needed.
- **A package needs a ready-made wheel on PyPI** to be installable in the
  packaged `.exe`; packages that must be compiled during installation can't
  be installed. If your widget needs one, add it to `hiddenimports` in
  `Imolia Desktop Customizer.spec` so it's bundled when the app is built.
  The same goes for standard-library modules that only a widget uses, such as
  `imaplib` and `winsound` (used by the Gmail Inbox widget): PyInstaller only
  includes what the app itself imports, so a widget needing more fails with
  `ModuleNotFoundError` in the `.exe` until the module is listed there and the
  app is rebuilt.
- Prefer a minimum version (`requests>=2.28`) over an exact one: an exact
  version can disappear from PyPI, and then installing fails.

## Error Handling and Logging
The program writes its log to `%APPDATA%\Imolia Desktop Customizer\logs\app.log` (it rotates at 2 MB). Only loggers whose name starts with `DesktopCustomizer` end up in that file, so name yours like this:

```python
import logging

logger = logging.getLogger('DesktopCustomizer.MyWidget')

# Usage
logger.debug("Debugging information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")
```

- **Do not use `logging.getLogger(__name__)`**: that logger is not under `DesktopCustomizer`, so your messages never reach `app.log` (users are told to look there when something goes wrong).
- **Never call `logging.basicConfig()`** in a widget. It reconfigures logging for the whole program (and, with a filename, writes a log file into the working directory).
- Log important events, errors, and state changes in your widget, but never secrets or what the user typed.
- Use try-except blocks to handle potential errors gracefully, especially in timer callbacks and signal handlers: an unhandled exception there is reported to the user (once per distinct error) and logged as critical.

## Troubleshooting Common Issues
- Widget not appearing: 
  - Check that the file is directly in the widgets folder, ends in `.py` and contains the line `Widget = <ClassName>`, then click **Refresh**.
  - Do not give the file the name of a Python module, such as `calendar.py` or `random.py`: that module is then loaded instead of your widget, or the other way around.
  - Verify that all dependencies are correctly installed.
  - Check the application logs for any error messages during widget initialization.
- Styling issues: 
  - Ensure all style properties are properly set and updated.
  - Verify that the `updateStyle` method is called after any configuration changes.
- Performance problems: 
  - Profile your code and optimize heavy operations.
  - Consider using background threads for time-consuming tasks.
- Configuration not saving:
  - Verify the `save_config` method is called appropriately.
  - Check file permissions for the configuration file location.
  - If you copy a widget file to run multiple instances, make sure each
    copy's config filename is derived from its own filename (see the
    Web dashboard widget) - a fixed filename means every copy
    overwrites the same shared file.
- Settings dialog crashes on Save:
  - `app.log` shows the error. Check that every field `get_config()` reads
    is created in one of the section methods.
- Dependency issues:
  - Double-check the `Dependencies:` block in your widget's docstring -
    the package name must be the name on PyPI, and the version must exist
    there (a removed version fails every time).
  - Installing a new dependency in a packaged `.exe` requires internet
    access; check the app log if it seems to hang or fail silently.

## Example Widgets
For more detailed examples, refer to the following widgets in the `widgets` folder:
- Clock Widget - a short, complete example: a `QTimer`, translations and a settings dialog
- System Overview Widget - a custom-painted interface (`QPainter`), live graphs, and measuring in a background thread
- Calculator, To-do List, Quick Notes and Pomodoro Timer Widget - small, simple widgets in the shared look
- Google Calendar Widget - fetching data from the network in a background thread, with a cache of the last result
- Gmail Inbox Widget - the most complete example: background threads and signals, encrypted passwords (DPAPI), a custom-painted interface with an embedded text view, graceful behavior when an optional module is missing, and an extensive test file
- Web Dashboard Widget - `QWebEngineView`, a settings dialog with a list of devices, and a per-file (not fixed) config filename to safely support running multiple copies at once

These examples demonstrate various techniques and best practices for widget development.

Remember to thoroughly test your widget in various scenarios and with different configurations to ensure stability and performance. Always provide clear error messages and logging to help diagnose issues that may arise during development or use.
