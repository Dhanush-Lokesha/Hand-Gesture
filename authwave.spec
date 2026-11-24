# -*- mode: python ; coding: utf-8 -*-

import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect all mediapipe data files
mediapipe_datas = collect_data_files('mediapipe')
cv2_datas = collect_data_files('cv2')

# Add the hand_landmarker model
added_files = [
    ('data/models/hand_landmarker.task', 'data/models'),
    ('data/face_encodings', 'data/face_encodings'),
]

# Collect all packages
hiddenimports = collect_submodules('mediapipe') + [
    'cv2',
    'numpy',
    'face_recognition',
    'PIL',
    'pyautogui',
    'pynput',
    'screen_brightness_control',
]

a = Analysis(
    ['src/main.py'],
    pathex=[],
    binaries=[],
    datas=mediapipe_datas + cv2_datas + added_files,
    hiddenimports=hiddenimports,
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

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Authwave',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # Set to False for GUI app (no console window)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Add icon file path here if you have one
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Authwave',
)

# macOS app bundle
app = BUNDLE(
    coll,
    name='Authwave.app',
    icon=None,  # Add icon file path here if you have one
    bundle_identifier='com.moog.authwave',
    version='1.0.0',
    info_plist={
        'NSPrincipalClass': 'NSApplication',
        'NSHighResolutionCapable': 'True',
        'NSCameraUsageDescription': 'Authwave needs camera access for gesture control and face authentication.',
    },
)
