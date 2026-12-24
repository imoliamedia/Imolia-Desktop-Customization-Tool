import os
import tempfile
import unittest
from unittest import mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PyQt6 import sip
from PyQt6.QtCore import QEvent
from PyQt6.QtWidgets import QApplication, QWidget

import main
from src.utils.widget_loader import WidgetManager

_app = QApplication.instance() or QApplication([])


class TestSingleInstance(unittest.TestCase):
    def test_a_second_copy_may_not_start_until_the_first_has_stopped(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'app.lock')
            first, first_ok = main.acquire_instance_lock(path)
            second, second_ok = main.acquire_instance_lock(path)
            self.assertTrue(first_ok)
            self.assertFalse(second_ok)
            first.unlock()
            third, third_ok = main.acquire_instance_lock(path)
            self.assertTrue(third_ok)
            third.unlock()

    def test_a_lock_that_cannot_be_created_does_not_block_the_program(self):
        with tempfile.TemporaryDirectory() as folder:
            _, may_start = main.acquire_instance_lock(os.path.join(folder, 'bestaat', 'niet', 'app.lock'))
        self.assertTrue(may_start)


class TestDeactivatingAWidget(unittest.TestCase):
    def test_the_widget_is_really_destroyed(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, {'APPDATA': folder}):
            manager = WidgetManager(os.path.join(folder, 'widgets'))
            overlay = QWidget()
            widget = QWidget(overlay)
            manager.active_widgets['test'] = widget
            manager.deactivate_widget('test')
            _app.sendPostedEvents(widget, QEvent.Type.DeferredDelete)
            self.assertTrue(sip.isdeleted(widget))
            self.assertNotIn('test', manager.active_widgets)


if __name__ == '__main__':
    unittest.main()
