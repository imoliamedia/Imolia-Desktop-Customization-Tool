# Copyright (C) 2024 Imolia Media
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""
CalculatorWidget

Dependencies:
PyQt6>=6.5
"""

import ast
import json
import logging
import operator
import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QGridLayout, QLineEdit, QPushButton, QSizePolicy, QVBoxLayout

from src.utils.draggable_widget import PanelSettingsDialog, PanelWidget
from src.utils.i18n import translator

WIDGET_NAME = {'en': 'Calculator', 'nl': 'Rekenmachine'}
WIDGET_DESCRIPTION = {'en': 'A simple calculator. You can also type with your keyboard.',
                      'nl': 'Een eenvoudige rekenmachine. Je kunt ook met je toetsenbord typen.'}
WIDGET_ICON = '🧮'

t = translator(nl={
    'Error': 'Fout',
})

logger = logging.getLogger('DesktopCustomizer.CalculatorWidget')

DEFAULT_CONFIG = {
    'panel_text_color': '#ffffff',
    'bg_opacity': 100,
    'size': (260, 360),
    'position': (100, 100),
}
OPERATORS = '+-*/'
_OPERATIONS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
               ast.USub: operator.neg, ast.UAdd: operator.pos}


def _path(filename):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


def calculate(expression):
    """Reken een som uit. Alleen getallen, + - * / en haakjes: er wordt nooit code uitgevoerd."""
    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPERATIONS:
            return _OPERATIONS[type(node.op)](value(node.left), value(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATIONS:
            return _OPERATIONS[type(node.op)](value(node.operand))
        raise ValueError('geen geldige som')

    return value(ast.parse(expression.strip(), mode='eval').body)


def format_result(number):
    """12 in plaats van 12.0, en 0.3 in plaats van 0.30000000000000004."""
    if isinstance(number, float):
        number = float(f'{number:.12g}')
        if number.is_integer() and abs(number) < 1e15:
            number = int(number)
    return str(number)


class CalculatorWidget(PanelWidget):
    def __init__(self):
        super().__init__()
        self._finished = False  # het scherm toont een uitkomst of een fout
        self.initUI()

    def load_config(self):
        config = dict(DEFAULT_CONFIG)
        try:
            with open(_path('calculator_widget_config.json'), encoding='utf-8') as f:
                config.update(json.load(f))
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as e:
            logger.error(f"Kon de instellingen niet lezen: {e}")
        return config

    def save_config(self):
        try:
            with open(_path('calculator_widget_config.json'), 'w', encoding='utf-8') as f:
                json.dump(self.config, f)
        except OSError as e:
            logger.error(f"Kon de instellingen niet opslaan: {e}")

    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 14)
        layout.setSpacing(10)

        self.display = QLineEdit()
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setReadOnly(True)
        self.display.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # toetsen gaan naar de widget zelf
        # Klikken gaan naar de widget: aan het scherm kun je hem dus verslepen.
        self.display.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(self.display)

        grid = QGridLayout()
        grid.setSpacing(6)
        for index, key in enumerate(('C', '(', ')', '/', '7', '8', '9', '*', '4', '5', '6', '-',
                                     '1', '2', '3', '+', '0', '.', '%', '=')):
            button = QPushButton({'*': '×', '/': '÷'}.get(key, key))
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            if key == '=':
                button.setObjectName('accent')
            button.clicked.connect(lambda _, k=key: self.process_input(k))
            grid.addWidget(button, index // 4, index % 4)
        layout.addLayout(grid, 1)

        self.setMinimumSize(200, 260)
        self.resize(*self.config['size'])
        self.move(*self.config['position'])
        self.updateStyle()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def updateStyle(self):
        super().updateStyle()
        self.setStyleSheet(self.styleSheet() + """
            QPushButton { font-size: 16px; padding: 4px; }
            QLineEdit { font-size: 26px; padding: 8px; }
        """)

    def process_input(self, key):
        current = self.display.text()

        if key == 'C':
            self.display.clear()
            self._finished = False
        elif key in '=%':
            if not current:
                return
            try:
                result = calculate(current)
                self.display.setText(format_result(result / 100 if key == '%' else result))
            except (ValueError, SyntaxError, ArithmeticError, RecursionError) as e:
                self.display.setText(t('Error'))
                logger.info(f"Kon de som niet uitrekenen: {e}")
            self._finished = True
        else:
            # Na een uitkomst reken je verder met + - * /; een cijfer begint een nieuwe som.
            if self._finished and (key not in OPERATORS or current == t('Error')):
                current = ''
            self._finished = False
            self.display.setText(current + key)

    def keyPressEvent(self, event):
        key = event.text()
        if key == ',':  # decimaalteken van het numerieke blok op veel toetsenborden
            key = '.'
        if event.key() in (Qt.Key.Key_Enter, Qt.Key.Key_Return) or key == '=':
            self.process_input('=')
        elif event.key() == Qt.Key.Key_Backspace:
            self.display.setText('' if self._finished else self.display.text()[:-1])
            self._finished = False
        elif event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Delete):
            self.process_input('C')
        elif key and key in '0123456789+-*/.()%':
            self.process_input(key)
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        self.activateWindow()
        self.setFocus()
        super().mousePressEvent(event)

    def openSettings(self):
        CalculatorSettingsDialog(self).exec()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.config['size'] = (self.width(), self.height())
        self.save_config()

    def moveEvent(self, event):
        super().moveEvent(event)
        self.config['position'] = (self.x(), self.y())
        self.save_config()


class CalculatorSettingsDialog(PanelSettingsDialog):
    pass


# Important: The class must be named 'Widget' for the loader to recognize it
Widget = CalculatorWidget
