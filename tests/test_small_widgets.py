"""Rekenmachine, takenlijst, Pomodoro, notities, klok en webdashboard."""
import glob
import importlib.util
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtGui import QImage, QKeyEvent
from PyQt6.QtWidgets import QApplication, QLabel, QWidget

from src.utils import widget_loader

_app = QApplication.instance() or QApplication([])
WIDGETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'widgets')


class WidgetCase(unittest.TestCase):
    """Laadt een kopie van het widgetbestand uit een tijdelijke map: daar komen ook zijn instellingen."""
    path = ''

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        target = os.path.join(self.folder, os.path.basename(self.path))
        shutil.copyfile(os.path.join(WIDGETS, self.path), target)
        spec = importlib.util.spec_from_file_location('widget_under_test', target)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.module.HAS_WEBENGINE = False  # de tests hebben geen echte browser nodig
        self.widget = self.open()

    def open(self):
        widget = self.module.Widget()
        self.addCleanup(widget.deleteLater)
        self.addCleanup(widget.close)
        return widget

    def write(self, name, data):
        with open(os.path.join(self.folder, name), 'w', encoding='utf-8') as f:
            json.dump(data, f)

    def read(self, name):
        with open(os.path.join(self.folder, name), encoding='utf-8') as f:
            return json.load(f)


class TestCalculator(WidgetCase):
    path = 'calculator/calculator.py'

    def press(self, keys):
        for key in keys:
            self.widget.process_input(key)
        return self.widget.display.text()

    def test_sums(self):
        for keys, expected in (('2+3*4=', '14'), ('(2+3)*4=', '20'), ('10/4=', '2.5'), ('.1+.2=', '0.3'),
                               ('6/2=', '3'), ('-5+2=', '-3'), ('50%', '0.5'), ('2*(3+4)*5=', '70')):
            with self.subTest(keys):
                self.assertEqual(self.press('C' + keys), expected)

    def test_a_digit_after_a_result_starts_a_new_sum(self):
        self.assertEqual(self.press('2+3=7'), '7')
        self.assertEqual(self.press('C2+3=+7='), '12')

    def test_errors_are_shown_and_can_be_typed_over(self):
        self.assertEqual(self.press('5/0='), 'Error')
        self.assertEqual(self.press('8'), '8')
        self.assertEqual(self.press('C2+='), 'Error')
        self.assertEqual(self.press('*'), '*')

    def test_never_runs_code(self):
        for text in ('__import__("os")', 'abs(1)', '2**9**9', '"a"*3', 'True+1'):
            with self.subTest(text), self.assertRaises(ValueError):
                self.module.calculate(text)

    def test_keyboard(self):
        def key(code, text=''):
            self.widget.keyPressEvent(QKeyEvent(QEvent.Type.KeyPress, code, Qt.KeyboardModifier.NoModifier, text))
        key(Qt.Key.Key_1, '1')
        key(Qt.Key.Key_Comma, ',')
        key(Qt.Key.Key_5, '5')
        key(Qt.Key.Key_Shift)  # een toets zonder tekst mag niets doen
        self.assertEqual(self.widget.display.text(), '1.5')
        key(Qt.Key.Key_Backspace)
        key(Qt.Key.Key_Return, '\r')
        self.assertEqual(self.widget.display.text(), '1')

    def test_cancelling_the_settings_changes_nothing(self):
        dialog = self.module.CalculatorSettingsDialog(self.widget)
        dialog.text_color_button.set_color('#123456')
        dialog.reject()
        self.assertNotEqual(self.widget.config['panel_text_color'], '#123456')
        dialog.save_settings()
        self.assertEqual(self.widget.config['panel_text_color'], '#123456')
        dialog.deleteLater()


