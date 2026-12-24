import os
import tempfile
import unittest
from unittest import mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PyQt6.QtWidgets import QApplication, QLabel, QPushButton, QWidget

from src.gui import theme
from src.gui.settings_window import SettingsWindow
from src.utils import i18n
from src.utils.settings import Settings
from src.utils.widget_loader import WidgetManager

_app = QApplication.instance() or QApplication([])

WIDGET = '''
WIDGET_NAME = {'en': 'Test one', 'nl': 'Test een'}
WIDGET_DESCRIPTION = {'en': 'An example', 'nl': 'Een voorbeeld'}
Widget = object
'''


class FakeOverlay:
    def __init__(self, folder, settings):
        self.settings = settings
        with mock.patch.dict(os.environ, {'APPDATA': os.path.join(folder, 'appdata')}):
            self.widget_manager = WidgetManager(os.path.join(folder, 'widgets'))
        self.widgets = {}
        self.broken = set()
        self.reloads = 0

    def load_active_widgets(self):
        self.widgets = {name: QWidget() for name in self.settings.get('active_widgets', []) if name not in self.broken}

    def reload_widgets(self):
        self.reloads += 1


class TestSettingsWindow(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        os.makedirs(os.path.join(folder.name, 'widgets'))
        os.makedirs(os.path.join(folder.name, 'appdata', 'Imolia Desktop Customizer'))
        for name, text in (('one', WIDGET), ('my_own_ABC', 'class Widget:\n    pass\n'), ('geen_widget', 'x = 1\n')):
            with open(os.path.join(folder.name, 'widgets', name + '.py'), 'w') as f:
                f.write(text)
        self.folder = folder.name
        self.settings = Settings(os.path.join(folder.name, 'settings.json'))
        self.overlay = FakeOverlay(folder.name, self.settings)
        self.window = SettingsWindow(self.settings, self.overlay)
        self.addCleanup(self.window.deleteLater)
        self.addCleanup(self.window.close)
        self.addCleanup(i18n.set_language, 'en')
        i18n.set_language('en')
        self.window.build(0)

    def test_about_page_names_the_maker_with_the_website(self):
        self.window.build(2)
        texts = ' '.join(label.text() for label in self.window.pages.widget(2).findChildren(QLabel))
        self.assertIn('Made by Imolia Media', texts)
        self.assertIn('https://www.imoliamedia.be', texts)

    def test_lists_widgets_with_name_and_description(self):
        self.assertEqual({n: c.title.text() for n, c in self.window.cards.items()},
                         {'one': 'Test one', 'my_own_ABC': 'My Own ABC'})
        self.assertIn('An example', [label.text() for label in self.window.cards['one'].findChildren(QLabel)])

    def test_switch_works_at_once_and_is_saved(self):
        self.window.cards['one'].switch.click()
        self.assertIn('one', self.overlay.widgets)
        self.assertEqual(Settings(self.settings.filename).get('active_widgets'), ['one'])
        self.assertFalse(self.window.cards['one'].settings_button.isHidden())
        self.window.cards['one'].switch.click()
        self.assertEqual(self.settings.get('active_widgets'), [])
        self.assertTrue(self.window.cards['one'].settings_button.isHidden())

    def test_a_widget_that_does_not_start_goes_back_to_off(self):
        self.overlay.broken.add('one')
        self.window.cards['one'].switch.click()
        self.assertFalse(self.window.cards['one'].switch.isChecked())
        self.assertEqual(self.settings.get('active_widgets'), [])

    def test_active_widgets_that_are_missing_now_are_remembered(self):
        self.settings.set('active_widgets', ['op_andere_pc'])
        self.window.cards['one'].switch.click()
        self.assertEqual(self.settings.get('active_widgets'), ['op_andere_pc', 'one'])

    def test_changing_the_language_updates_everything(self):
        heard = []
        self.window.language_changed.connect(lambda: heard.append(i18n.language()))
        self.window.change_language('nl')
        self.assertEqual((heard, self.overlay.reloads, self.settings.get('language')), (['nl'], 1, 'nl'))
        self.assertEqual(self.window.cards['one'].title.text(), 'Test een')
        self.assertEqual(self.window.nav.button(1).text(), 'Algemeen')
        self.assertEqual(self.window.pages.currentIndex(), 1)

    def test_installing_packages_ends_in_a_usable_switch(self):
        with mock.patch.object(self.overlay.widget_manager, 'check_dependencies', return_value=(False, '')):
            self.window.build(0)
        card = self.window.cards['one']
        self.assertTrue(card.switch.isHidden())
        with mock.patch.object(self.overlay.widget_manager, 'install_dependencies') as install:
            card.install_button.click()
        install.assert_called_once_with('one')
        self.assertFalse(card.progress.isHidden())
        self.window.on_install_complete('one', False, 'geen internet')
        self.assertIn('geen internet', card.status.text())
        self.assertTrue(card.install_button.isEnabled())
        self.window.on_install_complete('one', True, '')
        self.assertFalse(card.switch.isHidden())
        self.assertTrue(card.install_button.isHidden())

    def test_copies_of_a_widget_can_be_told_apart(self):
        with open(os.path.join(self.folder, 'widgets', 'printer.py'), 'w') as f:
            f.write(WIDGET)
        self.window.refresh_widgets()
        self.assertEqual({c.title.text() for c in self.window.cards.values()},
                         {'Test one (One)', 'Test one (Printer)', 'My Own ABC'})

    def test_buttons_do_not_steal_the_enter_key(self):
        self.assertFalse(any(button.autoDefault() for button in self.window.findChildren(QPushButton)))


class TestTheme(unittest.TestCase):
    def test_both_themes_have_the_same_colors_and_can_be_built(self):
        self.assertEqual(set(theme.LIGHT), set(theme.DARK))
        for colors in (theme.LIGHT, theme.DARK):
            self.assertEqual(theme.stylesheet(colors).count('{'), theme.stylesheet(colors).count('}'))

    def test_the_images_of_the_theme_exist(self):
        for name in ('chevron-up', 'chevron-down', 'check'):
            self.assertTrue(os.path.isfile(theme.resource_path('ui', name + '.svg')))

    def test_text_is_readable(self):
        def luminance(color):
            parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            parts = [p / 12.92 if p <= 0.03928 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
            return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]
        for c in (theme.LIGHT, theme.DARK):
            for text, background in (('text', 'window'), ('text', 'card'), ('muted', 'card'), ('muted', 'window'),
                                     ('muted', 'sidebar'), ('accent_text', 'accent_soft'), ('accent_text', 'card'),
                                     ('error', 'card')):
                a, b = sorted((luminance(c[text]), luminance(c[background])), reverse=True)
                self.assertGreaterEqual((a + 0.05) / (b + 0.05), 4.5, (text, background))


if __name__ == '__main__':
    unittest.main()
