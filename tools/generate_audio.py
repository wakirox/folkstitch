#!/usr/bin/env python3
"""
Half-Stitch Cozy-Craft Studio Audio Synthesizer (44.1 kHz 16-bit Stereo WAV — Warm Low-Mid Edition).
Voiced specifically for phone micro-speakers with zero high-pitched / shrill frequencies:
  - sfx_stitch_0..3.wav : warm low-mid cotton-through-linen swish (650-1450 Hz) + maple body thump
  - sfx_lock_0..5.wav   : velvety baritone rosewood marimba (A3..A4, 220-440 Hz) + gentle silk tug
  - sfx_bobbin.wav      : deep hollow carved maple spool click (310/640 Hz)
  - sfx_unpick.wav      : warm downward silk pull (1350->520 Hz) + low wood release
  - sfx_reject.wav      : soft muted wooden hoop double-knock (185/150 Hz)
  - sfx_ui_tap.wav      : warm muted wooden disc tap (280/560 Hz)
  - sfx_win.wav         : warm acoustic low-kalimba/guitar F-major9 bloom (F3..C5, 174-523 Hz)
"""
import math, os, random, struct, wave

SR = 44100
TAU = 2.0 * math.pi
from pathlib import Path
OUT_DIR = str(Path(__file__).resolve().parent.parent / "assets" / "audio")
os.makedirs(OUT_DIR, exist_ok=True)


class Biquad:
    def __init__(self):
        self.x1 = self.x2 = self.y1 = self.y2 = 0.0
        self.b0 = 1.0
        self.b1 = self.b2 = self.a1 = self.a2 = 0.0

    def set_bandpass(self, freq, q):
        freq = max(30.0, min(SR * 0.45, freq))
        w0 = TAU * freq / SR
        alpha = math.sin(w0) / (2.0 * max(0.2, q))
        cos_w0 = math.cos(w0)
        a0 = 1.0 + alpha
        self.b0 = alpha / a0
        self.b1 = 0.0
        self.b2 = -alpha / a0
        self.a1 = (-2.0 * cos_w0) / a0
        self.a2 = (1.0 - alpha) / a0

    def set_lowpass(self, freq, q=0.707):
        freq = max(30.0, min(SR * 0.45, freq))
        w0 = TAU * freq / SR
        alpha = math.sin(w0) / (2.0 * max(0.2, q))
        cos_w0 = math.cos(w0)
        a0 = 1.0 + alpha
        self.b0 = ((1.0 - cos_w0) * 0.5) / a0
        self.b1 = (1.0 - cos_w0) / a0
        self.b2 = ((1.0 - cos_w0) * 0.5) / a0
        self.a1 = (-2.0 * cos_w0) / a0
        self.a2 = (1.0 - alpha) / a0

    def process(self, x):
        y = self.b0 * x + self.b1 * self.x1 + self.b2 * self.x2 - self.a1 * self.y1 - self.a2 * self.y2
        self.x2, self.x1 = self.x1, x
        self.y2, self.y1 = self.y1, y
        return y


def add_warm_room(left, right, wet=0.22, master_lp=1900.0):
    """Subtle cozy wooden studio reflections + warm master low-pass to eliminate phone-speaker harshness."""
    n = len(left)
    out_l = list(left)
    out_r = list(right)
    taps = [
        (11.3, 0.34, 0.16),
        (17.9, 0.14, 0.32),
        (26.7, 0.24, 0.20),
        (38.1, 0.16, 0.22),
        (53.4, 0.14, 0.12),
        (71.2, 0.09, 0.11),
    ]
    lp_l, lp_r = Biquad(), Biquad()
    lp_l.set_lowpass(1500.0, 0.7)
    lp_r.set_lowpass(1500.0, 0.7)
    mlp_l, mlp_r = Biquad(), Biquad()
    mlp_l.set_lowpass(master_lp, 0.707)
    mlp_r.set_lowpass(master_lp, 0.707)
    for i in range(n):
        rl = rr = 0.0
        for d_ms, gl, gr in taps:
            d = int(d_ms * SR / 1000.0)
            if i >= d:
                rl += left[i - d] * gl
                rr += right[i - d] * gr
        out_l[i] = mlp_l.process(out_l[i] + lp_l.process(rl) * wet)
        out_r[i] = mlp_r.process(out_r[i] + lp_r.process(rr) * wet)
    return out_l, out_r


