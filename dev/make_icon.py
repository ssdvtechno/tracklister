"""Draws assets/icon.png (1024px) and derives icon.icns (macOS) and icon.ico (Windows)."""

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent / "assets"
S = 4096  # supersample, then downscale for smooth edges


def _circle(d: ImageDraw.ImageDraw, c: float, r: float, **kw) -> None:
    d.ellipse([c - r, c - r, c + r, c + r], **kw)


def draw() -> Image.Image:
    """A green vinyl record on a dark rounded square."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    pad = int(S * 0.09)
    # dark vertical gradient squircle
    grad = Image.new("RGBA", (S, S))
    gd = ImageDraw.Draw(grad)
    top, bottom = (40, 40, 44), (14, 14, 16)
    for y in range(S):
        t = y / S
        gd.line([(0, y), (S, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([pad, pad, S - pad, S - pad], radius=int(S * 0.2), fill=255)
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)
    c, green, groove = S / 2, (30, 215, 96, 255), (18, 160, 70, 255)
    _circle(d, c, S * 0.31, fill=green)  # record
    for r in (0.26, 0.21):  # two grooves, few enough to stay crisp at 16 px
        _circle(d, c, S * r, outline=groove, width=int(S * 0.012))
    _circle(d, c, S * 0.115, fill=(14, 14, 16, 255))  # label
    _circle(d, c, S * 0.03, fill=green)  # spindle hole
    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    ROOT.mkdir(exist_ok=True)
    icon = draw()
    icon.save(ROOT / "icon.png")
    icon.save(ROOT / "icon.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    if sys.platform == "darwin":
        iconset = ROOT / "icon.iconset"
        iconset.mkdir(exist_ok=True)
        for s in (16, 32, 128, 256, 512):
            icon.resize((s, s), Image.LANCZOS).save(iconset / f"icon_{s}x{s}.png")
            icon.resize((s * 2, s * 2), Image.LANCZOS).save(iconset / f"icon_{s}x{s}@2x.png")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(ROOT / "icon.icns")], check=True)
        for f in iconset.iterdir():
            f.unlink()
        iconset.rmdir()


if __name__ == "__main__":
    main()
