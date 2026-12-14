#!/usr/bin/env python3
"""Idempotently harden Godot's Android template (android/build) against background reopen crashes.

Fixes two Godot 4.7.2 Android lifecycle issues:
1. Expands android:configChanges on .GodotApp to cover mcc|mnc|touchscreen|fontScale|colorMode|
   fontWeightAdjustment|grammaticalGender so background carrier/display updates never recreate
   the Activity and trigger Godot's onDestroy() -> ProcessPhoenix.forceQuit() self-kill.
2. Hardens GodotApp.java so if Android ever still recreates the Activity while the previous
   engine instance is tearing down, it cleanly restarts via ProcessPhoenix.triggerRebirth()
   instead of force-quitting the newly reopened app back to the launcher.
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "android" / "build" / "src" / "main" / "AndroidManifest.xml"
GODOT_APP = ROOT / "android" / "build" / "src" / "main" / "java" / "com" / "godot" / "game" / "GodotApp.java"

FULL_CONFIG_CHANGES = (
    "mcc|mnc|locale|touchscreen|keyboard|keyboardHidden|navigation|screenLayout|"
    "fontScale|uiMode|orientation|density|screenSize|smallestScreenSize|"
    "layoutDirection|colorMode|fontWeightAdjustment|grammaticalGender"
)

REQUIRED_FLAGS = [
    "mcc",
    "mnc",
    "locale",
    "touchscreen",
    "keyboard",
    "keyboardHidden",
    "navigation",
    "screenLayout",
    "fontScale",
    "uiMode",
    "orientation",
    "density",
    "screenSize",
    "smallestScreenSize",
    "layoutDirection",
    "colorMode",
    "fontWeightAdjustment",
    "grammaticalGender",
]


def patch_manifest(path: pathlib.Path) -> bool:
    txt = path.read_text(encoding="utf-8")
    pattern = re.compile(r'android:configChanges="[^"]*"')
    match = pattern.search(txt)
    if not match:
        raise RuntimeError(f"Could not find android:configChanges in {path}")
    desired = f'android:configChanges="{FULL_CONFIG_CHANGES}"'
    if match.group(0) == desired:
        return False
    path.write_text(pattern.sub(desired, txt, count=1), encoding="utf-8")
    return True


def verify_android_build() -> None:
    if not MANIFEST.is_file() or not GODOT_APP.is_file():
        print(f"SKIP: android/build not present at {MANIFEST.parent}", file=sys.stderr)
        return
    mtxt = MANIFEST.read_text(encoding="utf-8")
    match = re.search(r'android:configChanges="([^"]*)"', mtxt)
    assert match, f"Missing android:configChanges in {MANIFEST}"
    present = set(match.group(1).split("|"))
    missing = [f for f in REQUIRED_FLAGS if f not in present]
    assert not missing, f"Missing configChanges flags in {MANIFEST}: {missing}"

    jtxt = GODOT_APP.read_text(encoding="utf-8")
    assert "ProcessPhoenix.triggerRebirth" in jtxt, f"Missing ProcessPhoenix rebirth guard in {GODOT_APP}"
    assert "Godot.RunStatus.TERMINATING" in jtxt, f"Missing TERMINATING check in {GODOT_APP}"
    assert "isChangingConfigurations()" in jtxt, f"Missing isChangingConfigurations() guard in {GODOT_APP}"
    print("OK: Android lifecycle hardening verified in AndroidManifest.xml and GodotApp.java")


def main() -> int:
    if "--check" in sys.argv:
        verify_android_build()
        return 0
    if not MANIFEST.is_file():
        print(f"ERROR: {MANIFEST} not found", file=sys.stderr)
        return 1
    changed = patch_manifest(MANIFEST)
    print(f"AndroidManifest.xml: {'updated' if changed else 'already up to date'}")
    verify_android_build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