def save_stereo_wav(path, left, right, target_peak=0.84):
    n = len(left)
    fade = min(int(SR * 0.005), n // 4)
    for k in range(fade):
        g = k / float(fade)
        idx = n - 1 - k
        left[idx] *= g
        right[idx] *= g

    peak = max(max((abs(v) for v in left), default=1e-6), max((abs(v) for v in right), default=1e-6))
    scale = (target_peak / peak) if peak > 1e-6 else 1.0
    raw = bytearray(n * 4)
    for i in range(n):
        sl = math.tanh(left[i] * scale * 1.06) / math.tanh(1.06)
        sr = math.tanh(right[i] * scale * 1.06) / math.tanh(1.06)
        vl = max(-32767, min(32767, int(sl * 32767.0)))
        vr = max(-32767, min(32767, int(sr * 32767.0)))
        struct.pack_into("<hh", raw, i * 4, vl, vr)

    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(raw))
    print(f"  Wrote {os.path.basename(path):18s} ({n/SR*1000:5.0f}ms, {os.path.getsize(path)//1024:3d} KB)")


def synth_stitch_pull(seed, pitch_mul=1.0):
    """Warm, low-mid ASMR cotton-through-linen swish + soft maple body tap (zero high hiss!)."""
    rng = random.Random(seed)
    dur = 0.095
    n = int(SR * dur)
    l = [0.0] * n
    r = [0.0] * n
    bp1, bp2 = Biquad(), Biquad()
    lp_click = Biquad()
    lp_click.set_lowpass(1800.0 * pitch_mul, 0.9)

    wood_f = 225.0 * pitch_mul
    wood_f2 = 455.0 * pitch_mul
    pan = rng.uniform(-0.12, 0.12)
    gl, gr = math.cos((pan + 1.0) * math.pi * 0.25), math.sin((pan + 1.0) * math.pi * 0.25)

    for i in range(n):
        t = i / float(SR)
        u = t / dur
        nz = rng.uniform(-1.0, 1.0)
        # Warm velvet cotton-on-linen sweep: 680 Hz -> 1420 Hz -> 620 Hz
        f_sw = (680.0 + 740.0 * math.sin(min(1.0, u * 1.25) * math.pi)) * pitch_mul
        if i % 16 == 0:
            bp1.set_bandpass(f_sw, 2.2)
            bp2.set_bandpass(f_sw * 1.38, 2.8)
        sw_env = math.sin(min(1.0, u * 1.35) * math.pi) ** 1.3 * math.exp(-t * 17.0)
        silk = (bp1.process(nz) * 0.78 + bp2.process(nz) * 0.28) * sw_env * 2.1

        # Soft tactile linen weave pop
        click = lp_click.process(nz) * math.exp(-t * 360.0) * 0.36

        # Warm maple hoop body thump
        wood_env = math.exp(-t * 78.0) * min(1.0, t / 0.002)
        wood = (math.sin(TAU * wood_f * t) * 0.38 + math.sin(TAU * wood_f2 * t) * 0.10) * wood_env

        s = silk + click + wood
        l[i] = s * gl
        r[i] = s * gr
    return add_warm_room(l, r, wet=0.14, master_lp=2100.0)


def synth_marimba_lock(freq, seed):
    """Velvety baritone rosewood marimba cross-lock chime (A3..A4 warm woody register!)."""
    rng = random.Random(seed)
    dur = 0.36
    n = int(SR * dur)
    l = [0.0] * n
    r = [0.0] * n
    bp_silk = Biquad()
    bp_silk.set_bandpass(1150.0, 2.0)
    lp_mallet = Biquad()
    lp_mallet.set_lowpass(1050.0, 0.85)

    for i in range(n):
        t = i / float(SR)
        nz = rng.uniform(-1.0, 1.0)
        silk = bp_silk.process(nz) * math.exp(-t * 62.0) * min(1.0, t / 0.003) * 0.32
        mallet = lp_mallet.process(nz) * math.exp(-t * 240.0) * 0.34

        # Warm mellow rosewood bar: rich fundamental + gentle octave + ultra-soft wooden knock
        atk = min(1.0, t / 0.003)
        m1 = math.sin(TAU * freq * t) * math.exp(-t * 9.5) * 0.92
        m2 = math.sin(TAU * (freq * 2.0) * t + 0.18) * math.exp(-t * 22.0) * 0.14
        m3 = math.sin(TAU * (freq * 3.0) * t + 0.5) * math.exp(-t * 58.0) * 0.06
        m1_r = math.sin(TAU * (freq * 1.0016) * t + 0.07) * math.exp(-t * 9.5) * 0.92

        l[i] = (m1 + m2 + m3) * atk + silk + mallet
        r[i] = (m1_r + m2 + m3) * atk + silk * 0.92 + mallet
    return add_warm_room(l, r, wet=0.22, master_lp=1650.0)


