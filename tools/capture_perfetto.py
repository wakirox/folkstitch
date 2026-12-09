#!/usr/bin/env python3
"""Capture an Android Perfetto memory & frame-pacing trace for Half-Stitch.

Requires an Android device or emulator connected via adb.
Note: android.heapprofd native heap callstacks require a debuggable APK
(or a userdebug/rooted Android emulator). Pass --no-heapprofd for release APKs
to still capture RSS/PSS, GPU memory, and SurfaceFlinger frame timelines.

Example:
    python3 tools/capture_perfetto.py --launch --duration 30
    python3 tools/capture_perfetto.py --duration 45 --assert-max-growth-mb 25
"""

import argparse
import datetime
import pathlib
import re
import subprocess
import sys

PKG = "com.wakirox.halfstitch"
ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_CFG = ROOT / "tools" / "perfetto_memory.pbtxt"
REMOTE_TRACE = "/data/misc/perfetto-traces/half_stitch_mem.perfetto-trace"


def run(cmd: list[str], input_bytes: bytes | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, input=input_bytes, capture_output=True, check=check)


def adb_prefix(serial: str | None) -> list[str]:
    return ["adb", "-s", serial] if serial else ["adb"]


def parse_meminfo(text: str) -> dict[str, int]:
    """Extract key KB metrics from `adb shell dumpsys meminfo <pkg>`."""
    metrics: dict[str, int] = {}
    patterns = {
        "native_heap_kb": r"Native Heap\s+(\d+)",
        "graphics_kb": r"Graphics\s+(\d+)",
        "gl_mtrack_kb": r"GL mtrack\s+(\d+)",
        "total_pss_kb": r"TOTAL PSS:\s+(\d+)",
        "total_rss_kb": r"TOTAL RSS:\s+(\d+)",
    }
    for key, pat in patterns.items():
        m = re.search(pat, text)
        if m:
            metrics[key] = int(m.group(1))
    return metrics


def get_meminfo(adb: list[str]) -> dict[str, int]:
    res = run(adb + ["shell", "dumpsys", "meminfo", PKG], check=False)
    return parse_meminfo(res.stdout.decode("utf-8", errors="replace"))


def build_config(cfg_path: pathlib.Path, duration_s: int, use_heapprofd: bool) -> bytes:
    txt = cfg_path.read_text(encoding="utf-8")
    txt = re.sub(r"duration_ms:\s*\d+", f"duration_ms: {duration_s * 1000}", txt)
    if not use_heapprofd:
        txt = re.sub(
            r"data_sources:\s*\{\s*config\s*\{\s*name:\s*\"android\.heapprofd\".*?\n\}\s*\n",
            "",
            txt,
            flags=re.DOTALL,
        )
    return txt.encode("utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Capture Perfetto memory & FPS trace for Half-Stitch on Android.")
    ap.add_argument("--serial", default=None, help="Optional adb device serial.")
    ap.add_argument("--duration", type=int, default=30, help="Trace duration in seconds (default: 30).")
    ap.add_argument("--launch", action="store_true", help="Launch Half-Stitch before tracing.")
    ap.add_argument("--no-heapprofd", action="store_true", help="Disable heapprofd (use for non-debuggable release APKs).")
    ap.add_argument("--out", default=None, help="Output .perfetto-trace path (default: build/traces/half_stitch_<ts>.perfetto-trace).")
    ap.add_argument("--assert-max-growth-mb", type=float, default=None, help="Fail non-zero if TOTAL PSS grows by more than N MB.")
    args = ap.parse_args()

    adb = adb_prefix(args.serial)
    devs = run(adb + ["devices"], check=False).stdout.decode("utf-8", errors="replace")
    online = [ln for ln in devs.splitlines()[1:] if ln.strip().endswith("\tdevice")]
    if not online:
        print("ERROR: No online Android device or emulator found via `adb devices`.", file=sys.stderr)
        return 2

    if args.launch:
        print(f"Launching {PKG}...")
        run(adb + ["shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1"], check=False)

    before = get_meminfo(adb)
    print(f"Memory before trace: {before}")

    cfg_bytes = build_config(DEFAULT_CFG, args.duration, not args.no_heapprofd)
    print(f"Capturing Perfetto trace for {args.duration}s (heapprofd={'on' if not args.no_heapprofd else 'off'})...")
    res = run(
        adb + ["shell", "perfetto", "--txt", "-c", "-", "-o", REMOTE_TRACE],
        input_bytes=cfg_bytes,
        check=False,
    )
    if res.returncode != 0:
        print(res.stdout.decode("utf-8", errors="replace"))
        print(res.stderr.decode("utf-8", errors="replace"), file=sys.stderr)
        print("ERROR: Perfetto capture failed (for release APKs, retry with --no-heapprofd).", file=sys.stderr)
        return res.returncode

    after = get_meminfo(adb)
    print(f"Memory after trace:  {after}")

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = pathlib.Path(args.out) if args.out else (ROOT / "build" / "traces" / f"half_stitch_{ts}.perfetto-trace")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    run(adb + ["pull", REMOTE_TRACE, str(out_path)])
    run(adb + ["shell", "rm", "-f", REMOTE_TRACE], check=False)
    print(f"\nSaved Perfetto trace -> {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")
    print("Open in Chrome at https://ui.perfetto.dev to inspect native heap, GPU memory, and 60 FPS frame timelines.")

    if "total_pss_kb" in before and "total_pss_kb" in after:
        delta_mb = (after["total_pss_kb"] - before["total_pss_kb"]) / 1024.0
        nat_delta_mb = (after.get("native_heap_kb", 0) - before.get("native_heap_kb", 0)) / 1024.0
        print(f"Delta Summary: TOTAL PSS {delta_mb:+.2f} MB | Native Heap {nat_delta_mb:+.2f} MB")
        if args.assert_max_growth_mb is not None and delta_mb > args.assert_max_growth_mb:
            print(
                f"FAIL: TOTAL PSS grew by {delta_mb:.2f} MB (> {args.assert_max_growth_mb:.2f} MB threshold)!",
                file=sys.stderr,
            )
            return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