class TestTodo(WidgetCase):
    path = 'modern_todo_widget/modern_todo_widget.py'
    tasks_file = 'modern_todo_widget_tasks.json'

    def add(self, *texts):
        for text in texts:
            self.widget.input_field.setText(text)
            self.widget.add_task()

    def test_reads_the_tasks_of_older_versions(self):
        self.write(self.tasks_file, [{'text': 'Kaas keren', 'completed': True}, {'text': 'Brood', 'completed': False}])
        widget = self.open()
        self.assertEqual([widget.task_list.item(i).text() for i in range(2)], ['Kaas keren', 'Brood'])
        self.assertEqual(widget.task_list.item(0).checkState(), Qt.CheckState.Checked)

    def test_changing_the_text_is_saved(self):
        self.add('Melk')
        self.widget.task_list.item(0).setText('Volle melk')
        self.assertEqual(self.read(self.tasks_file), [{'text': 'Volle melk', 'completed': False}])

    def test_ticking_is_saved(self):
        self.add('Melk')
        self.widget.task_list.item(0).setCheckState(Qt.CheckState.Checked)
        self.assertTrue(self.read(self.tasks_file)[0]['completed'])
        self.assertTrue(self.widget.task_list.item(0).font().strikeOut())

    def test_removing(self):
        self.add('a', 'b', 'c', '   ')
        self.assertEqual(self.widget.task_list.count(), 3)
        self.widget.task_list.item(1).setCheckState(Qt.CheckState.Checked)
        self.widget.remove_finished()
        self.widget.task_list.setCurrentRow(0)
        self.widget.remove_task()
        self.assertEqual([task['text'] for task in self.read(self.tasks_file)], ['c'])


class TestPomodoro(WidgetCase):
    path = 'Pomodoro Productivity Timer Widget/Pomodoro Productivity Timer.py'

    def setUp(self):
        super().setUp()
        self.now = 1000.0
        patcher = mock.patch.object(self.module.time, 'monotonic', lambda: self.now)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.widget.config['sound'] = False

    def pass_minutes(self, minutes):
        self.now += minutes * 60
        self.widget.update_timer()

    def test_a_block_is_followed_by_a_break(self):
        self.widget.start_or_pause()
        self.pass_minutes(24)
        self.assertEqual(self.widget.timer_label.text(), '01:00')
        self.pass_minutes(1)
        self.assertEqual((self.widget.phase, self.widget.timer_label.text()), ('Break', '05:00'))
        self.pass_minutes(5)
        self.assertEqual(self.widget.phase, 'Work')

    def test_long_break_after_four_blocks(self):
        self.widget.start_or_pause()
        phases = []
        for _ in range(4):
            self.pass_minutes(25)
            phases.append(self.widget.phase)
            self.pass_minutes(15)
        self.assertEqual(phases, ['Break', 'Break', 'Break', 'Long break'])

    def test_pausing_stops_the_clock(self):
        self.widget.start_or_pause()
        self.pass_minutes(10)
        self.widget.start_or_pause()
        self.pass_minutes(60)
        self.assertEqual(self.widget.timer_label.text(), '15:00')
        self.widget.start_or_pause()
        self.pass_minutes(5)
        self.assertEqual(self.widget.timer_label.text(), '10:00')

    def test_stopping_shows_a_full_block_again(self):
        self.widget.start_or_pause()
        self.pass_minutes(10)
        self.widget.stop_timer()
        self.assertEqual(self.widget.timer_label.text(), '25:00')
        self.assertFalse(self.widget.stop_button.isEnabled())


class TestQuickNotes(WidgetCase):
    path = 'Quick Notes Widget/Quick Notes.py'

    def test_text_is_kept(self):
        self.widget.notes_edit.setPlainText('Bestel stremsel ✓')
        self.widget.flush_config()
        self.assertEqual(self.open().notes_edit.toPlainText(), 'Bestel stremsel ✓')


