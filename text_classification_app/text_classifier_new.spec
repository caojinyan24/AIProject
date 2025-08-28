# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_submodules

# 确保使用onedir模式（更稳定）
block_cipher = None

# 最小化依赖，只包含必要的包
# 注意：已移除torch和transformers相关依赖，因为我们使用基于规则的分类器
hiddenimports = [
    'tqdm', 
    'chardet',
    'numpy',
    'packaging',
    'PIL',
    'tkinter',
    'json',
    're',
    'os',
    'sys',
    'logging',
    'threading',
    'shutil',
    'argparse',
    'traceback'
]

# 确保tkinter相关模块被正确导入
hiddenimports.extend(collect_submodules('tkinter'))

a = Analysis(
    ['src/desktop_app.py'],  # 保持使用desktop_app.py作为GUI入口点
    pathex=[os.path.abspath('.')],
    binaries=[],
    datas=[
        ('config/config.json', 'config'),
        ('config/custom_categories.json', 'config'),
        ('config/directory_structure.json', 'config'),
        ('data', 'data')
    ],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'torch', 'transformers', 'tensorflow', 'scikit-learn', 'pandas', 
        'matplotlib', 'scipy', 'spacy', 'nltk'  # 显式排除不需要的大型依赖
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

# 使用onedir模式
exe = EXE(
    pyz,
    a.scripts,
    [],  # 为空表示onedir模式
    exclude_binaries=True,
    name='textclassifier',
    debug=True,  # 保持调试模式以便记录日志
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # 对于macOS，保留控制台有助于调试
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file='entitlements.plist',
)

# 创建目录下的资源
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='textclassifier',
)

# 创建.app bundle
app = BUNDLE(
    coll,
    name='textclassifier.app',
    icon=None,
    bundle_identifier='com.example.textclassifier',
    info_plist={
        'NSPrincipalClass': 'NSApplication',
        'NSAppleScriptEnabled': False,
        'CFBundleIdentifier': 'com.example.textclassifier',
        'CFBundleName': 'textclassifier',
        'CFBundleDisplayName': '文本分类器',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0',
        'NSHumanReadableCopyright': '© 2025 Text Classification App. All rights reserved.',
        'LSApplicationCategoryType': 'public.app-category.utilities',
        'NSHighResolutionCapable': True,
        'NSFileUsageDescription': '文本分类器需要访问您的文件以便进行文本分类和整理。',
        'LSSupportsOpeningDocumentsInPlace': True,
        'LSBackgroundOnly': False,  # 确保应用程序不是后台应用
        'LSUIElement': False  # 确保应用程序在Dock中显示
    },
)