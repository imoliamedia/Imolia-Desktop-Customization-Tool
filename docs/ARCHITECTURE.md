# Architecture

How Imolia Desktop Customizer is put together. For using the program see the [User Guide](USER_GUIDE.md); for writing a widget see the [Widget Development Guide](WIDGET_DEVELOPMENT.md).

## The big picture

```
main.py ──► Settings ──► %APPDATA%\Imolia Desktop Customizer\settings.json
   │
   ├──► Overlay  (transparent window over all screens, holds the widgets)
   │       ├── WidgetManager ──► scans Documents\Imolia Desktop Customizer Widgets\*.py
   │       │        └── PackageManager ──► installs missing widget dependencies (embedded Python + pip)
   │       ├── widget_seeder ──► copies the bundled widgets there if missing
   │       └── widgets: DraggableWidget subclasses, one per active widget
   │
   └──► SystemTrayIcon ──► SettingsWindow
```

| Piece | File |
|---|---|
| Start-up, error handling | `main.py` |
| The overlay | `src/core/overlay.py` |
| Tray icon and its menu | `src/core/tray_icon.py` |
| Settings window | `src/gui/settings_window.py` |
| Colors, style sheet and small controls of all windows | `src/gui/theme.py` |
| Translations | `src/utils/i18n.py`, `src/locale/nl.py` |
| Keeping widgets for PyQt5 working | `src/utils/pyqt5_compat.py` |
| Finding, loading and activating widgets | `src/utils/widget_loader.py` |
| Installing widget dependencies | `src/utils/package_manager.py` |
| Copying the bundled widgets to the user | `src/utils/widget_seeder.py` |
| Application settings | `src/utils/settings.py` |
| Base class of every widget and the standard settings dialog | `src/utils/draggable_widget.py` |
| Logging | `src/utils/logger.py` |
| Names and folder constants | `src/config.py` |

## Start-up (`main.py`)

1. When running as a PyInstaller build (`sys.frozen`), the file first prepares the environment: the embedded Python and its `Scripts` folder are put on `PATH`, and `QT_QPA_PLATFORM_PLUGIN_PATH` and the Qt DLL folder are set (needed because PyInstaller 6 nests data under `_internal`). In every run, also from source, the QtWebEngine flags `--disable-gpu --disable-gpu-compositing --disable-software-rasterizer` are set (unless already set): Chromium's GPU rendering conflicted with the transparent overlay and could black out the screen and hide the taskbar. `QT_QUICK_BACKEND=software` is set for a related reason: by default a `QWebEngineView` switches the whole overlay window to OpenGL, and every repaint of any widget then leaked a little memory in the video driver (about 400 MB per hour).
2. `QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)` is set at module level, before any `QApplication` exists, because the Web dashboard widget loads `QtWebEngineWidgets` only later.
3. `sys.excepthook` is replaced: an uncaught exception is logged and shown in a message box **once per distinct error**, the program keeps running (Qt keeps its event loop going after an error in a slot).
4. The logger is set up. `acquire_instance_lock()` then takes a lock file (`app.lock` in the `%APPDATA%` folder); if another copy is running, a message says so and this one exits. After that `Overlay` and `SystemTrayIcon` are created. `Settings` and the language are loaded before the lock, so that message is translated too. A failure here shows a message box and exits.

## The overlay (`src/core/overlay.py`)

- A frameless, translucent window (`WindowStaysOnBottomHint | Tool`), so it sits at the bottom of the window stack: widgets are visible on the desktop, normal windows cover them.
- Its geometry is the union of **all screens**, made 1 pixel smaller than the screen. A borderless window that exactly covers a monitor is treated by Windows as a fullscreen game, which could make the desktop compositor black out the screen.
- It is clickable only where a widget is: every 250 ms `update_click_through_mask()` sets a mask (`setMask`) containing the geometries of the visible widgets, so clicks elsewhere fall through to the desktop.
- `load_active_widgets()` activates the widgets named in settings and deactivates the rest. Each widget becomes a child of the overlay; its saved size and position are clamped to the screen, because a configuration may come from another monitor setup.
- If a widget cannot be activated, a message box says so; the details are in the log.

## Widgets (`src/utils/draggable_widget.py`)

