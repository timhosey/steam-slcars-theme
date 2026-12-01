#!/usr/bin/env python3
"""
SLCARS — generate the default background image.

The Custom Background patch needs a file that exists at the path its
image-picker names, or CSS Loader refuses the theme with
"Image Picker specified image does not exist".

Deliberately dark. This sits behind the whole UI, so anything with real
brightness in it makes the LCARS plates unreadable. Nothing here exceeds
about 18% luminance except the stars themselves, which are tiny.

    python3 SLCARS/tools/make-starfield.py

Writes SLCARS/backgrounds/starfield.jpg (deterministic — same seed,
same image, so regenerating never produces a spurious diff).
"""

import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 1920, 1200
SEED = 1701

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "backgrounds", "starfield.jpg")


def main() -> None:
    rng = random.Random(SEED)

    # ── base: not pure black. A near-black with a blue bias reads as
    #    space; pure #000 reads as a dead panel.
    img = Image.new("RGB", (W, H), (3, 4, 9))

    # ── nebula: a few wide, very dim blobs blurred into the base.
    neb = Image.new("RGB", (W, H), (0, 0, 0))
    nd = ImageDraw.Draw(neb)
    clouds = [
        (0.24, 0.30, 0.46, (26, 18, 44)),   # mauve, upper left
        (0.72, 0.62, 0.52, (10, 26, 46)),   # blue, lower right
        (0.50, 0.16, 0.34, (34, 20, 14)),   # faint amber, top
    ]
    for cx, cy, cr, colour in clouds:
        x, y = cx * W, cy * H
        r = cr * W
        # stack a few ellipses so the blur has something to work with
        for i in range(9):
            f = 1.0 - i / 9.0
            rr = r * f
            jx = x + rng.uniform(-r, r) * 0.22
            jy = y + rng.uniform(-r, r) * 0.22
            nd.ellipse([jx - rr, jy - rr * 0.68, jx + rr, jy + rr * 0.68],
                       fill=tuple(int(c * f) for c in colour))
    neb = neb.filter(ImageFilter.GaussianBlur(W // 11))
    # additive — the clouds light the base up, they don't replace it
    img = ImageChops.add(img, neb)

    d = ImageDraw.Draw(img)

    # ── dust: a dense field of barely-visible pinpricks. This is what
    #    stops the background looking like three blurred circles.
    for _ in range(5200):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        v = rng.randint(26, 64)
        d.point((x, y), fill=(v, v, int(v * 1.12)))

    # ── stars: brightness follows a power law, so most are dim and a
    #    handful are bright, the way a real field looks.
    palette = [
        (255, 255, 255),
        (255, 246, 228),   # warm
        (226, 236, 255),   # cool
        (255, 228, 206),
    ]
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        mag = rng.random() ** 3.2            # skew hard toward dim
        v = 70 + mag * 185
        tint = rng.choice(palette)
        col = tuple(min(255, int(c * v / 255)) for c in tint)
        r = 0.5 + mag * 1.9
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    # ── a few bright ones with a soft bloom and cross flare
    for _ in range(14):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        tint = rng.choice(palette)
        arm = rng.uniform(7, 17)

        glow = Image.new("RGB", (W, H), (0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gr = arm * 0.52
        gd.ellipse([x - gr, y - gr, x + gr, y + gr],
                   fill=tuple(int(c * 0.40) for c in tint))
        glow = glow.filter(ImageFilter.GaussianBlur(arm * 0.42))
        img = ImageChops.add(img, glow)

        d = ImageDraw.Draw(img)
        faint = tuple(int(c * 0.30) for c in tint)
        d.line([x - arm, y, x + arm, y], fill=faint)
        d.line([x, y - arm * 0.72, x, y + arm * 0.72], fill=faint)
        d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=tint)

    # ── vignette: pull the corners down so the rail and elbow plates,
    #    which sit at the edges, always have a dark ground behind them.
    # Mask is bright in the middle and falls to ~0.3 at the corners;
    # multiplying by it dims the edges without clipping them to black.
    vig = Image.new("L", (W, H), 76)
    vd = ImageDraw.Draw(vig)
    steps = 56
    for i in range(steps):
        f = i / steps
        inset_x = f * W * 0.60
        inset_y = f * H * 0.60
        vd.ellipse([inset_x - W * 0.12, inset_y - H * 0.12,
                    W - inset_x + W * 0.12, H - inset_y + H * 0.12],
                   fill=int(76 + 179 * f ** 0.85))
    vig = vig.filter(ImageFilter.GaussianBlur(W // 16))
    img = ImageChops.multiply(img, Image.merge("RGB", (vig, vig, vig)))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "JPEG", quality=88, optimize=True, progressive=True)

    kb = os.path.getsize(OUT) / 1024
    print(f"wrote {os.path.normpath(OUT)}  {W}x{H}  {kb:.0f} KB")


if __name__ == "__main__":
    main()
