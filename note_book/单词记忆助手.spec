# -*- mode: python ; coding: utf-8 -*-


block_cipher = None

a = Analysis(
    ['vocabulary_app_packaged.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'requests',
        'urllib3',
        'urllib3.poolmanager',
        'urllib3.exceptions',
        'http.client',
        'json',
        'idna',
        'certifi',
        'charset_normalizer'
    ],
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
    a.binaries,
    a.datas,
    [],
    name='dict_note',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
app = BUNDLE(
    exe,
    name='dict_note.app',
    icon=None,
    bundle_identifier=None,
)
