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

"""Laat widgets die voor PyQt5 geschreven zijn werken op PyQt6.

De app draait sinds versie 2.0 op PyQt6. Widgets van gebruikers importeren vaak nog
PyQt5. Zodra zo'n widget dat doet, geeft deze module de overeenkomstige PyQt6-module
terug, aangevuld met de namen die in PyQt6 verdwenen of verhuisd zijn:

- korte enum-namen (Qt.AlignCenter in plaats van Qt.AlignmentFlag.AlignCenter);
- exec_(), event.globalPos(), event.x() enzovoort;
- klassen die naar een andere module verhuisd zijn (QAction, QWebEnginePage, ...);
- QDesktopWidget.

Het zijn alleen toevoegingen: code die al voor PyQt6 geschreven is merkt er niets van.
De echte PyQt5 wordt nooit geladen: twee versies van Qt in één programma crasht.
"""

import enum
import importlib
import importlib.abc
import importlib.machinery
import logging
import sys

logger = logging.getLogger('DesktopCustomizer.PyQt5Compat')

# PyQt5-module -> PyQt6-modules waar de inhoud nu staat (de eerste heeft voorrang).
_MODULES = {
    'QtCore': ('QtCore',),
    'QtGui': ('QtGui',),
    'QtWidgets': ('QtWidgets',),
    'QtNetwork': ('QtNetwork',),
    'QtPrintSupport': ('QtPrintSupport',),
    'QtSvg': ('QtSvg', 'QtSvgWidgets'),
    'QtMultimedia': ('QtMultimedia',),
    'QtWebChannel': ('QtWebChannel',),
    'QtWebEngineCore': ('QtWebEngineCore',),
    'QtWebEngineWidgets': ('QtWebEngineWidgets', 'QtWebEngineCore'),
    'sip': ('sip',),
}
# Klassen die in PyQt5 in QtWidgets zaten en in PyQt6 in QtGui.
_MOVED_TO_GUI = ('QAction', 'QActionGroup', 'QShortcut', 'QUndoCommand', 'QUndoGroup', 'QUndoStack',
                 'QFileSystemModel')

_patched_classes = set()


def _add(cls, name, value):
    """Voeg een oude naam toe, maar vervang nooit iets dat al bestaat."""
    if not hasattr(cls, name):
        setattr(cls, name, value)


def _add_exec(*classes):
    # Via een gewone functie: cls.exec zelf wordt niet aan het object gekoppeld.
    for cls in classes:
        _add(cls, 'exec_', lambda self, *args: self.exec(*args))


def _expose_enums(module):
    """Maak alle enum-waarden ook rechtstreeks op hun klasse beschikbaar, zoals in PyQt5."""
    for cls in list(vars(module).values()):
        if not isinstance(cls, type) or cls in _patched_classes or issubclass(cls, enum.Enum):
            continue
        _patched_classes.add(cls)
        for member in list(vars(cls).values()):
            if isinstance(member, type) and issubclass(member, enum.Enum):
                for name, value in member.__members__.items():
                    try:
                        _add(cls, name, value)
                    except (AttributeError, TypeError):
                        break  # klasse laat zich niet aanvullen


def _patch_core(core):
    # stateChanged geeft een getal door; PyQt5-code vergelijkt dat met Qt.Checked.
    state = core.Qt.CheckState
    state.__eq__ = lambda a, b: a.value == (b.value if isinstance(b, enum.Enum) else b)
    state.__hash__ = lambda a: hash(a.value)
    state.__int__ = lambda a: a.value
    _add(core.Qt, 'MidButton', core.Qt.MouseButton.MiddleButton)
    _add(core.Qt, 'TextColorRole', core.Qt.ItemDataRole.ForegroundRole)
    _add(core.Qt, 'BackgroundColorRole', core.Qt.ItemDataRole.BackgroundRole)
    _add(core.QCoreApplication, 'exec_', staticmethod(lambda *_: core.QCoreApplication.instance().exec()))
    _add_exec(core.QEventLoop, core.QThread)