Every widget is a `DraggableWidget` (a frameless `QWidget` with a translucent background) that handles dragging and a resize handle in the bottom-right corner. A widget provides `load_config()`, `save_config()`, `updateConfig()` and `openSettings()`, and ends its file with `Widget = <ClassName>`.

`DraggableWidget` wraps each subclass's `save_config()` (through `__init_subclass__`) so that calls are **bundled**: the write happens about 0.4 s after the last call, and always on `closeEvent` and `aboutToQuit` (`flush_config()`). Before this, dragging rewrote the config file for every mouse move.

`WidgetSettingsDialog` is the standard settings dialog (Save/Cancel and an update-interval spinner) in the style of the program; widgets add their own fields through `form_section()`, `add_custom_section()` and `get_config()`.

The **shared look** of the bundled widgets lives in the same file. `PanelWidget` draws the dark rounded panel (`draw_panel()`) and applies `panel_stylesheet()` to the buttons, fields and lists on it; `PanelSettingsDialog` adds the *Appearance* section. The two settings are `panel_text_color` and `bg_opacity`. The Gmail and System overview widgets paint everything themselves and only use `draw_panel()`; the clock has no panel at all and is always transparent; the text color of those two and of the clock is called `color`. Color settings of versions before 2.0 stay in the config files, unused, so going back to an older version works.

## Finding, loading and activating widgets (`widget_loader.py`)

