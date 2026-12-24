# User Guide for Imolia Desktop Customizer

Imolia Desktop Customizer puts small, always-visible widgets (a clock, system graphs, your inbox, ...) on your Windows desktop.

> The program speaks **English and Dutch**. This guide uses the English names. You choose the language under **Settings > General**.

## Table of contents
1. [Requirements and installation](#1-requirements-and-installation)
2. [First use](#2-first-use)
3. [The tray icon](#3-the-tray-icon)
4. [The overlay](#4-the-overlay)
5. [The settings window](#5-the-settings-window)
6. [Managing widgets](#6-managing-widgets)
7. [Where your data is stored](#7-where-your-data-is-stored)
8. [Starting with Windows](#8-starting-with-windows)
9. [Updating](#9-updating)
10. [Privacy and security](#10-privacy-and-security)
11. [Frequently asked questions](#11-frequently-asked-questions)

Something not working? See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## 1. Requirements and installation

- Windows (developed and tested on Windows 11; Windows 10 should work too).
- Running the downloaded program (`.exe`) needs nothing else. Running from source needs Python 3.10 or newer (the program is tested on 3.10 and 3.12).

**Option A - the installer (recommended):**

1. Go to the [Releases page](https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/releases/latest) and download `Imolia.Desktop.Customizer.Setup.<version>.exe`.
2. Run it. Windows may warn about an unknown publisher, because the program has no paid digital signature. Choose **More info > Run anyway** if you downloaded it from the page above.
3. Choose whether the program should start with Windows, and finish. No administrator rights are needed: the program is installed for you only.

**Option B - the zip, without installing:**

1. Download the `.zip` from the same page.
2. Unzip it and keep all files together in one folder.
3. Run `Imolia Desktop Customizer.exe`.

**Option C - run from source:**

```
git clone https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool.git
cd Imolia-Desktop-Customization-Tool
pip install -r requirements.txt
python main.py
```

## 2. First use

1. Start the program. It runs in the background and shows an icon in the system tray (it may be hidden behind the `^` arrow next to the clock).
2. **Right-click** the icon and choose **Settings**.
3. Switch on the widgets you want. They appear on your desktop immediately; there is nothing to save. A widget that shows an **Install** button first needs extra packages (this needs an internet connection).

Every time the program starts, it checks the widgets that come with it in your widgets folder, `Documents\Imolia Desktop Customizer Widgets`: new ones are added and unchanged ones are updated. A widget file you edited yourself is never overwritten, and a widget you deleted stays deleted (see [Updating](#9-updating)).

## 3. The tray icon

| Action | What happens |
|---|---|
| **Left-click** | Shows or hides the overlay (all your widgets at once). |
| **Right-click** | Opens the menu: **Settings…**, **Show or hide widgets**, **Exit**. |

To quit the program completely, use **Exit**. Closing windows or hiding the overlay does not stop it.

## 4. The overlay

The overlay is a transparent layer that covers your whole desktop; your widgets live on it.

- It spans **all connected monitors**, so you can drag a widget to any screen.
- It sits on the desktop, **behind your normal windows**. Widgets are drawn above the desktop (and above its icons, so an icon under a widget is hidden by it).
- Clicks outside the widgets go straight through to the desktop, the taskbar and your other programs.

## 5. The settings window

![The settings window](images/settings-window.png)

Open it with a right-click on the tray icon, then **Settings…**. It follows the light or dark mode of Windows. On the left you choose a page:

- **Widgets** - every widget in your widgets folder, with a short description. The switch turns it on or off **immediately**. The gear button of an active widget opens its own settings. **Refresh** looks for new widgets in the folder, **Open folder** opens it in Explorer.
- **General**
  - **Language** - English, Dutch, or the language of Windows. The change is visible at once.
  - **Widgets folder** - opens the folder in Explorer.
  - **Bundled widgets** - **Restore** brings back widgets of the program that you deleted.
  - **Log files** - opens the folder with the log, useful when something does not work.
- **About** - who makes the program, the version, and links to new versions, more widgets and the place to report a problem.

## 6. Managing widgets

### Activating and deactivating

Use the switch on the **Widgets** page.

### Using widgets

- Drag a widget anywhere to move it.
- Drag the two small diagonal lines in the bottom-right corner to resize it.
- Some widgets have parts that react to the mouse themselves, such as buttons, a list or a web page. Drag those widgets by an empty edge or by their title.
- Positions and sizes are remembered. They are also kept on screen: a position saved on a larger or other monitor is pulled back into view at the next start.
- What each widget does is described in its own README, see the [list of bundled widgets](../widgets/README.md#bundled-widgets).

### Configuring a widget

1. Click the gear button of the widget (it is there when the widget is switched on).
2. Change what you want and click **Save**. With **Cancel** nothing changes.

All bundled widgets share one look. For each widget you can choose the **text color** and the **background opacity** (lower lets more of your desktop show through). The clock is the exception: it is always transparent and shows only the digits.

### Adding your own widgets

1. Click **Open folder**.
2. Put the widget's single `.py` file **directly in that folder** (not in a subfolder - subfolders are not scanned).
3. Click **Refresh**. The widget appears in the list.

A widget file is recognised by the line `Widget = <ClassName>`. To write one, see the [Widget Development Guide](WIDGET_DEVELOPMENT.md).

You can run the same widget several times by copying its file under another name; each copy gets its own configuration (the [web dashboard README](../widgets/ESP32%20Web%20Dashboard%20Widget/README.md) explains this). The list shows the file name between brackets, so you can tell the copies apart.

### Removing a widget

Switch it off, then delete its `.py` file from the widgets folder. Its settings are kept in `<filename>_config.json` next to it; delete that file too if you want to start fresh. To get deleted widgets of the program back, use **Restore** on the **General** page.

## 7. Where your data is stored

| What | Where |
|---|---|
| Which widgets are active, and the language | `%APPDATA%\Imolia Desktop Customizer\settings.json` |
| Log file | `%APPDATA%\Imolia Desktop Customizer\logs\app.log` (the log rotates: `app.log` plus up to three older files of 2 MB each) |
| Installed widget dependencies | `%APPDATA%\Imolia Desktop Customizer\packages` (plus `pip_cache` and `packages_status.json` next to it) |
| The widgets themselves | `Documents\Imolia Desktop Customizer Widgets` |
| Each widget's settings | In the same folder, next to the widget: `<widget filename>_config.json` (some widgets keep extra data, such as the to-do list in `modern_todo_widget_tasks.json`) |

The program does not store anything in the folder it is installed in. Paste `%APPDATA%\Imolia Desktop Customizer` into the Explorer address bar to open the first folder.

## 8. Starting with Windows

The installer can make the program start with Windows. If you use the zip, do it yourself: press `Win + R`, type `shell:startup`, press Enter, and put a shortcut to `Imolia Desktop Customizer.exe` in the folder that opens.

## 9. Updating

1. Close the program with **Exit** in the tray menu.
2. Run the new installer, or replace the program folder with the one from the new zip (your widgets, settings and logs are stored elsewhere and are kept).
3. Start the program. The widgets that come with it are updated automatically and keep their settings. **A widget file you edited yourself is left alone**: to get the new version of it, move your file out of the widgets folder and use **Settings > General > Bundled widgets > Restore**. 

**From the zip to the installer:** delete the old program folder and your old shortcuts to it, such as the one that starts the program with Windows. Otherwise two copies try to start.

**From 1.x to 2.0:** the widgets *System Monitor* and *LLM Chat* no longer come with the program. If you have them, they stay in your widgets folder and keep working (LLM Chat needs the package `openai`, which you can install with the **Install** button). Delete their files if you do not use them. Widgets you wrote yourself for PyQt5 keep working too.

The bundled widgets have one shared look in 2.0. Colors you had chosen for the calculator, to-do list, Pomodoro timer, notes and calendar are no longer used; your notes, tasks and calendars (with the color of each calendar) are kept. The clock keeps its color and font, and stays transparent. A copy you made of a widget under another name keeps its old look; to renew it, copy the new file over it.

When you update from 1.2.0 or older, bundled widgets you had deleted come back once; delete them again and they stay away.

## 10. Privacy and security

The program itself does not collect or send any data. Its only internet use is installing widget dependencies from PyPI and opening links you click.

**Widgets can use the internet, because that is their job** - only enable what you need:

| Widget | Contacts |
|---|---|
| Gmail Inbox | `imap.gmail.com` (your mail, read directly; nothing goes anywhere else) |
| Google Calendar | the iCal URLs you enter |
| Web dashboard | the devices on your own network that you add |
| System Overview | nothing (it only reads your own PC, using `nvidia-smi` for the GPU) |

**Secrets:** the Gmail app passwords are stored **encrypted with Windows DPAPI**, which ties them to your Windows user on this PC (a copied config file does not work elsewhere). Other settings, **including the secret iCal addresses of your calendars**, are stored as plain text in the `_config.json` files. Treat those addresses like passwords and do not share your widgets folder.

## 11. Frequently asked questions

**How do I exit completely?** Right-click the tray icon, then **Exit**.

**Can I use several monitors?** Yes, the overlay covers all of them.

**A widget disappeared / is off-screen.** Positions are pulled back into view at start. If it still does not show, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

**How do I reset a widget?** Close the program, delete that widget's `<filename>_config.json` in the widgets folder, and start again.

**How do I remove the program?** Quit it, then uninstall it under Windows **Settings > Apps** (or delete the folder if you used the zip). Your widgets, notes and settings are kept. To remove those as well, delete `Documents\Imolia Desktop Customizer Widgets` and `%APPDATA%\Imolia Desktop Customizer`.

**How do I make my own widget?** See the [Widget Development Guide](WIDGET_DEVELOPMENT.md).

For further help, open an issue on [GitHub](https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/issues) and attach the end of `app.log`.
