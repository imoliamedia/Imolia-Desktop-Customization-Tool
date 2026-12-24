import ast
import glob
import os
import string
import unittest

from src.locale.nl import TEXTS
from src.utils import i18n

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_FILES = [os.path.join(ROOT, 'main.py')] + glob.glob(os.path.join(ROOT, 'src', '**', '*.py'), recursive=True)
WIDGET_FILES = glob.glob(os.path.join(ROOT, 'widgets', '*', '*.py'))


def parse(path):
    with open(path, encoding='utf-8') as f:
        return ast.parse(f.read())


def texts_passed_to(tree, function):
    """Alle letterlijke teksten die aan t(...) of tr(...) worden doorgegeven."""
    return {node.args[0].value for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == function
            and node.args and isinstance(node.args[0], ast.Constant)}


def placeholders(text):
    return {name.split('.')[0] for _, name, _, _ in string.Formatter().parse(text) if name}


class TestTranslationsAreComplete(unittest.TestCase):
    def check_placeholders(self, texts):
        for english, dutch in texts.items():
            self.assertEqual(placeholders(english), placeholders(dutch), english)

    def test_every_text_of_the_app_has_a_dutch_translation(self):
        used = set().union(*(texts_passed_to(parse(path), 'tr') for path in APP_FILES))
        self.assertEqual(used - set(TEXTS), set(), 'ontbreekt in src/locale/nl.py')
        self.assertEqual(set(TEXTS) - used, set(), 'wordt nergens meer gebruikt')
        self.check_placeholders(TEXTS)

    def test_every_widget_is_fully_translated(self):
        self.assertTrue(WIDGET_FILES)
        for path in WIDGET_FILES:
            with self.subTest(widget=os.path.basename(path)):
                tree = parse(path)
                table = next(ast.literal_eval(node.value.keywords[0].value) for node in tree.body
                             if isinstance(node, ast.Assign) and node.targets[0].id == 't')
                self.assertEqual(texts_passed_to(tree, 't') - set(table), set())
                # Ongebruikte vertalingen: ook teksten die via een constante naar t() gaan tellen mee.
                constants = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)]
                self.assertEqual([k for k in table if constants.count(k) < 2 and table[k] != k], [])
                self.check_placeholders(table)

    def test_every_widget_has_a_name_and_description_in_both_languages(self):
        from src.utils.widget_loader import parse_metadata
        for path in WIDGET_FILES:
            with self.subTest(widget=os.path.basename(path)):
                metadata = parse_metadata(path)
                self.assertEqual(set(metadata['WIDGET_NAME']), {'en', 'nl'})
                self.assertEqual(set(metadata['WIDGET_DESCRIPTION']), {'en', 'nl'})
                self.assertTrue(metadata['WIDGET_ICON'])


class TestTranslator(unittest.TestCase):
    def tearDown(self):
        i18n.set_language('en')

    def test_translates_and_fills_in_values(self):
        t = i18n.translator(nl={'Hello {name}': 'Hallo {name}'})
        i18n.set_language('nl')
        self.assertEqual(t('Hello {name}', name='Jan'), 'Hallo Jan')
        i18n.set_language('en')
        self.assertEqual(t('Hello {name}', name='Jan'), 'Hello Jan')

    def test_missing_translation_falls_back_to_english(self):
        i18n.set_language('nl')
        self.assertEqual(i18n.translator(nl={})('Hello'), 'Hello')

    def test_braces_in_a_value_are_left_alone(self):
        self.assertEqual(i18n.translator()('Error: {error}', error='{x}'), 'Error: {x}')

    def test_unknown_choice_uses_the_language_of_windows(self):
        self.assertEqual(i18n.set_language('auto'), i18n.system_language())
        self.assertIn(i18n.set_language('klingon'), i18n.LANGUAGES)

    def test_pick(self):
        i18n.set_language('nl')
        self.assertEqual(i18n.pick({'en': 'Clock', 'nl': 'Klok'}), 'Klok')
        self.assertEqual(i18n.pick({'en': 'Clock'}), 'Clock')
        self.assertEqual(i18n.pick('Mijn klok'), 'Mijn klok')
        self.assertEqual(i18n.pick(None, 'x'), 'x')


if __name__ == '__main__':
    unittest.main()
