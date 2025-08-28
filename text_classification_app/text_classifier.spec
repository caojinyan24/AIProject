# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

added_files = [
    ('config', 'config'),
    ('data', 'data'),
    ('models', 'models'),
]

a = Analysis(
    ['src/desktop_app.py'],
    pathex=['/Users/caojinyan/Documents/github/AIProject/text_classification_app'],
    binaries=[],
    datas=added_files,
    hiddenimports=['transformers', 'tqdm', 'chardet', 'pandas', 'numpy', 'scikit-learn'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

options = [
    ('u', None, 'OPTION'),
]

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    options,
    name='文本分类器',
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
    name='文本分类器.app',
    icon=None,
    bundle_identifier='com.aiproject.textclassifier',
    info_plist={
        'NSHighResolutionCapable': True,
        'CFBundleName': '文本分类器',
        'CFBundleDisplayName': '文本分类器',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0',
    },
)