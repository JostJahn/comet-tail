# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=[('comet.ico', '.'), ('index.html', '.'), *[(str(asset), 'examples') for asset in __import__('pathlib').Path('examples').glob('*') if not asset.name.startswith(('swan','clear'))]],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib','pandas','IPython','pytest','scipy','notebook','dask','sklearn','PyQt5','PyQt6','PySide6','h5py','numba','pyarrow','xarray'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CometTail',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    version='version12.txt',
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['comet.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='CometTail',
)
