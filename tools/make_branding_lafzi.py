"""Profile picture (800x800) and banner (2560x1440) for the Quran Lafzi Tarjuma channel.
Drawn only with shapes and the repo's Poppins font (no pictures, no copyrighted art, no Arabic text).

usage: python tools/make_branding_lafzi.py [out_dir]     (default docs/qaida-switch)
"""
import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "qaida-switch"
GREEN_TOP, GREEN_BOT, GOLD, CREAM = (8, 84, 62), (2, 26, 20), (234, 196, 88), (255, 250, 236)


def font(size, weight="Black"):
    return ImageFont.truetype(str(ROOT / "fonts" / f"Poppins-{weight}.ttf"), size)


def gradient(w, h):
    g = Image.new("RGB", (1, 256))
    for y in range(256):
        t = y / 255
        g.putpixel((0, y), tuple(int(GREEN_TOP[i] + (GREEN_BOT[i] - GREEN_TOP[i]) * t) for i in range(3)))
    return g.resize((w, h), Image.BICUBIC).convert("RGBA")


def star(d, cx, cy, r, fill=None, outline=None, width=1):
    """8-pointed star (two overlapping squares), a common geometric motif."""
    pts = []
    for k in range(16):
        a = math.pi / 8 * k - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.72
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=width)


def pattern(img, step, alpha):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for y in range(-step, img.height + step, step):
        for x in range(-step, img.width + step, step):
            off = step // 2 if (y // step) % 2 else 0
            star(d, x + off, y, step * 0.32, outline=GOLD + (alpha,), width=max(2, step // 60))
    return Image.alpha_composite(img, lay)


def glow(img, cx, cy, r, a=90):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD + (a,))
    return Image.alpha_composite(img, lay.filter(ImageFilter.GaussianBlur(r // 3)))


def book(d, cx, cy, w):
    """Open book on a stand, drawn with polygons."""
    h = w * 0.55
    # pages
    for side in (-1, 1):
        outer = cx + side * w / 2
        d.polygon([(cx, cy - h * 0.30), (outer, cy - h * 0.48), (outer, cy + h * 0.32), (cx, cy + h * 0.50)],
                  fill=CREAM, outline=GOLD, width=max(3, int(w / 60)))
        for k in range(1, 5):  # text lines
            t = k / 5
            x1, x2 = cx + side * w * 0.07, outer - side * w * 0.06
            y1 = cy - h * 0.30 + t * h * 0.72
            y2 = cy - h * 0.48 + t * h * 0.72
            d.line([(x1, y1), (x2, y2)], fill=(60, 110, 90), width=max(2, int(w / 70)))
    d.line([(cx, cy - h * 0.30), (cx, cy + h * 0.50)], fill=GOLD, width=max(4, int(w / 40)))
    # stand (rehal)
    d.polygon([(cx - w * 0.42, cy + h * 0.62), (cx + w * 0.42, cy + h * 0.62), (cx + w * 0.30, cy + h * 0.78),
               (cx - w * 0.30, cy + h * 0.78)], fill=GOLD)


def center_text(d, text, cx, y, size, fill, weight="Black", stroke=0):
    f = font(size, weight)
    w = d.textlength(text, font=f)
    d.text((cx - w / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


def icon(path):
    s = 800
    img = pattern(gradient(s, s), 200, 40)
    img = glow(img, s // 2, int(s * 0.40), 260)
    d = ImageDraw.Draw(img)
    d.ellipse([18, 18, s - 18, s - 18], outline=GOLD + (255,), width=14)
    book(d, s / 2, s * 0.36, 400)
    center_text(d, "QURAN", s / 2, s * 0.56, 118, CREAM, stroke=4)
    center_text(d, "LAFZI TARJUMA", s / 2, s * 0.73, 62, GOLD, stroke=3)
    img.convert("RGB").save(path)


def banner(path):
    w, h = 2560, 1440
    img = pattern(gradient(w, h), 240, 34)
    img = glow(img, w // 2, h // 2, 600, 60)
    d = ImageDraw.Draw(img)
    # everything important inside YouTube's safe area (1546x423, centred)
    book(d, w / 2 - 670, h / 2 - 30, 190)
    star(d, w / 2 + 670, h / 2 - 10, 85, fill=GOLD + (255,))
    star(d, w / 2 + 670, h / 2 - 10, 52, fill=GREEN_TOP + (255,))
    center_text(d, "QURAN LAFZI TARJUMA", w / 2, h / 2 - 140, 90, CREAM, stroke=5)
    center_text(d, "Har lafz ka Urdu matlab  •  Word by Word", w / 2, h / 2 - 12, 44, GOLD, weight="ExtraBold")
    center_text(d, "Roz nayi ayat", w / 2, h / 2 + 60, 40, (230, 230, 230), weight="SemiBold")
    img.convert("RGB").save(path)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    icon(OUT / "icon.png")
    banner(OUT / "banner.png")
    print("saved", OUT / "icon.png", OUT / "banner.png")
