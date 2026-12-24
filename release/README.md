# Imolia Desktop Customizer 2.0.1

Small, always-visible widgets on your Windows desktop: a clock, system graphs, your inbox, a to-do list, and more. You can also write your own. Open source (GPL v3) by Imolia Media.

## Start

1. **Used the installer?** Start the program from the Start menu.
   **Used the zip?** Keep all files and folders together, in one folder anywhere you like (for example `C:\Imolia Desktop Customizer`), and double-click **Imolia Desktop Customizer.exe**.
2. Nothing else needs to be installed. No window opens, the program lives in the system tray (the icon may be hidden behind the `^` arrow next to the clock).
3. **Right-click** the tray icon, choose **Settings…** and switch on the widgets you want. They appear on your desktop right away.

**Left-click** the tray icon to show or hide all widgets; **Exit** in its right-click menu quits the program.

## Good to know

- **Nine widgets are included:** Clock, Calculator, To-do list, Pomodoro timer, Quick notes, System overview, Google Calendar, Gmail inbox and Web dashboard.
- **English and Dutch.** The program follows the language of Windows; change it under Settings > General.
- **Your data stays on your PC**, outside this folder: widgets and their settings in `Documents\Imolia Desktop Customizer Widgets`, the log and installed packages in `%APPDATA%\Imolia Desktop Customizer`. The program itself sends nothing anywhere; widgets only contact the services you set up (Gmail, your calendar, devices on your network).
- **Updating from an older version:** quit the program, then run the new installer or replace this folder with the one from the new zip. Your settings are kept and the included widgets are updated automatically; only a widget file you edited yourself is left alone. Details: the User Guide, section "Updating".
- **Uninstalling:** quit the program and uninstall it under Windows Settings > Apps, or delete this folder if you used the zip. To remove your data as well, delete `Documents\Imolia Desktop Customizer Widgets` and `%APPDATA%\Imolia Desktop Customizer`.
- **Starting with Windows:** the installer can do this for you. With the zip: press `Win + R`, type `shell:startup`, and put a shortcut to the `.exe` in the folder that opens.

## Help

- User Guide: <https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/blob/main/docs/USER_GUIDE.md>
- Something not working? <https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/blob/main/docs/TROUBLESHOOTING.md> (the log file is `%APPDATA%\Imolia Desktop Customizer\logs\app.log`)
- Questions and bug reports: <https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/issues> - or info@imoliamedia.be
- Source code, changelog and widget development guide: <https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool>

## License

GNU General Public License v3.0, see the `LICENSE` file. Python and the libraries inside this download are covered by their own licenses.
