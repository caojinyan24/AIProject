# -*- mode: python ; coding: utf-8 -*-
import sys
import os

# 确保使用正确的Python路径
sys.setrecursionlimit(5000)

a = Analysis(
    ['src/desktop_app.py'],
    pathex=[os.getcwd()],
    binaries=[],
    datas=[
        ('config', 'config'), 
        ('data', 'data'), 
        ('models', 'models')
    ],
    hiddenimports=[
        'transformers', 
        'tqdm', 
        'chardet',
        'scipy',
        'numpy',
        'pandas',
        'sklearn',
        'matplotlib',
        'packaging'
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
    [],
    exclude_binaries=True,
    name='文本分类器',
    debug=True,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file='entitlements.plist',
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='文本分类器',
)
app = BUNDLE(
    coll,
    name='文本分类器.app',
    icon=None,
    bundle_identifier='com.example.textclassifier',
    info_plist={
        'NSPrincipalClass': 'NSApplication',
        'NSAppleScriptEnabled': False,
        'CFBundleIdentifier': 'com.example.textclassifier',
        'CFBundleName': '文本分类器',
        'CFBundleDisplayName': '文本分类器',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0',
        'NSHumanReadableCopyright': '© 2025 Text Classification App. All rights reserved.',
        'LSApplicationCategoryType': 'public.app-category.utilities',
        'NSHighResolutionCapable': True,
        'NSFileUsageDescription': '文本分类器需要访问您的文件以便进行文本分类和整理。',
        'LSSupportsOpeningDocumentsInPlace': True
    },
    entitlements_file='entitlements.plist',
)