class TestClock(WidgetCase):
    path = 'clock_widget/clock_widget.py'

    def test_settings_keep_the_stored_style_names(self):
        self.widget.config['font_style'] = 'Bold Italic'
        dialog = self.module.ClockSettingsDialog(self.widget)
        self.assertEqual(dialog.get_config()['font_style'], 'Bold Italic')
        dialog.deleteLater()

    def test_the_background_is_always_transparent(self):
        for config in ({}, {'bg_opacity': 100}):  # 2.0.0 bewaarde soms een dekking
            self.widget.updateConfig(config)
            image = QImage(self.widget.size(), QImage.Format.Format_ARGB32)
            image.fill(0)
            self.widget.render(image, flags=QWidget.RenderFlag.DrawChildren)
            middle = image.height() // 2
            for x, y in ((2, middle), (image.width() // 2, 1), (image.width() - 3, middle)):
                self.assertEqual(image.pixelColor(x, y).alpha(), 0, (config, x, y))


class TestWebDashboard(WidgetCase):
    path = 'ESP32 Web Dashboard Widget/esp32_web_dashboard.py'

    def setUp(self):
        super().setUp()
        self.widget.load_current_system = lambda: None  # geen netwerkverkeer in de tests
        self.widget.updateConfig({'systems': [{'name': n, 'ip': f'192.0.2.{i}'} for i, n in enumerate('abc')],
                                  'current_system': 1})
        self.dialog = self.module.ESP32WebDashboardSettingsDialog(self.widget)
        self.addCleanup(self.dialog.deleteLater)

    def test_the_chosen_device_stays_chosen(self):
        self.assertEqual(self.widget.config['current_system'], 1)
        self.assertEqual(self.widget.system_selector.currentIndex(), 1)

    def test_typing_changes_the_device_without_an_extra_button(self):
        self.dialog.system_name.textEdited.emit('printer')
        self.assertEqual(self.dialog.get_config()['systems'][1]['name'], 'printer')
        self.assertEqual(self.widget.systems[1]['name'], 'b')  # nog niet bewaard

    def test_removing_another_device_keeps_the_shown_one(self):
        self.dialog.systems_list.setCurrentIndex(0)
        self.dialog.delete_system()
        config = self.dialog.get_config()
        self.assertEqual(config['systems'][config['current_system']]['name'], 'b')

    def test_removing_everything(self):
        for _ in range(4):
            self.dialog.delete_system()
        config = self.dialog.get_config()
        self.assertEqual((config['systems'], config['current_system']), ([], 0))


class TestSharedLook(unittest.TestCase):
    def test_every_bundled_widget_draws_the_shared_panel(self):
        for path in glob.glob(os.path.join(WIDGETS, '*', '*.py')):
            if os.path.basename(path) == 'clock_widget.py':
                continue  # altijd doorzichtig
            with self.subTest(os.path.basename(path)), open(path, encoding='utf-8') as f:
                source = f.read()
                self.assertTrue('(PanelWidget)' in source or 'draw_panel(' in source)

    def test_colors_of_older_versions_do_not_break_the_look(self):
        """Oude kleuren blijven in het bestand staan (voor wie teruggaat), maar tellen niet meer."""
        case = TestQuickNotes('test_text_is_kept')
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.write('quick_notes_widget_config.json', {'color': '#aa0000', 'bg_color': '#FFFFA5', 'content': 'x'})
        widget = case.open()
        self.assertEqual(widget.text_color(), '#ffffff')
        self.assertEqual((widget.config['bg_color'], widget.notes_edit.toPlainText()), ('#FFFFA5', 'x'))


class TestExampleWidget(WidgetCase):
    """Het voorbeeldbestand bij de Nederlandse handleiding."""
    path = '../docs/examples/voorbeeld_widget.py'

    def test_the_program_recognises_it(self):
        path = os.path.join(self.folder, 'voorbeeld_widget.py')
        self.assertTrue(widget_loader.is_valid_widget_file(path))
        self.assertEqual(widget_loader.parse_dependencies(path), ['PyQt6>=6.5'])
        self.assertEqual(widget_loader.parse_metadata(path)['WIDGET_NAME'], 'Mijn widget')

    def test_counter_and_settings_are_kept(self):
        self.widget.add_one()
        dialog = self.module.MijnWidgetSettings(self.widget)
        self.addCleanup(dialog.deleteLater)
        dialog.name_input.setText('Alex')
        dialog.save_settings()
        self.widget.flush_config()
        self.assertEqual(self.read('voorbeeld_widget_config.json')['count'], 1)
        again = self.open()
        self.assertEqual((again.title.text(), again.counter.text()), ('Hallo, Alex!', 'Teller: 1'))

    def test_a_damaged_config_file_does_no_harm(self):
        with open(os.path.join(self.folder, 'voorbeeld_widget_config.json'), 'w') as f:
            f.write('{')
        self.assertEqual(self.open().config['count'], 0)

    def test_first_widget_of_the_guide_works(self):
        guide = os.path.join(os.path.dirname(WIDGETS), 'docs', 'WIDGET_DEVELOPMENT.nl.md')
        with open(guide, encoding='utf-8') as f:
            code = f.read().split('```python\n')[1].split('```')[0]
        names = {}
        exec(compile(code, 'mijn_widget.py', 'exec'), names)
        widget = names['Widget']()
        self.addCleanup(widget.deleteLater)
        self.assertEqual(widget.findChild(QLabel).text(), 'Hallo!')


if __name__ == '__main__':
    unittest.main()
