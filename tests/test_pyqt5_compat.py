import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# In een apart proces: de aanvullingen op PyQt6 zouden anders fouten in de eigen code
# (een vergeten korte enum-naam) in de andere tests kunnen verbergen.
OLD_STYLE = r'''
import sys
from src.utils import pyqt5_compat
pyqt5_compat.install()
from PyQt5 import QtCore
from PyQt5.QtCore import Qt, QEvent, QPoint, QPointF, QTimer, pyqtSignal, pyqtSlot
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QMouseEvent, QPainter
from PyQt5.QtWidgets import (QAction, QMenu, QApplication, QCheckBox, QDesktopWidget, QDialog, QFrame, QLabel,
                             QMessageBox, QSizePolicy, QTextBrowser, QVBoxLayout)
app = QApplication([])
label = QLabel('x')
label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
label.setFrameStyle(QFrame.Box | QFrame.Plain)
label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
assert QTextBrowser.NoFrame == QFrame.Shape.NoFrame
event = QMouseEvent(QEvent.MouseButtonPress, QPointF(3, 4), QPointF(30, 40), Qt.LeftButton, Qt.LeftButton,
                    Qt.NoModifier)
assert event.globalPos() == QPoint(30, 40) and (event.x(), event.y()) == (3, 4)
assert event.button() == Qt.LeftButton
assert QDesktopWidget().screenGeometry().width() > 0 and QDesktopWidget().screenCount() >= 1
assert QFontMetrics(QFont('Arial')).width('abc') > 0
states = []
check = QCheckBox()
check.stateChanged.connect(lambda s: states.append((s == Qt.Checked, s == Qt.Unchecked)))
check.setChecked(True); check.setChecked(False)
assert states == [(True, False), (False, True)], states
dialog = QDialog()
QTimer.singleShot(0, dialog.accept)
assert dialog.exec_() == QDialog.Accepted
menu = QMenu()
menu.addAction(QAction('tekst', menu))
QTimer.singleShot(50, menu.close)
menu.exec_(QPoint(5, 5))
QTimer.singleShot(10, app.quit)
assert app.exec_() == 0
assert 'PyQt5' not in getattr(QtCore, '__file__', '')
try:
    import PyQt5.QtBestaatNiet
except ImportError:
    pass
else:
    raise AssertionError('onbekende module moet een ImportError geven')
print('ok')
'''


class TestOldWidgetsKeepWorking(unittest.TestCase):
    def test_code_for_pyqt5_runs_on_pyqt6(self):
        env = dict(os.environ, QT_QPA_PLATFORM='offscreen', PYTHONPATH=ROOT)
        result = subprocess.run([sys.executable, '-c', OLD_STYLE], cwd=ROOT, env=env,
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.stdout.strip(), 'ok', result.stderr)


if __name__ == '__main__':
    unittest.main()
