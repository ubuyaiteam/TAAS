# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

datas = [
    ('assets/taas-logo.ico', 'assets'),
    ('assets/sidebar_moon_light.png', 'assets'),
    ('assets/sidebar_moon_dark.png', 'assets'),
    ('assets/sidebar_sun_light.png', 'assets'),
    ('assets/sidebar_sun_dark.png', 'assets'),
    ('assets/sidebar_update_light.png', 'assets'),
    ('assets/sidebar_update_dark.png', 'assets'),
    ('assets/sidebar_settings_light.png', 'assets'),
    ('assets/sidebar_settings_dark.png', 'assets'),
]
if Path('client_secret.json').is_file():
    datas.append(('client_secret.json', '.'))

binaries = []
hiddenimports = []
tmp_ret = collect_all('customtkinter')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('cloudinary')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('playwright')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['run_taas.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='TAAS',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/taas-logo.ico'],
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='TAAS',
)
