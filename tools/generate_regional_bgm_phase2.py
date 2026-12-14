#!/usr/bin/env python3
"""Synthesize warm, cozy, seamlessly looping 24-second regional acoustic BGM tracks
for Scotland (Celtic harp & gentle Highland drone) and Portugal (cozy Portuguese guitar lullaby)."""

from __future__ import annotations

from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from generate_regional_bgm_phase1 import AUDIO_DIR, SR, pluck_note, render_ogg  # noqa: E402


def synth_scotland() -> tuple[list[float], list[float]]:
    """Warm Celtic harp in D-Mixolydian with gentle low-D fifth drone (24s seamless loop)."""
    dur = 24.0
    n = int(SR * dur)
    l, r = [0.0] * n, [0.0] * n
    rng = random.Random(1201)
    chords = [
        (146.83, [220.00, 293.66, 369.99, 440.00]),  # D
        (130.81, [196.00, 261.63, 329.63, 392.00]),  # C
        (196.00, [246.94, 293.66, 392.00, 440.00]),  # G
        (146.83, [220.00, 293.66, 329.63, 440.00]),  # Dsus2
        (146.83, [220.00, 293.66, 369.99, 493.88]),  # D6
        (164.81, [246.94, 293.66, 329.63, 392.00]),  # Em7
        (130.81, [196.00, 261.63, 293.66, 392.00]),  # Cadd9
        (110.00, [220.00, 293.66, 329.63, 392.00]),  # A7sus4
    ] * 2
    melody = [
        440.00, 392.00, 369.99, 329.63, 293.66, 329.63, 392.00, 440.00,
        493.88, 440.00, 392.00, 369.99, 329.63, 293.66, 329.63, 293.66,
    ]
    for bar, (bass, arp) in enumerate(chords):
        t_bar = bar * 1.5
        pluck_note(l, r, t_bar, bass, 2.5, 0.56, -0.25, rng, 0.994)
        pluck_note(l, r, t_bar + 0.02, 146.83, 2.6, 0.24, 0.0, rng, 0.995)  # gentle D drone
        for si, off in enumerate((0.25, 0.50, 0.75, 1.00, 1.25)):
            pluck_note(l, r, t_bar + off, arp[si % len(arp)], 1.4, 0.26, -0.14 + 0.07 * si, rng, 0.991)
        pluck_note(l, r, t_bar + 0.375, melody[bar], 1.8, 0.42, 0.20, rng, 0.992)
    return l, r


def synth_portugal() -> tuple[list[float], list[float]]:
    """Warm Lisbon acoustic guitarra lullaby in A minor / C major (24s seamless loop)."""
    dur = 24.0
    n = int(SR * dur)
    l, r = [0.0] * n, [0.0] * n
    rng = random.Random(1301)
    chords = [
        (110.00, [220.00, 261.63, 329.63, 392.00]),  # Am7
        (146.83, [220.00, 293.66, 349.23, 440.00]),  # Dm
        (196.00, [246.94, 293.66, 392.00, 440.00]),  # G
        (130.81, [261.63, 329.63, 392.00, 493.88]),  # Cmaj7
        (174.61, [220.00, 261.63, 349.23, 440.00]),  # Fmaj7
        (146.83, [220.00, 261.63, 293.66, 349.23]),  # Dm7
        (164.81, [246.94, 311.13, 329.63, 392.00]),  # Em/B
        (164.81, [220.00, 246.94, 329.63, 392.00]),  # E7sus
    ] * 2
    melody = [
        329.63, 349.23, 392.00, 440.00, 392.00, 349.23, 329.63, 293.66,
        329.63, 392.00, 440.00, 493.88, 440.00, 392.00, 349.23, 329.63,
    ]
    for bar, (bass, arp) in enumerate(chords):
        t_bar = bar * 1.5
        pluck_note(l, r, t_bar, bass, 2.3, 0.54, -0.22, rng, 0.993)
        for si, off in enumerate((0.1875, 0.5625, 0.75, 1.125, 1.3125)):
            pluck_note(l, r, t_bar + off, arp[si % len(arp)], 1.3, 0.27, -0.15 + 0.08 * si, rng, 0.990)
        pluck_note(l, r, t_bar + 0.375, melody[bar], 1.7, 0.44, 0.18, rng, 0.992)
    return l, r


def main() -> None:
    l_sc, r_sc = synth_scotland()
    render_ogg(AUDIO_DIR / "bgm_scotland.ogg", l_sc, r_sc)
    l_pt, r_pt = synth_portugal()
    render_ogg(AUDIO_DIR / "bgm_portugal.ogg", l_pt, r_pt)


if __name__ == "__main__":
    main()
