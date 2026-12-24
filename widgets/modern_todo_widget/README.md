# To-Do List Widget

The to-do list widget is a sleek, user-friendly task list for your desktop.

![To-Do List Widget Screenshot](./screenshots/modern_todo_widget_screenshot.png)

## Features

- Add, edit and remove tasks
- Tick finished tasks
- Drag tasks to change their order
- Your tasks are saved between sessions
- Shows how many tasks are still open
- Adjustable text color and background opacity
- Resizable widget

## Usage Tips

- Type a task in the input field and click **Add**
- Tick the box of a task when it is done
- Double-click a task to change its text
- Select a task and click **Remove** to delete it, or click **Remove finished** to delete everything that is ticked
- Drag the widget by its title or an edge to move it around your desktop
- Drag the two small diagonal lines in the bottom-right corner to resize it

## Configuration

1. Right-click the tray icon of the Imolia Desktop Customizer and choose **Settings…**.
2. Switch the widget on.
3. Click its gear button. You can change:
   - Text color
   - Background opacity

## Where your data is stored

Both files are in your widgets folder (`Documents\Imolia Desktop Customizer Widgets`), next to the widget:

- `modern_todo_widget_tasks.json` - your tasks
- `modern_todo_widget_config.json` - colors, size and position

Delete `modern_todo_widget_tasks.json` to empty the list.

## Troubleshooting

If the widget is not displaying correctly:

1. Check that the widget is switched on in the settings window.
2. Left-click the tray icon: it shows/hides the whole overlay.
3. Restart the application.
4. Look for error messages in `%APPDATA%\Imolia Desktop Customizer\logs\app.log`.

See also the [Troubleshooting guide](../../docs/TROUBLESHOOTING.md). For further assistance, please open an issue on our [GitHub repository](https://github.com/imoliamedia/Imolia-Desktop-Customization-Tool/issues).
