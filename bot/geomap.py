"""Satellite-map backgrounds for the World Geography Quiz (NASA Blue Marble, public domain).

The map is equirectangular (5400 x 2700 px = 360 x 180 degrees, 15 px per degree). A "camera" is a centre
(lon, lat) and a crop width in map pixels; the crop is portrait (same shape as the video) and is scaled up.
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFilter

MAP_FILE = pathlib.Path(__file__).resolve().parents[1] / "data" / "blue_marble_july.jpg"
PX = 15.0      # map pixels per degree
PAD = 2000     # copy of the map on each side, so the camera can cross the date line
_MAP = None
_SHADE = {}


def _map():
    global _MAP
    if _MAP is None:
        m = Image.open(MAP_FILE).convert("RGB")
        w, h = m.size
        big = Image.new("RGB", (w + 2 * PAD, h))
        big.paste(m.crop((w - PAD, 0, w, h)), (0, 0))
        big.paste(m, (PAD, 0))
        big.paste(m.crop((0, 0, PAD, h)), (PAD + w, 0))
        _MAP = big
    return _MAP


def to_px(lon, lat):
    return PAD + (lon + 180.0) * PX, (90.0 - lat) * PX


def zoom_for(area_km2):
    """Crop width (map px) that shows a country of this size with its neighbours around it."""
    ext = math.sqrt(max(area_km2, 1.0)) / 111.0  # rough size in degrees
    return max(330.0, min(1050.0, ext * PX * 2.8))


def camera_rect(cam, W, H, focus_y):
    """(left, top, width, height) of the map crop. The camera centre sits at focus_y (0-1) of the frame."""
    lon, lat, cw = cam
    ch = cw * H / W
    if ch > 2650:
        ch, cw = 2650.0, 2650.0 * W / H
    x, y = to_px(lon, lat)
    top = min(max(y - ch * focus_y, 0.0), 2700.0 - ch)
    left = x - cw / 2
    return left, top, cw, ch


def frame(cam, W, H, focus_y):
    left, top, cw, ch = camera_rect(cam, W, H, focus_y)
    m = _map()
    left = min(max(left, 0.0), m.width - cw)
    img = m.resize((W, H), Image.BILINEAR, box=(left, top, left + cw, top + ch))
    if (W, H) not in _SHADE:  # darker at the top and bottom, where the question and answers are
        sh = Image.new("L", (1, H))
        for y in range(H):
            k = y / H
            a = 150 if k < 0.30 else (150 - (k - 0.30) / 0.08 * 150 if k < 0.38 else
                                       (0 if k < 0.52 else min(170, (k - 0.52) / 0.08 * 170)))
            sh.putpixel((0, y), int(max(0, a)))
        _SHADE[(W, H)] = sh.resize((W, H))
    dark = Image.new("RGB", (W, H), (4, 10, 28))
    img.paste(dark, (0, 0), _SHADE[(W, H)])
    return img, (left, top, cw, ch)


def screen_pos(lon, lat, rect, W, H):
    left, top, cw, ch = rect
    x, y = to_px(lon, lat)
    for shift in (0.0, -5400.0, 5400.0):  # nearest copy across the date line
        sx = (x + shift - left) / cw * W
        if -W * 0.5 < sx < W * 1.5:
            return sx, (y - top) / ch * H
    return (x - left) / cw * W, (y - top) / ch * H


def mix(a, b, k):
    """Camera halfway between a and b (k 0-1), going the short way round the world."""
    dl = (b[0] - a[0] + 540.0) % 360.0 - 180.0
    return (a[0] + dl * k, a[1] + (b[1] - a[1]) * k, a[2] * (b[2] / a[2]) ** k)


def pin(img, x, y, t, scale, color=(239, 68, 68)):
    """Pulsing map pin at (x, y)."""
    d = ImageDraw.Draw(img, "RGBA")
    r = 34 * scale
    pr = r * (1.6 + 1.4 * ((t * 1.2) % 1.0))
    al = int(170 * (1 - (t * 1.2) % 1.0))
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=color + (al,), width=max(2, int(8 * scale)))
    d.ellipse([x - r - 8 * scale, y - r - 8 * scale, x + r + 8 * scale, y + r + 8 * scale], fill=(255, 255, 255, 255))
    d.ellipse([x - r, y - r, x + r, y + r], fill=color + (255,))
