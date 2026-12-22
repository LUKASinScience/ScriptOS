# -*- mode: python ; coding: utf-8 -*-
# macOS bundle description (identifier, version from pyproject.toml, minimum macOS). Run via ./build.sh.
# Paths are relative to this file's folder.
import os
import re

HERE = os.path.dirname(os.path.abspath(SPECPATH + "/x"))
ROOT = os.path.dirname(HERE)
VERSION = re.search(r'^version\s*=\s*"([^"]+)"', open(os.path.join(ROOT, "pyproject.toml")).read(), re.M).group(1)
MIN_MACOS = "15.0"   # PySide6 6.11 bindings (QtCore, QtWidgets, ...) are built with minos 15.0 (checked with vtool)

a = Analysis(
    [os.path.join(ROOT, "scriptos", "main.py")],
    pathex=[ROOT],
    binaries=[],
    datas=[(os.path.join(ROOT, "scriptos", d), "scriptos/" + d) for d in ("tooldefs", "examples")],
    hiddenimports=[],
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
    name="ScriptOS",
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
    icon=[os.path.join(ROOT, "app_icon.icns")],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="ScriptOS",
)
app = BUNDLE(
    coll,
    name="ScriptOS.app",
    icon=os.path.join(ROOT, "app_icon.icns"),
    bundle_identifier="io.github.lukasinscience.scriptos",
    version=VERSION,
    info_plist={
        "CFBundleName": "ScriptOS",
        "CFBundleShortVersionString": VERSION,
        "CFBundleVersion": VERSION,
        "LSMinimumSystemVersion": MIN_MACOS,
        "NSHighResolutionCapable": True,
    },
)