def synth_bobbin_click():
    """Deep, warm hollow carved maple wooden spool click."""
    rng = random.Random(42)
    dur = 0.068
    n = int(SR * dur)
    l = [0.0] * n
    r = [0.0] * n
    bp = Biquad()
    bp.set_bandpass(820.0, 2.1)
    for i in range(n):
        t = i / float(SR)
        nz = rng.uniform(-1.0, 1.0)
        atk = min(1.0, t / 0.0014)
        w1 = math.sin(TAU * 310.0 * t) * math.exp(-t * 88.0) * 0.72
        w2 = math.sin(TAU * 635.0 * t + 0.35) * math.exp(-t * 145.0) * 0.28
        tap = bp.process(nz) * math.exp(-t * 195.0) * 0.38
        s = (w1 + w2) * atk + tap
        l[i] = s
        r[i] = s * 0.96
    return add_warm_room(l, r, wet=0.12, master_lp=1500.0)


def synth_ui_tap():
    """Soft, muted warm maple disc tap for HUD & menu navigation."""
    rng = random.Random(77)
    dur = 0.052
    n = int(SR * dur)
    l = [0.0] * n
    r = [0.0] * n
    lp = Biquad()
    lp.set_lowpass(1200.0, 0.8)
    for i in range(n):
        t = i / float(SR)
        nz = rng.uniform(-1.0, 1.0)
        w = math.sin(TAU * 275.0 * t) * math.exp(-t * 110.0) * 0.62
        w2 = math.sin(TAU * 555.0 * t) * math.exp(-t * 180.0) * 0.20
        tr = lp.process(nz) * math.exp(-t * 280.0) * 0.34
        s = w + w2 + tr
        l[i] = s
        r[i] = s
    return add_warm_room(l, r, wet=0.10, master_lp=1350.0)


def synth_unpick():
    """Warm downward silk pull-out swish + soft low maple wood release."""
    rng = random.Random(99)
    dur = 0.115
    n = int(SR * dur)
    l = [0.0] * n
    r = [0.0] * n
    bp = Biquad()
    for i in range(n):
        t = i / float(SR)
        u = t / dur
        nz = rng.uniform(-1.0, 1.0)
        f_sw = 1350.0 - 830.0 * u
        if i % 16 == 0:
            bp.set_bandpass(f_sw, 2.2)
        sw_env = math.sin(u * math.pi) ** 1.1 * math.exp(-t * 10.0)
        silk = bp.process(nz) * sw_env * 1.8
        wood = math.sin(TAU * (195.0 - 42.0 * u) * t) * math.exp(-t * 44.0) * 0.44
        s = silk + wood
        l[i] = s
        r[i] = s * 0.94
    return add_warm_room(l, r, wet=0.16, master_lp=1700.0)


def synth_reject():
    """Polite, deep muted wooden hoop rim double-knock."""
    rng = random.Random(123)
    dur = 0.15
    n = int(SR * dur)
    l = [0.0] * n
    r = [0.0] * n
    lp = Biquad()
    lp.set_lowpass(720.0, 0.85)
    for i in range(n):
        t = i / float(SR)
        nz = rng.uniform(-1.0, 1.0)
        s = 0.0
        for t0, f0, g in ((0.0, 185.0, 0.74), (0.054, 152.0, 0.56)):
            dt = t - t0
            if dt >= 0.0:
                atk = min(1.0, dt / 0.002)
                body = (math.sin(TAU * f0 * dt) * 0.82 + math.sin(TAU * f0 * 2.05 * dt) * 0.18) * math.exp(-dt * 52.0)
                thud = lp.process(nz) * math.exp(-dt * 165.0) * 0.34
                s += (body * atk + thud) * g
        l[i] = s
        r[i] = s
    return add_warm_room(l, r, wet=0.14, master_lp=1100.0)


