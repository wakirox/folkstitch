#!/usr/bin/env bash
# Turnkey macOS iOS Xcode Export, Plist Sanitizer & Optional TestFlight Archive script for Folkstitch.
#
# Usage on macOS:
#   bash tools/build_ios_mac.sh                  # Export Xcode project, sanitize plist, open in Xcode
#   bash tools/build_ios_mac.sh --archive        # Also run xcodebuild archive + export .ipa for TestFlight
#   bash tools/build_ios_mac.sh --team-id ABC123DEF4 --archive
#
# Requirements on macOS:
#   - Xcode (with iOS SDK & signed-in Apple Developer account)
#   - Godot 4.7.2 (with 4.7.2.stable iOS export template installed)

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEAM_ID="${APPLE_TEAM_ID:-}"
DO_ARCHIVE=0
NO_OPEN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --team-id) TEAM_ID="$2"; shift 2 ;;
    --archive) DO_ARCHIVE=1; shift ;;
    --no-open) NO_OPEN=1; shift ;;
    -h|--help)
      sed -n '2,12p' "$0"
      exit 0
      ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

# 1. Locate Godot 4.7 on macOS
GODOT="${GODOT_BIN:-}"
if [[ -z "$GODOT" ]]; then
  for cand in "/Applications/Godot.app/Contents/MacOS/Godot" "$HOME/Applications/Godot.app/Contents/MacOS/Godot" "$(command -v godot 2>/dev/null || true)"; do
    if [[ -n "$cand" && -x "$cand" ]]; then
      GODOT="$cand"
      break
    fi
  done
fi
if [[ -z "$GODOT" ]]; then
  echo "ERROR: Godot 4.7.2 not found. Install Godot.app in /Applications or set GODOT_BIN." >&2
  exit 1
fi

# 2. Auto-detect Apple Developer Team ID from macOS Keychain if not passed explicitly
if [[ -z "$TEAM_ID" ]] && command -v security >/dev/null 2>&1; then
  CERT_LINE="$(security find-identity -v -p codesigning 2>/dev/null | grep -E 'Apple Distribution|Apple Development' | head -n 1 || true)"
  if [[ -n "$CERT_LINE" ]]; then
    TEAM_ID="$(echo "$CERT_LINE" | sed -nE 's/.*\(([A-Z0-9]{10})\).*/\1/p')"
  fi
fi
if [[ -z "$TEAM_ID" ]]; then
  echo "ERROR: Could not auto-detect Apple Team ID from Keychain." >&2
  echo "Pass it explicitly: bash tools/build_ios_mac.sh --team-id YOUR_10_CHAR_TEAM_ID" >&2
  exit 1
fi

echo "=== Folkstitch iOS Build ==="
echo "  Godot:   $GODOT"
echo "  Team ID: $TEAM_ID"

# 3. Temporarily inject Team ID into export_presets.cfg (always restored cleanly on exit)
PRESETS="$ROOT/export_presets.cfg"
BACKUP_PRESETS="$(mktemp)"
cp "$PRESETS" "$BACKUP_PRESETS"
cleanup() {
  cp "$BACKUP_PRESETS" "$PRESETS"
  rm -f "$BACKUP_PRESETS"
}
trap cleanup EXIT

python3 - "$PRESETS" "$TEAM_ID" <<'PY'
import sys, pathlib
p = pathlib.Path(sys.argv[1])
tid = sys.argv[2]
txt = p.read_text(encoding="utf-8")
assert 'application/app_store_team_id=""' in txt, "Expected empty app_store_team_id in export_presets.cfg"
p.write_text(txt.replace('application/app_store_team_id=""', f'application/app_store_team_id="{tid}"', 1), encoding="utf-8")
PY

# 4. Import assets & export clean iOS Xcode project
OUT_DIR="$ROOT/build/ios"
rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

echo "=== 1. Importing Godot project assets ==="
"$GODOT" --headless --path "$ROOT" --import --quit

