import json
import os
import tempfile
import unittest
from unittest import mock

from src.utils import widget_seeder
from src.utils.widget_seeder import find_bundled_widgets_dir, seed_default_widgets


class TestFindBundledWidgetsDir(unittest.TestCase):
    def test_finds_the_projects_widgets_folder_when_run_from_source(self):
        source_dir = find_bundled_widgets_dir()
        self.assertIsNotNone(source_dir)
        self.assertTrue(os.path.isdir(source_dir))
        # Een bekende, meegeleverde widget-submap moet erin zitten.
        self.assertIn('clock_widget', os.listdir(source_dir))


class TestSeedDefaultWidgets(unittest.TestCase):
    def setUp(self):
        self.target_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.target_dir.cleanup)

    def test_copies_bundled_widgets_into_empty_target(self):
        seeded = seed_default_widgets(self.target_dir.name)

        self.assertIn('clock_widget', seeded)
        self.assertIn('calculator', seeded)
        self.assertTrue(os.path.exists(os.path.join(self.target_dir.name, 'clock_widget.py')))

    def test_does_not_overwrite_existing_widget_file(self):
        target_path = os.path.join(self.target_dir.name, 'clock_widget.py')
        with open(target_path, 'w') as f:
            f.write("# aangepaste versie van de gebruiker\nWidget = Something\n")

        seed_default_widgets(self.target_dir.name)

        with open(target_path) as f:
            content = f.read()
        self.assertIn('aangepaste versie van de gebruiker', content)

    def test_running_twice_is_idempotent(self):
        first = seed_default_widgets(self.target_dir.name)
        second = seed_default_widgets(self.target_dir.name)

        self.assertTrue(first)
        self.assertEqual(second, [])


class TestUpdatingWidgets(unittest.TestCase):
    """Met een eigen, nagemaakte map met meegeleverde widgets."""
    V1, V2 = 'x = 1\nWidget = Klok\n', 'x = 2\nWidget = Klok\n'

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = os.path.join(folder.name, 'bundled')
        self.target = os.path.join(folder.name, 'user')
        self.state = os.path.join(folder.name, 'state', 'default_widgets.json')
        os.makedirs(os.path.join(self.source, 'klok'))
        os.makedirs(self.target)
        self._write(os.path.join(self.target, 'eigen_widget.py'), 'Widget = Eigen\n')
        self._bundle(self.V1)
        patcher = mock.patch.object(widget_seeder, 'find_bundled_widgets_dir', lambda: self.source)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.user_file = os.path.join(self.target, 'klok.py')

    @staticmethod
    def _write(path, text, newline='\n'):
        with open(path, 'w', encoding='utf-8', newline=newline) as f:
            f.write(text)

    def _bundle(self, text):
        self._write(os.path.join(self.source, 'klok', 'klok.py'), text)

    def _read(self):
        with open(self.user_file, encoding='utf-8') as f:
            return f.read()

    def _seed(self, **kwargs):
        return seed_default_widgets(self.target, self.state, **kwargs)

    def test_an_unchanged_widget_is_updated(self):
        self.assertEqual(self._seed(), ['klok'])
        self._bundle(self.V2)
        self.assertEqual(self._seed(), ['klok'])
        self.assertEqual(self._read(), self.V2)
        self.assertEqual(sorted(os.listdir(self.target)), ['eigen_widget.py', 'klok.py'])

    def test_a_widget_the_user_changed_is_never_overwritten(self):
        self._seed()
        self._write(self.user_file, self.V1 + '# van mij\n')
        self._bundle(self.V2)
        self.assertEqual(self._seed(), [])
        self.assertIn('# van mij', self._read())

    def test_a_deleted_widget_stays_deleted_until_the_user_restores_it(self):
        self._seed()
        os.remove(self.user_file)
        self.assertEqual(self._seed(), [])
        self.assertFalse(os.path.exists(self.user_file))
        self.assertEqual(self._seed(restore_missing=True), ['klok'])

    def test_a_widget_from_before_the_state_file_is_recognised(self):
        self._write(self.user_file, self.V1, newline='\r\n')  # zoals een Windows-download
        known = {'klok.py': [widget_seeder._content_hash(self.user_file)]}
        self._bundle(self.V2)
        self.assertEqual(self._seed(), [])  # onbekende versie: afblijven
        self._write(os.path.join(self.source, 'known_versions.json'), json.dumps(known))
        self.assertEqual(self._seed(), ['klok'])
        self.assertEqual(self._read(), self.V2)

    def test_an_emptied_folder_counts_as_a_fresh_install(self):
        self._seed()
        os.remove(self.user_file)
        os.remove(os.path.join(self.target, 'eigen_widget.py'))
        self.assertEqual(self._seed(), ['klok'])


class TestKnownVersions(unittest.TestCase):
    def test_lists_every_bundled_widget(self):
        source = find_bundled_widgets_dir()
        with open(os.path.join(source, 'known_versions.json'), encoding='utf-8') as f:
            known = json.load(f)
        with tempfile.TemporaryDirectory() as target:
            names = {name + '.py' for name in seed_default_widgets(target)}
        self.assertEqual(names - set(known), set())


if __name__ == "__main__":
    unittest.main()
