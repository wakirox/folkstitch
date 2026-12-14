#!/usr/bin/env python3
"""Synthesize warm, cozy, seamlessly looping 24-second regional acoustic BGM tracks
for Italy (Venetian lute barcarolle) and Hungary (Matyo folk zither/cimbalom lullaby),
voiced for mobile speakers with warm low-mid resonance and zero harsh highs."""

from __future__ import annotations

import math
from pathlib import Path
import random
import struct
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "assets" / "audio"
SR = 44100
TAU = 2.0 * math.pi


def pluck_note(buf_l: list[float], buf_r: list[float], t0: float, freq: float, dur: float, gain: float, pan: float, rng: random.Random, warmth: float = 0.991) -> None:
    n_total = len(buf_l)
    start_i = int(t0 * SR)
    n_note = int(dur * SR)
    period = max(8, int(round(SR / freq)))
    ks = [rng.uniform(-0.5, 0.5) for _ in range(period)]
    for _ in range(4):
        ks = [0.5 * (ks[j] + ks[(j - 1) % period]) for j in range(period)]
    ks_idx = 0
    gl = math.cos((pan + 1.0) * math.pi * 0.25)
    gr = math.sin((pan + 1.0) * math.pi * 0.25)
    for k in range(n_note):
        idx = (start_i + k) % n_total  # Wrap seamlessly for perfect loop tail!
        dt = k / float(SR)
        cur = ks[ks_idx]
        nxt = ks[(ks_idx + 1) % period]
        ks[ks_idx] = warmth * 0.5 * (cur + nxt)
        ks_idx = (ks_idx + 1) % period
        atk = min(1.0, dt / 0.008)
        rel = min(1.0, (dur - dt) / 0.12)
        body = (
            math.sin(TAU * freq * dt) * math.exp(-dt * 1.9) * 0.65
            + math.sin(TAU * freq * 2.0 * dt) * math.exp(-dt * 5.2) * 0.14
        )
        s = (cur * 0.34 * math.exp(-dt * 1.5) + body) * atk * rel * gain
        buf_l[idx] += s * gl
        buf_r[idx] += s * gr


def lowpass_smooth(buf: list[float], cutoff: float = 1750.0) -> list[float]:
    rc = 1.0 / (TAU * cutoff)
    dt = 1.0 / float(SR)
    alpha = dt / (rc + dt)
    out = [0.0] * len(buf)
    y = buf[-1]
    for i, x in enumerate(buf):
        y = y + alpha * (x - y)
        out[i] = y
    return out


def render_ogg(out_path: Path, left: list[float], right: list[float]) -> None:
    left = lowpass_smooth(left, 1750.0)
    right = lowpass_smooth(right, 1750.0)
    peak = max(max((abs(v) for v in left), default=1e-6), max((abs(v) for v in right), default=1e-6))
    scale = 0.72 / peak
    raw = bytearray(len(left) * 4)
    for i in range(len(left)):
        sl = math.tanh(left[i] * scale * 1.05) / math.tanh(1.05)
        sr = math.tanh(right[i] * scale * 1.05) / math.tanh(1.05)
        struct.pack_into("<hh", raw, i * 4, int(sl * 32767.0), int(sr * 32767.0))
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tf:
        with wave.open(tf.name, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(bytes(raw))
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", tf.name, "-c:a", "libvorbis", "-q:a", "4", str(out_path)],
            check=True,
        )
    print(f"Wrote {out_path.name} ({out_path.stat().st_size // 1024} KB)")


