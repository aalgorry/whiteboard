# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for Witeboard

import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect qtawesome fonts and data
qtawesome_datas = collect_data_files('qtawesome')

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('assets', 'assets'),          # Icons and assets
        ('core', 'core'),              # App modules
        ('items', 'items'),
        ('history', 'history'),
        ('utils', 'utils'),
    ] + qtawesome_datas,
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'PyQt6.QtSvg',
        'PyQt6.QtPrintSupport',
        'PyQt6.sip',
        'qtawesome',
    ] + collect_submodules('qtawesome'),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'scipy'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

import sys

# Select correct icon format per platform
if sys.platform == 'win32':
    app_icon = 'assets/icons/whiteboard.ico'
else:
    app_icon = 'assets/icons/whiteboard.png'

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='whiteboard',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,   # No terminal window
    icon=app_icon,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='whiteboard',
)