def _patch_gui(gui):
    mouse = gui.QMouseEvent
    _add(mouse, 'globalPos', lambda e: e.globalPosition().toPoint())
    _add(mouse, 'localPos', lambda e: e.position())
    _add(mouse, 'windowPos', lambda e: e.scenePosition())
    _add(mouse, 'screenPos', lambda e: e.globalPosition())
    _add(mouse, 'x', lambda e: e.pos().x())
    _add(mouse, 'y', lambda e: e.pos().y())
    _add(mouse, 'globalX', lambda e: e.globalPosition().toPoint().x())
    _add(mouse, 'globalY', lambda e: e.globalPosition().toPoint().y())
    _add(gui.QEnterEvent, 'pos', lambda e: e.position().toPoint())
    _add(gui.QEnterEvent, 'globalPos', lambda e: e.globalPosition().toPoint())
    wheel = gui.QWheelEvent
    _add(wheel, 'pos', lambda e: e.position().toPoint())
    _add(wheel, 'globalPos', lambda e: e.globalPosition().toPoint())
    _add(wheel, 'delta', lambda e: e.angleDelta().y())
    _add(gui.QDropEvent, 'pos', lambda e: e.position().toPoint())
    for cls in (gui.QFontMetrics, gui.QFontMetricsF):
        _add(cls, 'width', lambda metrics, text, *_: metrics.horizontalAdvance(text))
    _add(gui.QPalette, 'Background', gui.QPalette.ColorRole.Window)
    _add(gui.QPalette, 'Foreground', gui.QPalette.ColorRole.WindowText)
    _add_exec(gui.QDrag)


def _patch_widgets(widgets):
    _add_exec(widgets.QDialog, widgets.QMenu)
    _add(widgets.QLayout, 'setMargin', lambda layout, m: layout.setContentsMargins(m, m, m, m))


def _desktop_widget_class(widgets, gui):
    class QDesktopWidget(widgets.QWidget):
        """Vervanger van de klasse die in Qt 6 niet meer bestaat."""

        def _screen(self, which=None):
            screens = gui.QGuiApplication.screens()
            if isinstance(which, int) and 0 <= which < len(screens):
                return screens[which]
            if isinstance(which, widgets.QWidget) and which.screen():
                return which.screen()
            return gui.QGuiApplication.primaryScreen()

        def geometry(self):
            return gui.QGuiApplication.primaryScreen().virtualGeometry()

        def screenGeometry(self, which=None):
            return self._screen(which).geometry()

        def availableGeometry(self, which=None):
            return self._screen(which).availableGeometry()

        def screenCount(self):
            return len(gui.QGuiApplication.screens())

        def primaryScreen(self):
            return gui.QGuiApplication.screens().index(gui.QGuiApplication.primaryScreen())

        def width(self):
            return self.geometry().width()

        def height(self):
            return self.geometry().height()

    return QDesktopWidget


class _PyQt5Importer(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'PyQt5':
            return importlib.machinery.ModuleSpec(fullname, self, is_package=True)
        if fullname.startswith('PyQt5.'):
            if fullname.split('.', 1)[1] in _MODULES:
                return importlib.machinery.ModuleSpec(fullname, self)
            raise ModuleNotFoundError(f"{fullname} bestaat niet in PyQt6", name=fullname)
        return None

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        name = module.__name__
        if name == 'PyQt5':
            logger.info("Een widget gebruikt PyQt5; die krijgt PyQt6 met de oude namen erbij")
            module.__path__ = []
            return
        from PyQt6 import QtCore, QtGui, QtWidgets
        for part in (QtCore, QtGui, QtWidgets):
            _expose_enums(part)
        _patch_core(QtCore)
        _patch_gui(QtGui)
        _patch_widgets(QtWidgets)

        short = name.split('.', 1)[1]
        for source_name in reversed(_MODULES[short]):
            source = importlib.import_module(f'PyQt6.{source_name}')
            _expose_enums(source)
            module.__dict__.update({k: v for k, v in vars(source).items() if not k.startswith('__')})
        if short == 'QtWidgets':
            for moved in _MOVED_TO_GUI:
                if hasattr(QtGui, moved):
                    setattr(module, moved, getattr(QtGui, moved))
            module.QDesktopWidget = _desktop_widget_class(QtWidgets, QtGui)


def install():
    """Vang imports van PyQt5 af. Moet gebeuren voordat er een widget geladen wordt."""
    if not any(isinstance(finder, _PyQt5Importer) for finder in sys.meta_path):
        sys.meta_path.insert(0, _PyQt5Importer())
