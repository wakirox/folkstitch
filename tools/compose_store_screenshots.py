#!/usr/bin/env python3
"""
Composes studio-framed, captioned App Store (iPhone 6.9" & iPad 13") and Google Play (Phone 16:9)
screenshots from live Godot captures using Folkstitch's actual oak texture and Lora/Nunito fonts.
"""
import argparse
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent

SHOTS = [
    ("01_title.png", "Cozy World Folk Embroidery", "128 unique cross-stitch puzzles · 100% free & offline"),
    ("02_swipe_drag.png", "Swipe Diagonals to Lock X's", "Tactile linen hoops, maple bobbins & brass needle"),
    ("03_variegated.png", "Variegated Multi-Tone Floss", "Swipe direction flips the color gradient"),
    ("04_beads.png", "Gold Beads & Twin Mirrors", "Cross rival dyes on beads & stitch 4-way stars"),
    ("05_collections.png", "10 World Heritage Books", "Romania, Japan, Norway, Ukraine, Peru, Greece & more"),
    ("06_victory.png", "Discover Authentic Folk Lore", "Daily Star challenges · Zero ads · Open source"),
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
    # Warm pressed-linen wash for high contrast headlines
    wash = Image.new("RGBA", (w, h), (249, 242, 228, 138))
    return Image.alpha_composite(bg, wash)


def compose_one(raw_img: Image.Image, out_w: int, out_h: int, headline: str, sub: str, oak_src: Image.Image, is_ipad: bool) -> Image.Image:
    canvas = make_backdrop(out_w, out_h, oak_src)
    d = ImageDraw.Draw(canvas)

    # Scale typography proportionally to output width
    h_sz = int(out_w * (0.056 if is_ipad else 0.068))
    s_sz = int(out_w * (0.028 if is_ipad else 0.034))
    f_head = load_bold(ROOT / "assets/fonts/Lora-Bold.ttf", h_sz, 700)
    f_sub = load_bold(ROOT / "assets/fonts/Nunito-Bold.ttf", s_sz, 700)

    # Top header block
    top_y = int(out_h * (0.065 if is_ipad else 0.062))
    d.text((out_w // 2, top_y), headline, font=f_head, fill=(44, 30, 22, 255), anchor="mm")

    # Subtle crimson/gold / / X \ \ flourish between headline & subtitle
    fy = top_y + int(h_sz * 0.88)
    step = int(out_w * 0.026)
    arm = max(6, int(out_w * 0.008))
    lw = max(3, int(out_w * 0.0042))
    for mult, kind, col in [(-2, "/", (168, 35, 30)), (-1, "/", (168, 35, 30)), (0, "X", (201, 143, 35)), (1, "\\", (168, 35, 30)), (2, "\\", (168, 35, 30))]:
        x0 = out_w // 2 + mult * step
        if kind in ("/", "X"):
            d.line([(x0 - arm, fy + arm), (x0 + arm, fy - arm)], fill=col, width=lw)
        if kind in ("\\", "X"):
            d.line([(x0 - arm, fy - arm), (x0 + arm, fy + arm)], fill=col, width=lw)

    sub_y = fy + int(s_sz * 1.35)
    d.text((out_w // 2, sub_y), sub, font=f_sub, fill=(84, 62, 46, 255), anchor="mm")

    # Fit raw game capture cleanly inside walnut-trimmed rounded device frame below header
    avail_top = sub_y + int(out_h * 0.036)
    avail_bottom = out_h - int(out_h * 0.038)
    avail_h = avail_bottom - avail_top
    avail_w = int(out_w * (0.84 if is_ipad else 0.82))

    rw, rh = raw_img.size
    fit_scale = min(avail_w / rw, avail_h / rh)
    fw, fh = int(rw * fit_scale), int(rh * fit_scale)
    fx = (out_w - fw) // 2
    fy_box = avail_top + (avail_h - fh) // 2

    bezel = max(12, int(out_w * 0.015))
    rad = max(34, int(out_w * 0.046))

    # Soft grounded shadow behind device frame
    sh = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle(
        [fx - bezel, fy_box - bezel + int(bezel * 0.9), fx + fw + bezel, fy_box + fh + bezel + int(bezel * 0.9)],
        radius=rad + bezel // 2,
        fill=(38, 24, 14, 95),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(max(16, int(out_w * 0.022))))
    canvas = Image.alpha_composite(canvas, sh)

    # Dark walnut frame + subtle gold rim
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(
        [fx - bezel, fy_box - bezel, fx + fw + bezel, fy_box + fh + bezel],
        radius=rad + bezel // 2,
        fill=(56, 38, 28, 255),
        outline=(201, 152, 66, 230),
        width=max(3, int(out_w * 0.003)),
    )

    # Clip raw capture to rounded screen corners
    resized = raw_img.resize((fw, fh), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, fw, fh], radius=rad, fill=255)
    canvas.paste(resized, (fx, fy_box), mask)
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", required=True, help="Directory containing phone/ and ipad/ raw captures")
    args = ap.parse_args()
    raw_root = Path(args.raw_dir)
    oak_src = Image.open(ROOT / "assets/textures/oak_table.jpg").convert("RGBA")

    targets = [
        ("phone", 1080, 1920, ROOT / "store/google_play/screenshots_phone_1080x1920", False),
        ("phone", 1320, 2868, ROOT / "store/app_store/screenshots_iphone_6_9_1320x2868", False),
        ("ipad", 2064, 2752, ROOT / "store/app_store/screenshots_ipad_13_2064x2752", True),
    ]

    for src_sub, w, h, out_dir, is_ipad in targets:
        os.makedirs(out_dir, exist_ok=True)
        for fname, head, sub in SHOTS:
            raw_img = Image.open(raw_root / src_sub / fname)
            out_img = compose_one(raw_img, w, h, head, sub, oak_src, is_ipad)
            out_path = out_dir / fname
            out_img.save(out_path, "PNG", optimize=True)
        print(f"Composed 6 store screenshots ({w}x{h}) -> {out_dir}")


if __name__ == "__main__":
    main()