def synth_win_bloom():
    """Warm acoustic nylon-guitar / low-kalimba F-major9 bloom (F3..C5 — rich & cozy, zero shrillness!)."""
    dur = 1.60
    n = int(SR * dur)
    l = [0.0] * n
    r = [0.0] * n
    notes = [
        (0.00, 174.61, -0.26, 0.78),  # F3 warm bass root
        (0.075, 261.63, -0.14, 0.76), # C4
        (0.150, 329.63,  0.00, 0.74), # E4
        (0.225, 392.00,  0.14, 0.70), # G4
        (0.305, 440.00,  0.22, 0.66), # A4
        (0.395, 523.25,  0.04, 0.60), # C5 gentle warm top note
    ]
    rng = random.Random(2026)
    for t0, freq, pan, gain in notes:
        start_i = int(t0 * SR)
        gl, gr = math.cos((pan + 1.0) * math.pi * 0.25), math.sin((pan + 1.0) * math.pi * 0.25)
        period = max(8, int(round(SR / freq)))
        ks = [rng.uniform(-0.55, 0.55) for _ in range(period)]
        for _ in range(3):
            ks = [0.5 * (ks[j] + ks[(j - 1) % period]) for j in range(period)]
        ks_idx = 0
        for i in range(start_i, n):
            dt = (i - start_i) / float(SR)
            cur = ks[ks_idx]
            nxt = ks[(ks_idx + 1) % period]
            ks[ks_idx] = 0.992 * 0.5 * (cur + nxt)
            ks_idx = (ks_idx + 1) % period
            atk = min(1.0, dt / 0.005)
            warm_body = (
                math.sin(TAU * freq * dt) * math.exp(-dt * 2.5) * 0.68
                + math.sin(TAU * freq * 2.0 * dt) * math.exp(-dt * 6.8) * 0.14
            )
            sample = (cur * 0.34 * math.exp(-dt * 1.8) + warm_body) * atk * gain
            l[i] += sample * gl
            r[i] += sample * gr
    return add_warm_room(l, r, wet=0.32, master_lp=1650.0)


def main():
    print("Synthesizing Half-Stitch warm low-mid 44.1kHz stereo audio...")
    for idx, pm in enumerate((0.92, 0.96, 1.00, 1.04)):
        l, r = synth_stitch_pull(100 + idx, pm)
        save_stereo_wav(f"{OUT_DIR}/sfx_stitch_{idx}.wav", l, r, target_peak=0.78)

    # Warm baritone A-minor/C-major pentatonic rosewood marimba (A3, C4, D4, E4, G4, A4: 220..440 Hz!)
    warm_pent = [220.00, 261.63, 293.66, 329.63, 392.00, 440.00]
    for idx, freq in enumerate(warm_pent):
        l, r = synth_marimba_lock(freq, 200 + idx)
        save_stereo_wav(f"{OUT_DIR}/sfx_lock_{idx}.wav", l, r, target_peak=0.84)

    l, r = synth_bobbin_click()
    save_stereo_wav(f"{OUT_DIR}/sfx_bobbin.wav", l, r, target_peak=0.80)

    l, r = synth_ui_tap()
    save_stereo_wav(f"{OUT_DIR}/sfx_ui_tap.wav", l, r, target_peak=0.74)

    l, r = synth_unpick()
    save_stereo_wav(f"{OUT_DIR}/sfx_unpick.wav", l, r, target_peak=0.80)

    l, r = synth_reject()
    save_stereo_wav(f"{OUT_DIR}/sfx_reject.wav", l, r, target_peak=0.76)

    l, r = synth_win_bloom()
    save_stereo_wav(f"{OUT_DIR}/sfx_win.wav", l, r, target_peak=0.86)

    print("All 15 warm low-mid studio WAV assets generated cleanly!")


if __name__ == "__main__":
    main()