echo "=== 2. Exporting iOS Xcode project ==="
"$GODOT" --headless --path "$ROOT" --export-release "iOS" "$OUT_DIR/folkstitch.xcodeproj"

# 5. Sanitize Info.plist for strict Apple App Store / TestFlight validation (ITMS-90683)
PLIST="$OUT_DIR/folkstitch/folkstitch-Info.plist"
PRIV="$OUT_DIR/PrivacyInfo.xcprivacy"
if [[ ! -f "$PLIST" ]]; then
  echo "ERROR: Expected Info.plist not found at $PLIST" >&2
  exit 1
fi

echo "=== 3. Sanitizing Info.plist (removing unused empty privacy strings & enabling dark status bar) ==="
if [[ -x /usr/libexec/PlistBuddy ]]; then
  for unused_key in NSCameraUsageDescription NSPhotoLibraryUsageDescription NSMicrophoneUsageDescription; do
    /usr/libexec/PlistBuddy -c "Delete :$unused_key" "$PLIST" 2>/dev/null || true
  done
  /usr/libexec/PlistBuddy -c "Set :UIStatusBarHidden false" "$PLIST" 2>/dev/null || true
else
  python3 - "$PLIST" <<'PY'
import sys, plistlib, pathlib
p = pathlib.Path(sys.argv[1])
data = plistlib.loads(p.read_bytes())
for k in ("NSCameraUsageDescription", "NSPhotoLibraryUsageDescription", "NSMicrophoneUsageDescription"):
    data.pop(k, None)
data["UIStatusBarHidden"] = False
p.write_bytes(plistlib.dumps(data))
PY
fi

if command -v plutil >/dev/null 2>&1; then
  plutil -lint "$PLIST"
  plutil -lint "$PRIV"
fi

echo "=== OK: Verified Xcode project ready at $OUT_DIR/folkstitch.xcodeproj ==="

if [[ "$DO_ARCHIVE" -eq 1 ]]; then
  echo "=== 4. Archiving & exporting TestFlight .ipa via xcodebuild ==="
  ARCHIVE_PATH="$OUT_DIR/folkstitch.xcarchive"
  IPA_DIR="$OUT_DIR/export"
  EXPORT_PLIST="$OUT_DIR/ExportOptionsTestFlight.plist"
  cat > "$EXPORT_PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>method</key>
  <string>app-store-connect</string>
  <key>teamID</key>
  <string>${TEAM_ID}</string>
  <key>signingStyle</key>
  <string>automatic</string>
  <key>destination</key>
  <string>export</string>
  <key>stripSwiftSymbols</key>
  <true/>
  <key>uploadSymbols</key>
  <true/>
</dict>
</plist>
EOF

  xcodebuild \
    -project "$OUT_DIR/folkstitch.xcodeproj" \
    -scheme "folkstitch" \
    -configuration Release \
    -destination "generic/platform=iOS" \
    -archivePath "$ARCHIVE_PATH" \
    DEVELOPMENT_TEAM="$TEAM_ID" \
    CODE_SIGN_STYLE=Automatic \
    CODE_SIGN_IDENTITY="Apple Development" \
    PROVISIONING_PROFILE_SPECIFIER="" \
    -allowProvisioningUpdates \
    archive

  xcodebuild -exportArchive \
    -archivePath "$ARCHIVE_PATH" \
    -exportPath "$IPA_DIR" \
    -exportOptionsPlist "$EXPORT_PLIST" \
    -allowProvisioningUpdates

  echo "=== DONE! Signed TestFlight IPA ready in $IPA_DIR ==="
  ls -lh "$IPA_DIR"
elif [[ "$NO_OPEN" -eq 0 ]] && command -v open >/dev/null 2>&1; then
  echo "Opening Xcode project... (Choose Any iOS Device -> Product -> Archive -> Distribute to TestFlight)"
  open "$OUT_DIR/folkstitch.xcodeproj"
fi
