#!/usr/bin/env python3
"""
Composes Apple App Store (iPhone 6.9" 1320x2868 & iPad 13" 2064x2752) and Google Play (Phone 1080x1920)
screenshots following Apple Guideline 2.3.3 & Google Play best practices:
  - All 6 screenshots show real in-use gameplay / UI (no splash/title lead screen).
  - Clean frameless rounded UI presentation (no fake/custom device hardware bezels).
  - Large, high-contrast 2-line headlines + bold kicker pills legible at tiny search thumbnail sizes.
  - Pure opaque sRGB PNGs (zero alpha channel).
"""
import argparse
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent

# (filename, uppercase kicker pill, 2-line big bold serif headline)
SHOTS = [
    ("01_swipe_drag.png", "COZY FOLK CROSS-STITCH", ("Swipe Diagonals", "to Lock Stitches")),
    ("02_variegated.png", "VARIEGATED FLOSS", ("Multi-Tone Thread", "Flips Your Gradient")),
    ("03_beads.png", "TACTILE CRAFT LOGIC", ("Cutwork, Pins & Beads", "Four Folk Mechanics")),
    ("04_mirror_4x.png", "4-WAY SYMMETRY", ("Stitch Grand Stars", "with Four Needles")),
    ("05_collections.png", "308 UNIQUE PATTERNS", ("14 World Heritage", "Embroidery Books")),
    ("06_victory.png", "100% FREE & OFFLINE", ("No Ads, No Timers", "Authentic Folk Lore")),
]


def load_bold(font_path: Path, size: int, weight: int = 700):
    f = ImageFont.truetype(str(font_path), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def make_backdrop(w: int, h: int, oak_src: Image.Image) -> Image.Image:
    ow, oh = oak_src.size
    sc = max(w / ow, h / oh)
    bg = oak_src.resize((int(ow * sc) + 2, int(oh * sc) + 2), Image.Resampling.LANCZOS)
    cx, cy = (bg.width - w) // 2, (bg.height - h) // 2
    bg = bg.crop((cx, cy, cx + w, cy + h)).convert("RGBA")
    # Warm pressed-linen wash for crisp high-contrast dark ink typography
    wash = Image.new("RGBA", (w, h), (250, 244, 232, 165))
    return Image.alpha_composite(bg, wash)


def compose_one(
    raw_img: Image.Image,
    out_w: int,
    out_h: int,
    kicker: str,
    headline_lines: tuple[str, str],
    oak_src: Image.Image,
    is_ipad: bool,
) -> Image.Image:
    canvas = make_backdrop(out_w, out_h, oak_src)
    d = ImageDraw.Draw(canvas)

    # Large thumbnail-legible typography
    k_sz = int(out_w * (0.032 if is_ipad else 0.039))
    h_sz = int(out_w * (0.068 if is_ipad else 0.088))
    f_kicker = load_bold(ROOT / "assets/fonts/Nunito-Bold.ttf", k_sz, 800)
    f_head = load_bold(ROOT / "assets/fonts/Lora-Bold.ttf", h_sz, 700)

    # 1. Crimson-stitched kicker pill at top
    k_y = int(out_h * (0.046 if is_ipad else 0.044))
    k_bbox = d.textbbox((0, 0), kicker, font=f_kicker)
    kw = k_bbox[2] - k_bbox[0]
    kh = k_bbox[3] - k_bbox[1]
    pad_x = int(k_sz * 0.85)
    pad_y = int(k_sz * 0.42)
    pill_box = [
        out_w // 2 - kw // 2 - pad_x,
        k_y - kh // 2 - pad_y,
        out_w // 2 + kw // 2 + pad_x,
        k_y + kh // 2 + pad_y,
    ]
    d.rounded_rectangle(
        pill_box,
        radius=(pill_box[3] - pill_box[1]) // 2,
        fill=(164, 34, 29, 255),
    )
    d.text((out_w // 2, k_y), kicker, font=f_kicker, fill=(255, 250, 240, 255), anchor="mm")

    # 2. Large 2-line Lora Bold headline
    line_gap = int(h_sz * 1.14)
    h1_y = pill_box[3] + int(h_sz * 0.92)
    h2_y = h1_y + line_gap
    d.text((out_w // 2, h1_y), headline_lines[0], font=f_head, fill=(38, 25, 18, 255), anchor="mm")
    d.text((out_w // 2, h2_y), headline_lines[1], font=f_head, fill=(38, 25, 18, 255), anchor="mm")

    # 3. Clean frameless rounded UI showcase (zero fake hardware bezel, large readable game canvas)
    avail_top = h2_y + int(h_sz * 0.88)
    avail_bottom = out_h - int(out_h * (0.024 if is_ipad else 0.022))
    avail_h = avail_bottom - avail_top
    avail_w = int(out_w * (0.88 if is_ipad else 0.89))

    rw, rh = raw_img.size
    fit_scale = min(avail_w / rw, avail_h / rh)
    fw, fh = int(rw * fit_scale), int(rh * fit_scale)
    fx = (out_w - fw) // 2
    fy_box = avail_top + (avail_h - fh) // 2

    rad = max(36, int(out_w * (0.030 if is_ipad else 0.048)))

    # Soft grounded ambient shadow (no heavy bezel)
    sh = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sh_off = max(14, int(out_w * 0.014))
    sd.rounded_rectangle(
        [fx, fy_box + sh_off, fx + fw, fy_box + fh + sh_off],
        radius=rad,
        fill=(38, 24, 14, 78),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(max(20, int(out_w * 0.024))))
    canvas = Image.alpha_composite(canvas, sh)

    # Paste rounded game UI cleanly
    resized = raw_img.resize((fw, fh), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, fw, fh], radius=rad, fill=255)
    canvas.paste(resized, (fx, fy_box), mask)

    # Subtle 3px warm hairline edge so the UI separates cleanly from the linen backdrop
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(
        [fx, fy_box, fx + fw, fy_box + fh],
        radius=rad,
        outline=(128, 98, 70, 115),
        width=max(2, int(out_w * 0.0025)),
    )
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", required=True, help="Directory containing iphone69/, phone/, and ipad/ raw captures")
    args = ap.parse_args()
    raw_root = Path(args.raw_dir)
    oak_src = Image.open(ROOT / "assets/textures/oak_table.jpg").convert("RGBA")

    targets = [
        ("phone", 1080, 1920, ROOT / "store/google_play/screenshots_phone_1080x1920", False),
        ("iphone69", 1320, 2868, ROOT / "store/app_store/screenshots_iphone_6_9_1320x2868", False),
        ("iphone_duo", 2007, 2853, ROOT / "store/app_store/screenshots_iphone_duo_2007x2853", True),
        ("ipad", 2064, 2752, ROOT / "store/app_store/screenshots_ipad_13_2064x2752", True),
    ]

    for src_sub, w, h, out_dir, is_ipad in targets:
        os.makedirs(out_dir, exist_ok=True)
        # Remove obsolete filenames (e.g. old 01_title.png)
        expected = {fname for fname, _, _ in SHOTS}
        for old in out_dir.glob("*.png"):
            if old.name not in expected:
                old.unlink()
        for fname, kicker, headline in SHOTS:
            raw_img = Image.open(raw_root / src_sub / fname)
            out_img = compose_one(raw_img, w, h, kicker, headline, oak_src, is_ipad)
            out_path = out_dir / fname
            out_img.save(out_path, "PNG", optimize=True)
        print(f"Composed 6 store screenshots ({w}x{h}) -> {out_dir}")


if __name__ == "__main__":
    main()