def synth_italy() -> tuple[list[float], list[float]]:
    """Warm Renaissance Venetian lute barcarolle (24s seamless loop in D major, 6/8 sway)."""
    dur = 24.0
    n = int(SR * dur)
    l, r = [0.0] * n, [0.0] * n
    rng = random.Random(1001)
    # 16 bars of 1.5s each (gentle 6/8 lullaby): D - Bm - G - A7 - D - G - Em7 - A7 (x2)
    chords = [
        (146.83, [220.00, 293.66, 369.99, 440.00]),  # D
        (123.47, [246.94, 293.66, 369.99, 493.88]),  # Bm
        (196.00, [246.94, 293.66, 392.00, 440.00]),  # Gmaj9
        (110.00, [220.00, 277.18, 329.63, 392.00]),  # A7
        (146.83, [220.00, 293.66, 369.99, 587.33]),  # D
        (196.00, [246.94, 293.66, 392.00, 493.88]),  # G
        (164.81, [246.94, 293.66, 329.63, 392.00]),  # Em7
        (110.00, [220.00, 277.18, 329.63, 440.00]),  # A
    ] * 2
    melody = [
        369.99, 440.00, 392.00, 369.99, 329.63, 293.66, 329.63, 369.99,
        440.00, 493.88, 440.00, 392.00, 369.99, 329.63, 293.66, 329.63,
    ]
    for bar, (bass, arp) in enumerate(chords):
        t_bar = bar * 1.5
        pluck_note(l, r, t_bar, bass, 2.2, 0.55, -0.22, rng, 0.993)
        for step_i, off in enumerate((0.25, 0.50, 0.75, 1.00, 1.25)):
            f = arp[step_i % len(arp)]
            pluck_note(l, r, t_bar + off, f, 1.4, 0.28, -0.15 + 0.08 * step_i, rng, 0.990)
        pluck_note(l, r, t_bar + 0.50, melody[bar], 1.7, 0.42, 0.18, rng, 0.992)
    return l, r


def synth_hungary() -> tuple[list[float], list[float]]:
    """Warm Hungarian Matyo folk zither & cimbalom lullaby (24s seamless loop in G Dorian)."""
    dur = 24.0
    n = int(SR * dur)
    l, r = [0.0] * n, [0.0] * n
    rng = random.Random(1101)
    # 16 bars of 1.5s each: Gm - F - Cm7 - D7 - Gm - Eb - F - D7 (x2)
    chords = [
        (196.00, [233.08, 293.66, 349.23, 392.00]),  # Gm7
        (174.61, [220.00, 261.63, 349.23, 440.00]),  # F
        (130.81, [233.08, 261.63, 311.13, 392.00]),  # Cm7
        (146.83, [220.00, 293.66, 349.23, 440.00]),  # Dm7
        (196.00, [233.08, 293.66, 392.00, 466.16]),  # Gm
        (155.56, [233.08, 293.66, 311.13, 392.00]),  # Ebmaj7
        (174.61, [220.00, 261.63, 349.23, 392.00]),  # Fadd9
        (146.83, [220.00, 261.63, 293.66, 349.23]),  # Dm7
    ] * 2
    melody = [
        392.00, 349.23, 311.13, 293.66, 349.23, 392.00, 440.00, 392.00,
        466.16, 440.00, 392.00, 349.23, 392.00, 311.13, 349.23, 293.66,
    ]
    for bar, (bass, arp) in enumerate(chords):
        t_bar = bar * 1.5
        pluck_note(l, r, t_bar, bass, 2.3, 0.54, -0.24, rng, 0.993)
        pluck_note(l, r, t_bar + 0.75, bass * 1.5, 1.5, 0.34, -0.10, rng, 0.991)
        for step_i, off in enumerate((0.1875, 0.5625, 0.9375, 1.3125)):
            f = arp[step_i % len(arp)]
            pluck_note(l, r, t_bar + off, f, 1.3, 0.27, -0.12 + 0.09 * step_i, rng, 0.989)
        pluck_note(l, r, t_bar + 0.375, melody[bar], 1.8, 0.44, 0.20, rng, 0.992)
    return l, r


def main() -> None:
    l_it, r_it = synth_italy()
    render_ogg(AUDIO_DIR / "bgm_italy.ogg", l_it, r_it)
    l_hu, r_hu = synth_hungary()
    render_ogg(AUDIO_DIR / "bgm_hungary.ogg", l_hu, r_hu)


if __name__ == "__main__":
    main()
