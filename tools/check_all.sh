#!/usr/bin/env bash
# Unified local & CI verification gate for Folkstitch (Godot 4.7.2).
# Runs:
#   1. gdlint static lint across scripts/ & tests/
#   2. Godot 4.7.2 strict compile check (Error-level GDScript warnings)
#   3. Headless per-issue regression & 50-cycle memory-soak suite
#   4. Headless --verbose exit leak check (0 ObjectDB / Resource / StringName leaks)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ -n "${GODOT_BIN:-}" ]]; then
    GODOT_CMD=("${GODOT_BIN/#\~\//$HOME/}")
elif command -v godot >/dev/null 2>&1; then
    GODOT_CMD=("godot")
elif command -v flatpak >/dev/null 2>&1; then
    GODOT_CMD=("flatpak" "run" "org.godotengine.Godot")
else
    echo "ERROR: No Godot binary found (set GODOT_BIN, install godot, or use flatpak)." >&2
    exit 1
fi

echo "=== 1. GDLINT (scripts/ & tests/) ==="
gdlint scripts tests

echo "=== 1b. LEVEL DIFFICULTY TIERS MATCH SOLVER SCORE ==="
python3 tools/compute_difficulty.py --check

echo "=== 2. GODOT STRICT COMPILE CHECK ==="
"${GODOT_CMD[@]}" --headless --path "$ROOT" --script res://tests/check_scripts_compile.gd

echo "=== 3. HEADLESS REGRESSION & 50-CYCLE MEMORY-SOAK SUITE ==="
REG_LOG="$(mktemp)"
trap 'rm -f "$REG_LOG"' EXIT
"${GODOT_CMD[@]}" --headless --verbose --path "$ROOT" --script res://tests/test_regressions.gd > "$REG_LOG" 2>&1
grep -E "===|\[PASS\]|\[FAIL\]|Soak" "$REG_LOG"

echo "=== 4. EXIT LEAK & ERROR LOG AUDIT ==="
if grep -nE "SCRIPT ERROR|^ERROR:|WARNING:.*leaked|resources still in use|Orphan StringName" "$REG_LOG"; then
    echo "FAIL: Runtime errors or exit leaks detected!" >&2
    exit 1
fi
PASSED_COUNT="$(grep -oE 'SUMMARY: [0-9]+ passed' "$REG_LOG" | grep -oE '[0-9]+' || echo '?')"
echo "ALL CHECKS PASSED (gdlint + strict compile + ${PASSED_COUNT} regression tests + 0 leaks)!"