- **Scanning** (`WidgetManager.scan_widgets`): every `*.py` directly in the widgets folder is a candidate; subfolders are not scanned. A file counts as a widget when it contains `Widget = <name>` or `class Widget` (`is_valid_widget_file`). `parse_metadata()` reads `WIDGET_NAME`, `WIDGET_DESCRIPTION` and `WIDGET_ICON` from the file **without running it**; without a name, one is made from the file name.
- **Dependencies** (`parse_dependencies`): read from a `Dependencies:` block in the module docstring (one `package>=version` or `package==version` per line). If there is none, `<name>_requirements.txt` or `<name>_dependencies.json` next to the widget are tried. PyQt5 counts as present, see [Widgets for PyQt5](#widgets-for-pyqt5-pyqt5_compatpy).
- **Activating** (`activate_widget`): check the dependencies (installing them first if needed, in a background thread), import the file with `importlib` (the widgets folder and the packages folder are put on `sys.path` for the import), and instantiate its `Widget`. A module is imported once per process, so a changed widget file is picked up after a restart.
- **Deactivating**: `widget.close()`, then `deleteLater()`, because a closed widget is still a child of the overlay and its timers keep running.

Because widgets are imported by file name, two widget files with the same name cannot coexist.

## Dependencies (`package_manager.py`)

1. First check whether the package is already importable in the running process (true for everything bundled into the `.exe`, and for packages in a source environment); if so nothing is installed.
2. Otherwise run `pip install <package> --target %APPDATA%\Imolia Desktop Customizer\packages` with the **embedded Python** (`embedded_python\python.exe`, a portable Python 3.13, see [its README](../embedded_python/README.md)). pip itself is set up on first use (`ensurepip`, or else `get-pip.py` is downloaded). A pip cache lives in `pip_cache` and the installed packages are recorded in `packages_status.json`, both next to the `packages` folder.

The embedded Python (3.13) is not the Python the `.exe` runs on (3.12), so in a build pip is told to fetch packages for the version of the `.exe` (`--python-version`, `--only-binary=:all:`). The limitation is that a package without a ready-made wheel cannot be installed. A requirement `==x.y` is also met by a newer version with the same major number, so older widgets keep working when the program ships a newer package. Versions are compared with a small `LooseVersion` class in this file (the standard `distutils` was removed in Python 3.12).

## Seeding the widgets (`widget_seeder.py`)

At every start, `seed_default_widgets()` compares each bundled widget (from the project's `widgets/` folder, or from the build's data) with the user's widgets folder:

- Never installed before: copied.
- Identical to a version the program installed earlier: replaced by the new version.
- Edited by the user: left alone.
- Installed before but gone: the user deleted it, so it stays away, until **Restore** on the General page (`restore_missing=True`) is used. An empty widgets folder counts as a fresh installation.

The hash of what was installed is kept in `%APPDATA%\Imolia Desktop Customizer\default_widgets.json`. Versions before 1.2.1 did not keep it; `widgets/known_versions.json` lists the hashes of the widget versions up to 1.2.1 so those are recognised too. That file does not need to be extended for newer versions.

## Settings (`settings.py`)

`settings.json` lives in `%APPDATA%\Imolia Desktop Customizer\` and holds `active_widgets` and `language`. A `settings.json` from an older version (next to the `.exe` or in the working directory) is copied there once if no new file exists. Each widget's own settings are **not** in this file: they live next to the widget as `<file name>_config.json`.

## Logging (`logger.py`)

Handlers are attached to the logger named `DesktopCustomizer`: a rotating file handler (`%APPDATA%\Imolia Desktop Customizer\logs\app.log`, 2 MB, three backups) and a console handler, both at INFO. `RedactingFormatter` removes secret iCal addresses from every line, and logs written by older versions are cleaned at start. Every module and widget logs through a child logger (`DesktopCustomizer.<Name>`) so its messages end up in the same file.

## The windows (`src/gui/`)

- `SettingsWindow`: one window with the pages Widgets, General and About. A switch takes effect at once: it stores `active_widgets` and calls `Overlay.load_active_widgets()`. A widget that fails to start is switched off again. Names in `active_widgets` without a file are kept. Changing the language rebuilds the window and calls `Overlay.reload_widgets()`.
- `theme.py`: `style_window()` gives a window the style sheet for the light or dark mode of Windows. **Only the program's own windows use it**: the application itself keeps the classic light style, and the bundled widgets bring their own dark panel, so widgets look the same on every PC.
- `SystemTrayIcon`: left-click toggles the overlay, the right-click menu has *Settings…*, *Show or hide widgets* and *Exit*.

High-DPI scaling of Qt is off (`QT_ENABLE_HIGHDPI_SCALING=0`), because saved positions and sizes of widgets are in real pixels. The program's windows scale themselves with `px()`.

## Languages (`i18n.py`)

The English text in the code is the key: `tr('Save')` in the program, with the Dutch texts in `src/locale/nl.py`. A widget is a single file, so it carries its own table: `t = translator(nl={...})`. A text without a translation is shown in English. `tests/test_i18n.py` fails when a translation is missing, unused, or has other placeholders.

## Widgets for PyQt5 (`pyqt5_compat.py`)

The program uses PyQt6 since version 2.0. When a widget imports `PyQt5`, an import hook gives it the matching PyQt6 module, extended with the names that were removed or moved in Qt 6: short enum names (`Qt.AlignCenter`), `exec_()`, `event.globalPos()`, `QDesktopWidget`, `QAction` in `QtWidgets`, and so on. The real PyQt5 is never loaded, even when it is installed, because two versions of Qt in one process crash. New widgets should use PyQt6 directly.

## Packaging (`Imolia Desktop Customizer.spec`)

The build is a PyInstaller one-directory build. `datas` adds `resources`, `src`, `widgets` and `embedded_python` as plain files; `hiddenimports` lists what PyInstaller cannot see because widgets are loaded at run time: `psutil`, `icalendar`, `recurring_ical_events`, `requests`, the Qt modules a widget may use (such as `PyQt6.QtWebEngineWidgets`), and the standard-library modules only widgets use (`imaplib`, `html.parser`, `winsound`). `PyQt5` is excluded on purpose. A widget that needs a module that is not in the build fails with `ModuleNotFoundError` in the `.exe`; the fix is to list the module in `hiddenimports` and rebuild. See [RELEASING.md](RELEASING.md).

`runtime_hook.py` runs inside the build at start-up and sets `IMOLIA_WIDGETS_PATH` and appends the widgets folder to `sys.path`; nothing in the program reads that variable.

The installer (`installer/Imolia Desktop Customizer.iss`, Inno Setup) packs that same folder. It installs per user, in `%LOCALAPPDATA%\Programs`, and asks the user to quit the program when it is running. On an update it first removes the old `_internal` folder; uninstalling leaves the user's widgets and settings alone.

## Rules that keep the desktop responsive

- All widgets and the overlay share one UI thread: never block it. Do network and slow work in a thread and return results with a signal (see the [Widget Development Guide](WIDGET_DEVELOPMENT.md#doing-slow-work-without-freezing-the-desktop)).
- Never block start-up on the network: dependency installs run in a background thread.
- Do not log secrets.
