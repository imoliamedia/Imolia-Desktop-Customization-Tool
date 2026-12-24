# -*- mode: python ; coding: utf-8 -*-


# De widgets worden pas tijdens het draaien geladen, dus PyInstaller ziet niet wat ze
# importeren. Alles wat een meegeleverde widget nodig heeft en de app zelf niet gebruikt,
# moet daarom in hiddenimports staan: anders ontbreekt het in de exe (zo ontbrak imaplib ooit).
# De extra Qt-modules zijn er voor eigen widgets van gebruikers, ook die nog PyQt5 importeren
# (zie src/utils/pyqt5_compat.py). PyQt5 zelf mag er nooit in.
hiddenimports = [
    'PyQt6.QtCore', 'PyQt6.QtGui', 'PyQt6.QtWidgets', 'PyQt6.QtNetwork', 'PyQt6.QtPrintSupport',
    'PyQt6.QtSvg', 'PyQt6.QtSvgWidgets', 'PyQt6.QtWebChannel', 'PyQt6.QtWebEngineCore',
    'PyQt6.QtWebEngineWidgets', 'PyQt6.sip',
    'psutil', 'icalendar', 'recurring_ical_events', 'requests',
    'imaplib', 'winsound', 'html.parser', 'email.header', 'email.utils',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('resources', 'resources'), ('src', 'src'), ('widgets', 'widgets'), ('embedded_python', 'embedded_python')],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['runtime_hook.py'],
    excludes=['PyQt5'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Imolia Desktop Customizer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['resources\\icons\\tray_icon.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Imolia Desktop Customizer',
)
