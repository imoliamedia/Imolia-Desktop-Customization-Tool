# Quick Notes Widget

## Description

The Quick Notes Widget keeps a note on your desktop: jot down and read notes without opening a separate application.

![Quick Notes Widget Screenshot](./screenshots/quick_notes_widget_screenshot.png)

## Features

- Draggable and resizable widget
- Real-time text editing
- Automatic saving: every change you type is saved
- Customizable appearance (font, font size, text color and background opacity)
- Your note and the widget's settings are kept between sessions

## Usage

1. Right-click the tray icon of the Imolia Desktop Customizer, choose **Settings…** and switch the widget on.
2. Click in the widget and start typing.
3. Drag the title at the top to move the note.
4. Drag the two small diagonal lines in the bottom-right corner to resize it.

## Customization

1. Click the gear button of the widget.
2. In the dialog you can:
   - Choose a different font and font size
   - Change the text color
   - Change the background opacity
3. Click **Save**.

## Configuration and your data

Everything is stored in one JSON file, `quick_notes_widget_config.json`, next to the widget file in your widgets folder (`Documents\Imolia Desktop Customizer Widgets`). It contains:

- Text color and background opacity
- Font family and size
- Widget size and position
- **The text of your note**

Use the settings dialog to change settings rather than editing the file by hand. The note is stored as plain text, so do not keep secrets in it.

## Troubleshooting

If you encounter any issues:

1. Check that the widget is switched on in the settings window.
2. Left-click the tray icon: it shows/hides the whole overlay.
3. Look for error messages in `%APPDATA%\Imolia Desktop Customizer\logs\app.log`.
4. As a last resort, delete `quick_notes_widget_config.json` to reset the widget - **this also deletes your note**.

See also the [Troubleshooting guide](../../docs/TROUBLESHOOTING.md).

## Contributing

Feel free to fork this widget and make your own modifications. If you develop improvements that you think would benefit other users, consider submitting a pull request, see the [contribution guidelines](../../CONTRIBUTING.md).

## License

This widget is released under the GNU General Public License v3.0, in line with the project's license.

## Support

For support, please open an issue on our [GitHub repository](https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/issues).
