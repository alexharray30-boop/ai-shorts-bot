"""Islamic Urdu Shorts (Khurram Shahzad channel): Allah ke 99 Naam and Masnoon Duaen.

Rules: Arabic is drawn with a real text-shaping engine (raqm) or the video is NOT made; the voice reads
only Urdu (no synthetic recitation of Arabic); no music; no pictures of people.
"""
import glob
import os
import random
import re
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, features

import kids
import json
import pathlib

from deen_content import DUAS, NAMES

# Arabic for duas comes ONLY from bot/deen_verified.json (built by tools/build_deen_verified.py from the
# Quran text on quran.com and from Hisn al-Muslim). A dua that is not in that file is never shown.
VERIFIED = json.loads((pathlib.Path(__file__).with_name("deen_verified.json")).read_text(encoding="utf-8"))
OK_DUAS = sorted(int(k) for k in VERIFIED["duas"])

M = None
VOICE = "ur-PK-AsadNeural"
PALETTES = [  # top, bottom, accent (gold)
    ((6, 78, 59), (2, 24, 18), (234, 196, 88)),
    ((15, 40, 71), (3, 9, 26), (234, 196, 88)),
    ((40, 30, 80), (10, 8, 30), (234, 196, 88)),
    ((19, 78, 74), (3, 26, 28), (234, 196, 88)),
]
HARAKAT = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")
AR_FONTS = [os.getenv("ARABIC_FONT", "")] + sorted(glob.glob("/usr/share/fonts/**/Amiri-Regular.ttf", recursive=True)) \
    + sorted(glob.glob("/usr/share/fonts/**/NotoNaskhArabic-Regular.ttf", recursive=True)) \
    + ["C:/Windows/Fonts/trado.ttf", "C:/Windows/Fonts/arial.ttf"]


def make(main_module):
    global M
    M = main_module
    kids.M = main_module
    kids.STYLE.update(voice=VOICE)
    return pick


# ------------------------------------------------------------------ text helpers
def _ar_font(size):
    path = next((p for p in AR_FONTS if p and os.path.exists(p)), None)
    if not path:
        raise RuntimeError("no Arabic font found")
    if features.check("raqm"):
        return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM), True
    if os.getenv("DEEN_ALLOW_NO_RAQM") == "1":  # local layout preview only, Arabic will look wrong
        return ImageFont.truetype(path, size), False
    raise RuntimeError("Arabic text shaping (raqm) is not available - refusing to render broken Arabic")


def _pango_block(text, w, h, start, color):
    """Arabic via Pango (HarfBuzz): correct joining AND correct placement of every zer, zabar, pesh."""
    hexcol = "#%02x%02x%02x" % tuple(color[:3])
    size = start
    with tempfile.TemporaryDirectory() as td:
        while True:
            out = os.path.join(td, f"a{size}.png")
            subprocess.run(["pango-view", "--no-display", "-q", f"--output={out}", f"--font=Noto Naskh Arabic {size}",
                            "--dpi=72", f"--width={w}", "--wrap=word", "--align=center", "--rtl",
                            "--background=transparent", f"--foreground={hexcol}", "--margin=0",
                            "--line-spacing=1.05", f"--text={text}"], check=True)
            img = Image.open(out).convert("RGBA")
            if img.height <= h or size <= M.S(70):
                return img
            size = int(size * 0.92)


