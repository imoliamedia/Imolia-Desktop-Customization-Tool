# Pomodoro Timer Widget

## Description

The Pomodoro Timer Widget is a productivity tool for the Imolia Desktop Customizer. It implements the Pomodoro Technique, a time management method developed by Francesco Cirillo in the late 1980s: work in focused intervals, traditionally 25 minutes, separated by short breaks.

![Pomodoro Timer Widget Screenshot](./screenshots/pomodoro_widget_screenshot.png)

## Features

- Adjustable length of a work block (25 minutes), a short break (5) and a long break (15, after every 4 blocks)
- Work and breaks follow each other automatically until you stop
- **Pause** and **Resume** at any moment
- Counts the blocks you finished today
- A sound when a block or break ends (you can switch it off)
- The time is red while you work, green during a break and blue during a long break
- Adjustable text color and background opacity

## Usage

1. Right-click the tray icon of the Imolia Desktop Customizer, choose **Settings…** and switch the widget on.
2. Click **Start** to begin a work block.
3. **Pause** stops the clock for a moment, **Stop** ends the block; the next **Start** begins a new one.

## Configuration

Click the gear button of the widget in the settings window to change the durations, the sound, the text color and the background opacity.

The settings are stored in `pomodoro_timer_config.json` next to the widget file in your widgets folder (`Documents\Imolia Desktop Customizer Widgets`). Delete that file to reset the widget.

## Troubleshooting

If the widget does not appear or does not work correctly:

1. Check that the widget is switched on in the settings window.
2. Left-click the tray icon: it shows/hides the whole overlay.
3. Restart the Imolia Desktop Customizer.
4. Look for error messages in `%APPDATA%\Imolia Desktop Customizer\logs\app.log`.

See also the [Troubleshooting guide](../../docs/TROUBLESHOOTING.md).

## Contributing

If you'd like to contribute to this widget, please follow the [contribution guidelines](../../CONTRIBUTING.md).

## License

This widget is released under the GNU General Public License v3.0, in line with the project's license.

## Support

For support, please open an issue in the [GitHub repository](https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/issues).
