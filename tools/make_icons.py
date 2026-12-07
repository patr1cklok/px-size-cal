#!/usr/bin/env python3
"""Generate the PWA icon set (PNG) for PX Cal.

Run from the repo root:  python3 tools/make_icons.py
Requires Pillow (pip install pillow).
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "icons"
S = 1024

BG = "#0d1117"
BAR_COLORS = ["#1f6feb", "#2f81f7", "#58a6ff", "#a5d6ff"]
BAR_COUNT = len(BAR_COLORS)
BAR_W = 88
BAR_GAP = 52
BASE_Y = 782
BAR_HEIGHTS = [200, 330, 460, 590]


def base_canvas() -> Image.Image:
    """Dark background with a soft blue glow at the bottom."""
    img = Image.new("RGBA", (S, S), BG)

    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(
        [S // 2 - 360, BASE_Y - 330, S // 2 + 360, BASE_Y + 300],
        fill=(47, 129, 247, 78),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(190))
    return Image.alpha_composite(img, glow)


def content_layer() -> Image.Image:
    """Bars + baseline on a transparent canvas (centered, unscaled)."""
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    group_w = BAR_COUNT * BAR_W + (BAR_COUNT - 1) * BAR_GAP
    x = (S - group_w) / 2

    for i, (color, height) in enumerate(zip(BAR_COLORS, BAR_HEIGHTS)):
        left = x + i * (BAR_W + BAR_GAP)
        top = BASE_Y - height
        d.rounded_rectangle(
            [left, top, left + BAR_W, BASE_Y],
            radius=BAR_W / 2,
            fill=color,
        )

    # subtle baseline
    d.rounded_rectangle(
        [x - 56, BASE_Y + 26, x + group_w + 56, BASE_Y + 34],
        radius=4,
        fill=(230, 237, 243, 46),
    )
    return layer


def scale_about(img: Image.Image, factor: float, cx: float, cy: float) -> Image.Image:
    """Scale a transparent layer about a point, keeping the canvas size."""
    scaled = img.resize(
        (int(S * factor), int(S * factor)), Image.LANCZOS
    )
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ox = int(cx - cx * factor)
    oy = int(cy - cy * factor)
    canvas.alpha_composite(scaled, (ox, oy))
    return canvas


def build(content_scale: float) -> Image.Image:
    canvas = base_canvas()
    layer = content_layer()

    if content_scale != 1.0:
        # centre of the bar group (bars are x-centered; visually centred on the mass)
        layer = scale_about(layer, content_scale, S / 2, (BASE_Y - 590 / 2))

    return Image.alpha_composite(canvas, layer).convert("RGB")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    full = build(1.0)
    maskable = build(0.80)

    for name, image, size in [
        ("icon-512.png", full, 512),
        ("icon-192.png", full, 192),
        ("icon-maskable-512.png", maskable, 512),
        ("apple-touch-icon.png", full, 180),
    ]:
        image.resize((size, size), Image.LANCZOS).save(OUT / name, optimize=True)
        print(f"wrote {OUT / name}")

    full.resize((32, 32), Image.LANCZOS).save(OUT / "favicon-32.png", optimize=True)
    print(f"wrote {OUT / 'favicon-32.png'}")


if __name__ == "__main__":
    main()