def arabic_block(text, w, h, start, color):
    """Transparent layer with centred, correctly shaped right-to-left Arabic, wrapped to fit."""
    if shutil.which("pango-view"):
        return _pango_block(text, w, h, start, color)
    if os.getenv("DEEN_ALLOW_NO_RAQM") != "1":
        raise RuntimeError("pango-view is missing - refusing to render Arabic with misplaced harakat")
    size = start
    while True:
        f, raqm = _ar_font(size)
        kw = {"direction": "rtl", "language": "ar"} if raqm else {}
        lines, cur = [], ""
        for word in text.split():
            test = (cur + " " + word).strip()
            if cur and f.getlength(test, **kw) > w:
                lines.append(cur)
                cur = word
            else:
                cur = test
        lines.append(cur)
        lh = int(size * 1.75)
        if len(lines) * lh <= h or size <= M.S(70):
            break
        size = int(size * 0.92)
    img = Image.new("RGBA", (w, max(lh * len(lines), lh)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k, ln in enumerate(lines):
        d.text((w / 2, k * lh + lh / 2), ln, font=f, fill=color, anchor="mm", **kw)
    return img


def latin_block(text, w, h, start, color, weight="ExtraBold", stroke=0):
    f, lines, size = M.fit_text(text, w, h, start, weight=weight)
    img = Image.new("RGBA", (w, int(len(lines) * size * 1.18) + M.S(20)), (0, 0, 0, 0))
    M.draw_center_lines(img, lines, f, size, 0, color, stroke=stroke, stroke_fill=(0, 0, 0))
    return img


def card(layer, w, fill, pad_y):
    c, pad = M.rounded_card(w, layer.height + pad_y * 2, M.S(70), fill)
    c.paste(layer, (pad + (w - layer.width) // 2, pad + pad_y), layer)
    return c


def header(text, icon_code, workdir):
    ban = kids.text_banner(text, M.S(120), (255, 255, 255), (20, 40, 30))
    icon = kids.emoji(icon_code, M.S(200), workdir)
    out = Image.new("RGBA", (ban.width + icon.width + M.S(20), max(ban.height, icon.height)), (0, 0, 0, 0))
    out.paste(icon, (0, (out.height - icon.height) // 2), icon)
    out.paste(ban, (icon.width + M.S(20), (out.height - ban.height) // 2), ban)
    return out


def plain(ar):
    return HARAKAT.sub("", ar).replace("ٱ", "ا")


# ------------------------------------------------------------------ video
class Quiet(kids.Scene):
    """No music bed and no sound effects: only the Urdu voice."""

    def mix(self, silent, final_path):
        cmd = [M.FFMPEG, "-y", "-i", str(silent)]
        fc, labels = [], []
        for i, (src, at, vol) in enumerate(self.events):
            cmd += ["-i", str(src)]
            ms = int(at * 1000)
            fc.append(f"[{i + 1}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume={vol}[e{i}]")
            labels.append(f"[e{i}]")
        cmd += ["-f", "lavfi", "-t", str(M.D), "-i", "anullsrc=r=44100:cl=stereo"]
        labels.append(f"[{len(self.events) + 1}:a]")
        fc.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=longest:normalize=0,"
                  f"alimiter=limit=0.95,atrim=0:{M.D}[aout]")
        cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]", "-t", str(M.D),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final_path)]
        M.run(cmd)


def render(workdir, final, head_text, icon, sub, arabic, ar_size, translit, label, meaning, source, voice_lines,
           cta=True, mean_idx=-2, pal=None, tail=2.6, meaning_urdu=False, cta_text="Share karein  •  Subscribe karein"):
    pal = pal or random.choice(PALETTES)
    gold = pal[2]
    M.D = 30.0  # temporary; set from the voice below
    sc = Quiet(workdir, pal)
    t, starts = 0.6, []
    for k, line in enumerate(voice_lines):
        starts.append(t)
        dur = sc.say(line, t, f"v{k}", max_len=14.0, vol=1.9) or 1.5
        t += dur + 0.55
    M.D = round(max(t + tail, 12.0 if cta else 4.0), 2)
    cta_t = M.D - 2.6 if cta else M.D + 99

    W = M.W - M.S(240)
    head = header(head_text, icon, workdir)
    subl = latin_block(sub, W, M.S(330), M.S(120), (255, 255, 255), weight="Black", stroke=M.S(6))
    ar = card(arabic_block(arabic, W - M.S(160), M.S(1050), ar_size, (18, 52, 38)), W, (255, 250, 236, 255), M.S(70))
    tr = latin_block(translit, W - M.S(40), M.S(380), M.S(92), gold, weight="SemiBold")
    lab = latin_block(label, W, M.S(140), M.S(90), gold, weight="Black")
    # Urdu meaning (Quran translation) is drawn with the Arabic/Urdu shaping engine, Roman text with the Latin font
    mean_layer = (arabic_block(meaning, W - M.S(160), M.S(820), M.S(104), (255, 255, 255)) if meaning_urdu
                  else latin_block(meaning, W - M.S(160), M.S(820), M.S(118), (255, 255, 255)))
    mean = card(mean_layer, W, (0, 0, 0, 120), M.S(60))
    src = latin_block(source, W, M.S(120), M.S(72), (230, 230, 230), weight="SemiBold") if source else None
    cta = kids.text_banner(cta_text, M.S(84), (255, 255, 255), (20, 40, 30))

    # vertical layout from the real heights
    y = M.S(330)
    pos = {}
    for name, layer, gap in (("head", head, 60), ("sub", subl, 70), ("ar", ar, 30), ("tr", tr, 70),
                             ("lab", lab, 10), ("mean", mean, 40), ("src", src, 0)):
        if layer is None:
            continue
        pos[name] = y + layer.height / 2
        y += layer.height + M.S(gap)
    bottom = M.H - M.S(420)
    if y > bottom:  # squeeze everything a bit if it is too tall
        k = (bottom - M.S(330)) / (y - M.S(330))
        pos = {n: M.S(330) + (v - M.S(330)) * k for n, v in pos.items()}
    else:  # keep the header on top and centre the rest in the free space
        shift = (bottom - y) / 2
        pos = {n: v + (shift if n != "head" else 0) for n, v in pos.items()}
    t_mean = starts[mean_idx] if len(starts) >= 2 else 2.0

    def draw(t):
        f, d = sc.base_frame(t)
        sc.paste(f, head, M.W / 2, pos["head"], M.ease_out_back(t / 0.5))
        sc.paste(f, subl, M.W / 2, pos["sub"], alpha=M.ease_out((t - 0.3) / 0.5))
        sc.paste(f, ar, M.W / 2, pos["ar"], 0.9 + 0.1 * M.ease_out_back((t - 0.6) / 0.6), alpha=M.ease_out((t - 0.6) / 0.5))
        sc.paste(f, tr, M.W / 2, pos["tr"], alpha=M.ease_out((t - 1.2) / 0.6))
        sc.paste(f, lab, M.W / 2, pos["lab"], alpha=M.ease_out((t - t_mean + 0.3) / 0.4))
        sc.paste(f, mean, M.W / 2, pos["mean"], M.ease_out_back((t - t_mean + 0.2) / 0.5),
                 alpha=M.ease_out((t - t_mean + 0.2) / 0.4))
        if src is not None:
            sc.paste(f, src, M.W / 2, pos["src"], alpha=M.ease_out((t - t_mean) / 0.6))
        if t >= cta_t:
            sc.paste(f, cta, M.W / 2, M.H - M.S(260), M.ease_out_back((t - cta_t) / 0.4))
        return f

    sc.encode(draw, final)


# Closing voice lines (written for this channel; no reward or promise is claimed that the sources do not give).
# The voice NEVER reads Allah's names or Arabic: an Urdu voice reading Arabic letters gets the pronunciation wrong.
# The name is shown on screen in correct Arabic with its harakat, and in Roman letters.
NAAM_CTA = [
    "اللہ کے اس خوبصورت نام کو اپنے بچوں کو بھی سکھائیں، اور یہ ویڈیو اپنے پیاروں کو ضرور بھیجیں۔",
    "جب بھی دل پریشان ہو، اللہ کو اس کے خوبصورت ناموں سے یاد کریں۔ یہ ویڈیو اپنے گھر والوں کے ساتھ شیئر کریں۔",
    "نیکی کی بات آگے پہنچانا بھی نیکی ہے۔ یہ ویڈیو شیئر کریں اور چینل سبسکرائب کر لیں۔",
    "روز اللہ کا ایک نیا نام سیکھنے کے لیے چینل سبسکرائب کریں، اور اپنے دوستوں کو بھی بتائیں۔",
    "کیا پتا آپ کا ایک شیئر کسی پریشان دل کو اللہ کی یاد دلا دے۔ اسے آگے ضرور بھیجیں۔",
]
DUA_CTA = [
    "اگر یہ دعا آپ کے دل کو چھو گئی ہو، تو اپنے گھر والوں کو ضرور بھیجیں، ہو سکتا ہے یہ کسی کے دل کا سکون بن جائے۔",
    "نیکی کی بات آگے پہنچانا بھی نیکی ہے۔ یہ دعا اپنے پیاروں کے ساتھ شیئر کریں اور چینل سبسکرائب کریں۔",
    "اپنی امی، ابو اور بہن بھائیوں کو یہ ویڈیو بھیجیں، تاکہ وہ بھی یہ دعا یاد کر سکیں۔",
    "روز ایک نئی مسنون دعا سیکھنے کے لیے چینل سبسکرائب کر لیں، اور یہ ویڈیو آگے شیئر کریں۔",
    "کیا پتا آپ کا ایک شیئر کسی پریشان دل کو اللہ کی یاد دلا دے۔ اسے آگے ضرور بھیجیں۔",
]


def make_name(workdir, final, used, idx=None):
    fresh = [i for i in range(len(NAMES)) if f"naam:{i}" not in used]
    i = idx if idx is not None else (fresh[0] if fresh else random.randrange(len(NAMES)))  # in order: 1, 2 ... 99
    ar, roman, mean_r, mean_u = NAMES[i]
    voice = ["آئیے اللہ تعالیٰ کا ایک خوبصورت نام سیکھتے ہیں۔", f"اس نام کا مطلب ہے: {mean_u}", NAAM_CTA[i % len(NAAM_CTA)]]
    render(workdir, final, "ALLAH KE 99 NAAM", "2728", f"Naam number {i + 1} / 99", ar, M.S(420),
           roman, "MATLAB", mean_r, "", voice)
    # this title pattern gets 5-10x the views of the others (312, 391, 349 vs 28-76)
    title = f"Allah Ke 99 Naam: {roman} 🤍 Urdu Matlab #shorts"
    desc = (f"{ar}\n{roman}: {mean_r}\n\nAllah Ta'ala ke 99 khoobsurat naamon mein se naam number {i + 1}. "
            "Roz ek naam yaad karein aur apne ghar walon ko bhi share karein 🤍\n\n"
            "#allah #asmaulhusna #99namesofallah #islam #islamicshorts #urdu #shorts")
    tags = ["allah ke 99 naam", "asma ul husna", "99 names of allah", "allah names with meaning in urdu",
            roman.lower(), "allah ke naam", "islamic shorts", "islam", "urdu islamic", "names of allah"]
    return {"format": "naam", "key": f"naam:{i}", "keys": [f"naam:{i}"], "title": title, "description": desc, "tags": tags}


def make_dua(workdir, final, used, idx=None):
    fresh = [i for i in OK_DUAS if f"dua:{i}" not in used]
    i = idx if idx is not None else random.choice(fresh or OK_DUAS)
    if i not in OK_DUAS:
        raise RuntimeError(f"dua {i} is not verified - refusing to make the video")
    t_r, t_u, _typed, tr, mean_r, mean_u, src = DUAS[i]
    ar = VERIFIED["duas"][str(i)]["arabic"]
    voice = [t_u, f"اس کا ترجمہ ہے: {mean_u}", DUA_CTA[i % len(DUA_CTA)]]
    render(workdir, final, "MASNOON DUA", "1f932", t_r, ar, M.S(230), tr, "TARJUMA", mean_r, f"Hawala: {src}", voice)
    title = f"{t_r} 🤲 Masnoon Dua #shorts"
    if len(title) > 95:
        title = f"{t_r[:80]} 🤲 #shorts"
    desc = (f"{t_r}\n\n{ar}\n\n{tr}\n\nTarjuma: {mean_r}\n\nHawala: {src}\n\n"
            "Ye dua yaad karein aur apne ghar walon ko bhi share karein 🤲\n\n"
            "#dua #masnoondua #islam #islamicshorts #urdu #shorts")
    tags = ["masnoon dua", "dua in urdu", "masnoon duain", t_r.lower()[:60], "daily duas", "islamic dua",
            "islamic shorts", "islam", "urdu islamic", "dua with urdu translation"]
    return {"format": "dua", "key": f"dua:{i}", "keys": [f"dua:{i}"], "title": title, "description": desc, "tags": tags}


AYAT_CTA = [
    "اگر اس آیت نے آپ کے دل کو چھوا ہو، تو یہ ویڈیو اپنے گھر والوں کو ضرور بھیجیں۔",
    "روز قرآن پاک کی ایک نئی آیت سمجھنے کے لیے چینل سبسکرائب کریں، اور یہ ویڈیو آگے شیئر کریں۔",
    "کیا پتا آپ کا ایک شیئر کسی پریشان دل کو اللہ کی یاد دلا دے۔ اسے آگے ضرور بھیجیں۔",
    "نیکی کی بات آگے پہنچانا بھی نیکی ہے۔ یہ آیت اپنے پیاروں تک پہنچائیں اور چینل سبسکرائب کریں۔",
]


def ayat_ok(arabic, urdu):
    """Short enough to read in one Short."""
    return 30 <= len(urdu) <= 220 and len(arabic.split()) <= 35


def make_ayat(workdir, final, used, idx=None):
    """'Aaj ki Ayat': the next Quran ayat (in order) not posted yet. Arabic from quran.com and the Urdu of
    Maulana Fateh Muhammad Jalandhari, exactly as the sources give them (bot/quran_data.py)."""
    import quran_data
    q = quran_data.load(M.OUT / "quran_cache.json")
    if idx is not None:
        s, n = (int(x) for x in str(idx).split(":"))
    else:
        s, n = next(k for k in sorted(q["ayat"]) if f"ayat:{k[0]}:{k[1]}" not in used and ayat_ok(*q["ayat"][k]))
    ar, ur = q["ayat"][(s, n)]
    name = q["names"][s]
    voice = ["قرآن پاک کی ایک آیت کا ترجمہ:", ur.replace("ﷺ", " صلی اللہ علیہ وسلم "),
             AYAT_CTA[(s * 7 + n) % len(AYAT_CTA)]]
    render(workdir, final, "QURAN PAK", "1f4d6", f"Surah {name} • Ayat {n}", ar, M.S(230), f"Quran {s}:{n}",
           "URDU TARJUMA", ur, "Tarjuma: Maulana Fateh Muhammad Jalandhari", voice, meaning_urdu=True)
    title = f"Quran Ki Ayat 📖 Surah {name} {s}:{n} | Urdu Tarjuma #shorts"
    desc = (f"Surah {name}, Ayat {n} ({s}:{n})\n\n{ar}\n\nUrdu tarjuma (Maulana Fateh Muhammad Jalandhari):\n{ur}\n\n"
            "Arabic matn quran.com se, Urdu tarjuma bilkul waisa hi jaisa chhapa hai.\n\n"
            "Roz Quran Pak ki ek nayi ayat ke liye channel subscribe karein aur ye video share karein 📖\n\n"
            "#quran #quranayat #urdutarjuma #islam #shorts")
    tags = ["quran ayat urdu tarjuma", "quran urdu translation", "quran ki ayat", f"surah {name.lower()}",
            "quran pak", "islamic shorts", "urdu tarjuma", "aaj ki ayat", "quran shorts"]
    return {"format": "ayat", "key": f"ayat:{s}:{n}", "keys": [f"ayat:{s}:{n}"], "title": title[:100],
            "description": desc, "tags": tags}


FORMATS = {"naam": make_name, "dua": make_dua, "ayat": make_ayat}
NEXT_FORMAT = {"naam": "dua", "dua": "ayat", "ayat": "naam"}  # take turns


def pick(workdir, final, history, force_format=None):
    used = set()
    for h in history:
        used.add(h.get("key", ""))
        used.update(h.get("keys", []))
    item = os.getenv("DEEN_ITEM", "")  # video bank: exactly this item, e.g. "naam:12" or "dua:40"
    if item:
        kind, idx = item.split(":", 1)
        meta = FORMATS[kind](workdir, final, used, idx=idx if kind == "ayat" else int(idx))
        meta["made_for_kids"] = False
        meta["channel"] = "deen"
        return meta
    if force_format in FORMATS:
        fn = FORMATS[force_format]
    else:
        last = history[-1].get("format") if history else "ayat"
        kind = NEXT_FORMAT.get(last, "naam")
        # when every naam / verified dua has been posted, the endless Quran ayat take their place
        if kind == "naam" and all(f"naam:{i}" in used for i in range(len(NAMES))):
            kind = "ayat"
        if kind == "dua" and all(f"dua:{i}" in used for i in OK_DUAS):
            kind = "ayat"
        fn = FORMATS[kind]
    meta = fn(workdir, final, used)
    meta["made_for_kids"] = False
    meta["channel"] = "deen"
    return meta
