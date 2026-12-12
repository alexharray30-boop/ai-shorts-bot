"""Quran Lafzi Tarjuma (word by word) - the Urdu Qaida channel's content after the 15 January 2027 switch
(see .github/workflows/qaida-switch.yml and state/qaida_mode.json).

Nothing here is written by hand. Every Short / long video shows, exactly as the sources serve them:
  * the Arabic ayat               -> quran.com (Imlaei script), via bot/quran_data.py
  * each Arabic word + its Urdu   -> quran.com word by word (api/v4/verses/by_key/S:N?language=ur&words=true)
  * the full Urdu translation     -> Maulana Fateh Muhammad Jalandhari, via bot/quran_data.py
If the word data does not line up letter for letter with the Arabic ayat, the video is NOT made.

Voice rules (the user's rules):
  * the Urdu voice reads ONLY Urdu: never an Arabic word, never a surah name, never Allah's names in Arabic
    (an Urdu voice mispronounces Arabic). The Arabic is only SHOWN, drawn by Pango (correct joining + harakat).
  * "ﷺ" is read as "صلی اللہ علیہ وسلم"; numbers are said as Urdu words.
  * an ayat whose Urdu (translation or word meanings) has anything the voice could get wrong - Arabic-only
    letters or signs, shadda / sukun / maddah, digits, Latin letters - is skipped, never "fixed" by hand.
  * every video ends with a polite share + subscribe line; long videos get one in the middle too.
"""
import json
import os
import random
import re
import time
import urllib.request

from PIL import Image, ImageDraw

import deen
import kids
import quran_data

M = None
WBW_URL = "https://api.quran.com/api/v4/verses/by_key/{s}:{n}?language=ur&words=true&word_fields=text_imlaei"
MAX_WORDS = 12
MAX_URDU = 200
SOURCE_LINE = "Lafzi tarjuma: quran.com  •  Tarjuma: Maulana Fateh Muhammad Jalandhari"
URDU_SAW = " صلی اللہ علیہ وسلم "
URDU_AS = " علیہ السلام "

# ------------------------------------------------------------------ voice safety
# Everything the voice may read. Anything else in an ayat's Urdu -> the ayat is skipped.
VOICE_OK = set("ءآأؤئابپتٹثجچحخدڈذرڑزژسشصضطظعغفقکگلمنںوہھیےۓۀۂ"
               " ،۔؟!:؛\"'()-.,‘’“”…‌")
# Urdu pronunciation marks (izafat zer, pesh in اُس, tanween in مثلاً): dropped for the voice, the screen keeps them
SOFT_MARKS = re.compile("[ًَُِ]")
# Arabic-only letters / harakat / Quran signs / Arabic digits that must NEVER reach the voice (checked by the tests)
FORBIDDEN = re.compile("[ؐ-ًؚ-ٟ٠-٩ٰۖ-ۭ۰-۹"
                       "ةكهىيٱإﷺﷲ]")


def voice_text(urdu):
    """The Urdu as the voice may read it, or None if it is not 100% safe for an Urdu voice."""
    t = urdu.replace("ﷺ", URDU_SAW).replace("ؑ", URDU_AS)
    t = re.sub(r"(?<![؀-ۿ])الله(?![؀-ۿ])", "اللہ", t)  # same word, Urdu spelling of the last letter
    t = t.replace("/", "، ")
    t = SOFT_MARKS.sub("", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([)،۔؟!:])", r"\1", re.sub(r"\(\s+", "(", t))
    if not t or any(c not in VOICE_OK for c in t) or FORBIDDEN.search(t):
        return None
    return t


def assert_voice_ok(lines):
    for line in lines:
        if not line or FORBIDDEN.search(line) or any(c not in VOICE_OK for c in line):
            raise RuntimeError(f"voice line is not plain Urdu - refusing: {line!r}")


def urdu_num(n):
    """1..299 as Urdu words (same list as the Deen channel)."""
    import deen_long
    return deen_long.urdu_num(n)


# heartfelt closing lines, written for this content (no reward or promise the sources do not give)
LAFZI_CTA = [
    "اگر آپ کو اس طرح قرآن پاک سمجھنا اچھا لگا، تو یہ ویڈیو اپنے گھر والوں اور دوستوں کو ضرور بھیجیں، اور چینل سبسکرائب کر لیں۔",
    "روز قرآن پاک کی ایک نئی آیت لفظ بہ لفظ سمجھنے کے لیے چینل سبسکرائب کریں، اور یہ ویڈیو اپنے پیاروں کے ساتھ شیئر کریں۔",
    "کیا پتا آپ کا ایک شیئر کسی کو قرآن پاک سمجھنے کی طرف لے آئے۔ یہ ویڈیو آگے ضرور بھیجیں، اور چینل سبسکرائب کر لیں۔",
    "اپنی امی، ابو، بہن بھائیوں اور دوستوں کو یہ ویڈیو بھیجیں، تاکہ وہ بھی قرآن پاک کے الفاظ کا مطلب سیکھ سکیں۔ چینل سبسکرائب کرنا نہ بھولیں۔",
    "نیکی کی بات آگے پہنچانا بھی نیکی ہے۔ یہ ویڈیو اپنے دوستوں اور گھر والوں کے ساتھ شیئر کریں، اور ایسی مزید ویڈیوز کے لیے چینل سبسکرائب کریں۔",
]
LAFZI_LONG_MID = ("اگر یہ ویڈیو آپ کو قرآن پاک سمجھنے میں مدد دے رہی ہے، تو ابھی اسے اپنے گھر والوں اور دوستوں کو "
                  "بھیج دیں، اور چینل سبسکرائب کر لیں۔")
LAFZI_LONG_INTRO = ("آئیے قرآن پاک کو لفظ بہ لفظ سمجھتے ہیں۔ پہلے ہر لفظ کا اردو مطلب، "
                    "پھر پوری آیت کا ترجمہ، مولانا فتح محمد جالندھری کے ترجمے سے۔")
INTRO = "قرآن پاک کا لفظی ترجمہ۔"
WORDS_HEAD = "لفظی ترجمہ:"
FULL_HEAD = "پوری آیت کا ترجمہ:"


def make(main_module):
    global M
    M = main_module
    deen.make(main_module)  # Urdu voice, Pango Arabic, same helpers as the Deen channel
    return pick


# ------------------------------------------------------------------ data
def _quran():
    return quran_data.load((M.OUT / "quran_cache.json") if M is not None else None)


def _norm_ar(t):
    return re.sub(r"\s+", " ", t.replace("۞", " ").replace("۩", " ").replace("\u06e9", " ")).strip()  # hizb / sajdah signs are not words


def _get_json(url):
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "quran-lafzi"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            time.sleep(3 + 4 * k)
    raise RuntimeError(f"could not load {url}")


_WORDS = {}


def fetch_words(s, n):
    """[(arabic_word, urdu_meaning)] for ayat S:N exactly as quran.com serves it."""
    if (s, n) not in _WORDS:
        v = _get_json(WBW_URL.format(s=s, n=n))["verse"]
        if v.get("verse_key") != f"{s}:{n}":
            raise RuntimeError(f"quran.com sent {v.get('verse_key')} for {s}:{n} - refusing")
        out = []
        for w in v["words"]:
            if w.get("char_type_name") != "word":
                continue
            tr = w.get("translation") or {}
            if tr.get("language_name", "urdu") != "urdu":
                raise RuntimeError(f"{s}:{n}: word meaning is not Urdu - refusing")
            out.append(((w.get("text_imlaei") or "").strip(), (tr.get("text") or "").strip()))
        _WORDS[(s, n)] = out
    return _WORDS[(s, n)]


def prefilter(ar, ur):
    """Cheap checks on the quran_data text only (no network)."""
    tokens = [t for t in _norm_ar(ar).split() if re.search("[ء-يٱ-ۓ]", t)]
    return (len(tokens) <= MAX_WORDS and 10 <= len(ur) <= MAX_URDU and voice_text(ur) is not None
            and not re.search(r"[0-9A-Za-z]", ur))


def ayat(s, n):
    """Everything one ayat needs, checked. Raises if the sources do not line up; returns None if the ayat
    is not suitable (too long, or its Urdu is not 100% safe for the voice)."""
    q = _quran()
    if (s, n) not in q["ayat"]:
        raise RuntimeError(f"ayat {s}:{n} not in quran_data - refusing")
    ar, ur = q["ayat"][(s, n)]
    if not prefilter(ar, ur):
        return None
    words = fetch_words(s, n)
    if not words or any(not a for a, _ in words):
        raise RuntimeError(f"{s}:{n}: empty word from quran.com - refusing")
    if any(not u for _, u in words):  # quran.com has no Urdu meaning for a word: never guess one
        return None
    letters = lambda t: re.sub(r"[\s\u200e\u200f]", "", _norm_ar(t))  # letter for letter, spaces aside
    if letters(" ".join(a for a, _ in words)) != letters(ar):
        raise RuntimeError(f"{s}:{n}: quran.com words do not line up with the Arabic ayat - refusing")
    if len(words) > MAX_WORDS:
        return None
    meanings = [voice_text(u) for _, u in words]
    if any(m is None for m in meanings):
        return None
    return {"s": s, "n": n, "name": q["names"][s], "arabic": ar, "urdu": ur, "words": words,
            "voice_words": meanings, "voice_urdu": voice_text(ur)}


def candidates():
    """Ayat (in Quran order) that pass the cheap checks."""
    q = _quran()
    return [k for k in sorted(q["ayat"]) if prefilter(*q["ayat"][k])]


def _posted(history):
    done = set()
    for h in history:
        for k in [h.get("key", "")] + list(h.get("keys", [])):
            if str(k).startswith("lafzi:"):
                s, n = str(k).split(":")[1:3]
                done.add((int(s), int(n)))
    return done


def next_ayat(history):
    """The next suitable ayat AFTER the last one posted (Quran order); starts again after An-Nas."""
    done = _posted(history)
    cand = candidates()
    last = max(done) if done else (0, 0)
    order = [k for k in cand if k > last] + [k for k in cand if k <= last and k not in done]
    if not order:
        order = cand
    errors = []
    for k in order[:60]:
        try:
            it = ayat(*k)
        except RuntimeError as e:  # this ayat's data does not line up: no video of it, try the next
            errors.append(str(e))
            M.log("lafzi skip:", e)
            continue
        if it:
            return it
    if errors:
        raise RuntimeError("; ".join(errors[:3]))
    raise RuntimeError("no suitable ayat found in 60 tries - refusing")


# ------------------------------------------------------------------ voice
def voice_lines(it, cta=None, intro=True):
    """[(kind, text)] in speaking order. kind: intro / word index / full / cta"""
    out = []
    head = f"سورہ نمبر {urdu_num(it['s'])}، آیت نمبر {urdu_num(it['n'])}۔"
    out.append(("intro", (INTRO + " " if intro else "") + head + " " + WORDS_HEAD))
    for i, m in enumerate(it["voice_words"]):
        out.append((i, m))
    out.append(("full", FULL_HEAD + " " + it["voice_urdu"]))
    if cta:
        out.append(("cta", cta))
    assert_voice_ok([t for _, t in out])
    return out


class LafziScene(deen.Quiet):
    """Quiet scene (voice only, no music) whose TTS is cached by text: the long video measures every line
    first and must not synthesise it twice."""
    cache = {}

    def say(self, text, at, name, max_len=40.0, vol=1.9):
        if text not in self.cache:
            p = self.workdir / f"{name}.mp3"
            old = M.VOICE
            M.VOICE = deen.VOICE
            try:
                dur = M.tts(text, p, max_len)
            finally:
                M.VOICE = old
            if not dur:
                raise RuntimeError(f"Urdu voice failed for {text[:40]!r} - refusing a video with a missing line")
            self.cache[text] = (p, dur)
        p, dur = self.cache[text]
        self.events.append((p, at, vol))
        return dur


def measure(line, workdir, k):
    """Voice length of one line (cached for the render)."""
    if line not in LafziScene.cache:
        p = workdir / f"m{k}.mp3"
        old = M.VOICE
        M.VOICE = deen.VOICE
        try:
            dur = M.tts(line, p, 40.0)
        finally:
            M.VOICE = old
        if not dur:
            raise RuntimeError("Urdu voice failed - refusing")
        LafziScene.cache[line] = (p, dur)
    return LafziScene.cache[line][1]


# ------------------------------------------------------------------ picture
def word_grid(words, w, cols=3):
    """Card with one cell per word, right to left: Arabic word (gold) over its Urdu meaning (white).
    Returns (layer, [cell boxes relative to the layer])."""
    pad, gap = M.S(40), M.S(24)
    cw = (w - 2 * pad - (cols - 1) * gap) // cols
    cells = []
    for a, u in words:
        ar = deen.arabic_block(a, cw - M.S(30), M.S(230), M.S(150), (234, 196, 88))
        me = deen.arabic_block(u, cw - M.S(30), M.S(300), M.S(82), (255, 255, 255))
        cells.append((ar, me))
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    heights = [max(a.height + me.height + M.S(60) for a, me in r) for r in rows]
    hgt = 2 * pad + sum(heights) + gap * (len(rows) - 1)
    layer = Image.new("RGBA", (w, hgt), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([0, 0, w - 1, hgt - 1], radius=M.S(60), fill=(0, 0, 0, 120))
    boxes, y = [], pad
    for r, rh in zip(rows, heights):
        for c, (ar, me) in enumerate(r):
            x = w - pad - (c + 1) * cw - c * gap  # first word on the right
            cell = Image.new("RGBA", (w, hgt), (0, 0, 0, 0))
            ImageDraw.Draw(cell).rounded_rectangle([x, y, x + cw, y + rh], radius=M.S(36), fill=(255, 255, 255, 34))
            layer = Image.alpha_composite(layer, cell)
            layer.alpha_composite(ar, (x + (cw - ar.width) // 2, y + M.S(20)))
            layer.alpha_composite(me, (x + (cw - me.width) // 2, y + M.S(30) + ar.height))
            boxes.append((x, y, x + cw, y + rh))
        y += rh + gap
    return layer, boxes


def render(workdir, final, it, lines, pal=None, tail=2.6, cta=True):
    """One vertical clip of one ayat: Arabic on top; while the word meanings are spoken the word card shows
    (current word lit up); then the full Jalandhari translation."""
    pal = pal or random.choice(deen.PALETTES)
    gold = pal[2]
    M.D = 30.0
    sc = LafziScene(workdir, pal)
    t, starts = 0.6, {}
    for k, (kind, line) in enumerate(lines):
        starts[kind] = t
        dur = sc.say(line, t, f"v{k}")
        t += dur + (0.3 if isinstance(kind, int) else 0.55)
    M.D = round(max(t + tail, 12.0), 2)
    cta_t = M.D - 2.6 if cta else M.D + 99
    word_t = [starts[i] for i in range(len(it["words"]))] + [starts["full"]]
    t_full = starts["full"]

    W = M.W - M.S(240)
    head = deen.header("LAFZI TARJUMA", "1f4d6", workdir)
    sub = deen.latin_block(f"Surah {it['name']}  •  Ayat {it['n']}", W, M.S(260), M.S(110), (255, 255, 255),
                           weight="Black", stroke=M.S(6))
    ar = deen.card(deen.arabic_block(it["arabic"], W - M.S(160), M.S(700), M.S(190), (18, 52, 38)), W,
                   (255, 250, 236, 255), M.S(50))
    grid, boxes = word_grid(it["words"], W)
    lab = deen.latin_block("POORI AYAT KA TARJUMA", W, M.S(130), M.S(84), gold, weight="Black")
    mean = deen.card(deen.arabic_block(it["urdu"], W - M.S(160), M.S(900), M.S(104), (255, 255, 255)), W,
                     (0, 0, 0, 120), M.S(60))
    src = deen.latin_block(SOURCE_LINE, W, M.S(150), M.S(60), (230, 230, 230), weight="SemiBold")
    banner = kids.text_banner("Share karein  •  Subscribe karein", M.S(84), (255, 255, 255), (20, 40, 30))

    top, bottom = M.S(300), M.H - M.S(420)
    y_head = top + head.height / 2
    y = top + head.height + M.S(40)
    y_sub = y + sub.height / 2
    y += sub.height + M.S(40)
    # Arabic card + the lower part (word card, or label + translation + source) share the rest
    lower_full = lab.height + mean.height + src.height + M.S(50)
    room = bottom - y - ar.height - M.S(50)
    g_scale = min(1.0, room / grid.height) if room > 0 else 0.5
    f_scale = min(1.0, room / lower_full) if room > 0 else 0.5
    if g_scale < 0.55 or f_scale < 0.55:  # very long: shrink the Arabic card too
        k = 0.8
        ar = ar.resize((int(ar.width * k), int(ar.height * k)), Image.LANCZOS)
        room = bottom - y - ar.height - M.S(50)
        g_scale, f_scale = min(1.0, room / grid.height), min(1.0, room / lower_full)
    if g_scale < 0.999:
        grid = grid.resize((int(grid.width * g_scale), int(grid.height * g_scale)), Image.LANCZOS)
        boxes = [tuple(int(v * g_scale) for v in b) for b in boxes]
    if f_scale < 0.999:
        lab, mean, src = (L.resize((int(L.width * f_scale), int(L.height * f_scale)), Image.LANCZOS)
                          for L in (lab, mean, src))
    y_ar = y + ar.height / 2
    y_low = y + ar.height + M.S(50)
    free = bottom - y_low
    y_grid = y_low + max(0, (free - grid.height) / 2) + grid.height / 2
    lower_h = lab.height + mean.height + src.height + int(M.S(50) * f_scale)
    y0 = y_low + max(0, (free - lower_h) / 2)
    y_lab = y0 + lab.height / 2
    y_mean = y0 + lab.height + M.S(20) + mean.height / 2
    y_src = y0 + lab.height + mean.height + M.S(40) + src.height / 2
    gx, gy = (M.W - grid.width) / 2, y_grid - grid.height / 2

    def current(tt):
        for i in range(len(boxes)):
            if word_t[i] - 0.1 <= tt < word_t[i + 1] - 0.1:
                return i
        return None

    def draw(tt):
        f, d = sc.base_frame(tt)
        sc.paste(f, head, M.W / 2, y_head, M.ease_out_back(tt / 0.5))
        sc.paste(f, sub, M.W / 2, y_sub, alpha=M.ease_out((tt - 0.3) / 0.5))
        sc.paste(f, ar, M.W / 2, y_ar, 0.9 + 0.1 * M.ease_out_back((tt - 0.5) / 0.6), alpha=M.ease_out((tt - 0.5) / 0.5))
        g_in = M.ease_out((tt - word_t[0] + 0.4) / 0.4)
        g_out = 1 - M.ease_out((tt - t_full + 0.3) / 0.35)
        ga = min(g_in, g_out)
        if ga > 0.01:
            sc.paste(f, grid, M.W / 2, y_grid, alpha=ga)
            i = current(tt)
            if i is not None and ga > 0.9:
                x1, y1, x2, y2 = boxes[i]
                ImageDraw.Draw(f).rounded_rectangle([gx + x1, gy + y1, gx + x2, gy + y2], radius=M.S(36),
                                                    outline=gold, width=M.S(10))
        fa = M.ease_out((tt - t_full + 0.1) / 0.4)
        if fa > 0.01:
            sc.paste(f, lab, M.W / 2, y_lab, alpha=fa)
            sc.paste(f, mean, M.W / 2, y_mean, 0.94 + 0.06 * fa, alpha=fa)
            sc.paste(f, src, M.W / 2, y_src, alpha=fa)
        if tt >= cta_t:
            sc.paste(f, banner, M.W / 2, M.H - M.S(250), M.ease_out_back((tt - cta_t) / 0.4))
        return f

    sc.encode(draw, final)


# ------------------------------------------------------------------ Short
def short_meta(it):
    s, n, name = it["s"], it["n"], it["name"]
    pairs = "\n".join(f"{a} = {u}" for a, u in it["words"])
    title = f"Quran Lafzi Tarjuma 📖 Surah {name} {s}:{n} | Word by Word Urdu #shorts"
    desc = (f"Surah {name}, Ayat {n} ({s}:{n}) - lafz ba lafz Urdu tarjuma.\n\n{it['arabic']}\n\n"
            f"Lafzi tarjuma (quran.com):\n{pairs}\n\n"
            f"Poori ayat ka tarjuma (Maulana Fateh Muhammad Jalandhari):\n{it['urdu']}\n\n"
            "Arabic matn aur har lafz ka Urdu matlab quran.com se, poora tarjuma Maulana Fateh Muhammad Jalandhari "
            "ka - bilkul waisa hi, koi lafz badla nahi gaya.\n\n"
            "Roz Quran Pak ki ek nayi ayat lafz ba lafz samajhne ke liye channel subscribe karein, aur ye video "
            "apne ghar walon aur doston ko share karein 📖\n\n"
            "#quran #lafzitarjuma #quranwordbyword #urdutarjuma #shorts")
    tags = ["quran lafzi tarjuma", "lafzi tarjuma", "quran word by word urdu", "word by word quran",
            "quran urdu tarjuma", f"surah {name.lower()}", "quran samjhein", "quran ki ayat", "urdu tarjuma",
            "quran shorts"]
    return {"format": "lafzi", "key": f"lafzi:{s}:{n}", "keys": [f"lafzi:{s}:{n}"], "title": title[:100],
            "description": desc, "tags": tags, "made_for_kids": False, "channel": "qaida", "lang": "ur"}


def pick(workdir, final, history, force_format=None):
    item = os.getenv("LAFZI_ITEM", "")  # exactly this ayat, e.g. "2:255" (repairs / tests)
    if item:
        s, n = (int(x) for x in item.split(":"))
        it = ayat(s, n)
        if it is None:
            raise RuntimeError(f"{item} is not suitable for a lafzi Short")
    else:
        it = next_ayat(history)
    cta = LAFZI_CTA[(it["s"] * 7 + it["n"]) % len(LAFZI_CTA)]
    render(workdir, final, it, voice_lines(it, cta))
    return short_meta(it)


# ------------------------------------------------------------------ 8+ minute video
TARGET = 510.0  # 8.5 minutes
PER_LONG = 20


def long_chunk(k):
    cand = candidates()
    n = max(1, len(cand) // PER_LONG)
    k %= n
    return cand[k * PER_LONG:(k + 1) * PER_LONG] if k < n - 1 else cand[k * PER_LONG:]


def _safe_ayat(s, n):
    try:
        return ayat(s, n)
    except RuntimeError as e:  # data does not line up for this ayat: leave it out of the video
        M.log("lafzi skip:", e)
        return None


def long_items(k):
    items = [it for it in (_safe_ayat(s, n) for s, n in long_chunk(k)) if it]
    if len(items) < 12:
        raise RuntimeError(f"lafzi long part {k + 1}: only {len(items)} suitable ayat - refusing")
    return items


def make_long(main_module, workdir, final, history):
    make(main_module)
    done = sum(1 for h in history if str(h.get("format", "")).startswith("lafzi_long"))
    k = int(os.getenv("LAFZI_LONG_PART", done))
    items = long_items(k)
    outro = LAFZI_CTA[k % len(LAFZI_CTA)] + " اللہ حافظ۔"
    plan = []
    for j, it in enumerate(items):
        lines = voice_lines(it, intro=False)
        if j == 0:
            lines[0] = ("intro", LAFZI_LONG_INTRO + " " + lines[0][1])
        if j == len(items) // 2:
            lines.append(("mid", LAFZI_LONG_MID))
        if j == len(items) - 1:
            lines.append(("cta", outro))
        assert_voice_ok([t for _, t in lines])
        plan.append(lines)

    # 1) measure the voice; the spare time becomes calm pauses after each ayat (time to read along)
    durs = [0.6 + sum(measure(t, workdir, f"{j}_{i}") + 0.4 for i, (_, t) in enumerate(lines))
            for j, lines in enumerate(plan)]
    tail = max(2.6, min(22.0, (TARGET - sum(durs)) / len(items)))
    M.log(f"lafzi long part {k + 1}: {len(items)} ayat, voice {sum(durs):.0f}s, pause {tail:.1f}s each")

    # 2) one vertical clip per ayat, joined, then 16:9
    pal = random.choice(deen.PALETTES)
    clips, chapters, t = [], [], 0.0
    for j, (it, lines) in enumerate(zip(items, plan)):
        cw = workdir / f"c{j:03d}"
        cw.mkdir(parents=True, exist_ok=True)
        clip = workdir / f"c{j:03d}.mp4"
        last = j == len(items) - 1
        render(cw, clip, it, lines, pal=pal, tail=tail + (2.6 if last else 0), cta=last)
        chapters.append(f"{int(t // 60)}:{int(t % 60):02d} Surah {it['name']} {it['s']}:{it['n']}")
        t += M.probe_duration(clip)
        clips.append(clip)
    lst = workdir / "list.txt"
    lst.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")
    vertical = workdir / "vertical.mp4"
    M.run([M.FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vertical)])
    kids.M = M
    kids.to_landscape(vertical, final)
    thumbnail(items, pal, final.with_suffix(".jpg"))
    return long_meta(k, items, chapters, t)


def where(items):
    (s1, a1), (s2, b2) = (items[0]["s"], items[0]["n"]), (items[-1]["s"], items[-1]["n"])
    n1, n2 = items[0]["name"], items[-1]["name"]
    return f"Surah {n1} {a1}-{b2}" if s1 == s2 else f"Surah {n1} {s1}:{a1} se Surah {n2} {s2}:{b2}"


def long_meta(k, items, chapters, t):
    w = where(items)
    title = f"Quran Lafzi Tarjuma: {w} 📖 Word by Word Urdu (Part {k + 1})"
    desc = (f"{w} - har ayat ka lafz ba lafz Urdu tarjuma, phir poori ayat ka tarjuma ({round(t / 60)} minute).\n\n"
            "Arabic matn aur har lafz ka Urdu matlab quran.com se, poora tarjuma Maulana Fateh Muhammad Jalandhari "
            "ka - bilkul waisa hi, koi lafz badla nahi gaya.\n\n"
            + "\n".join(chapters) +
            "\n\nYe video apne ghar walon aur doston ko share karein, aur roz nayi ayat ke liye channel subscribe "
            "karein 📖\n\n#quran #lafzitarjuma #quranwordbyword #urdutarjuma #islam")
    tags = ["quran lafzi tarjuma", "lafzi tarjuma", "quran word by word urdu", "word by word quran urdu",
            "quran urdu tarjuma", f"surah {items[0]['name'].lower()}", "quran samjhein", "urdu tarjuma quran",
            "fateh muhammad jalandhari"]
    return {"format": "lafzi_long", "key": f"lafzi_long:{k}", "keys": [], "title": title[:100],
            "description": desc, "tags": tags, "made_for_kids": False, "channel": "qaida", "lang": "ur",
            "long": True}


def thumbnail(items, pal, path):
    """1280x720: big Arabic of the first ayat (Pango) + 3 short Roman lines."""
    from PIL import ImageFilter
    w, h = 1280, 720
    top, bot, gold = pal
    img = Image.new("RGB", (1, 256))
    for y in range(256):
        img.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * y / 255) for i in range(3)))
    img = img.resize((w, h)).convert("RGBA")
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w - 620, h // 2 - 290, w - 30, h // 2 + 290], fill=gold + (70,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, w - 10, h - 10], outline=gold + (255,), width=10)
    try:
        a = deen.arabic_block(items[0]["arabic"], 560, 440, 90, (255, 250, 236))
        img.paste(a, (w - 40 - a.width, (h - a.height) // 2), a)
    except Exception as e:  # never stop the upload for the thumbnail
        M.log("thumbnail arabic skipped:", e)
    lines = [("QURAN", 100, (255, 255, 255)), ("LAFZI TARJUMA", 84, gold),
             (f"SURAH {items[0]['name'].upper()}"[:22], 60, (255, 255, 255)), ("Word by Word Urdu", 50, gold)]
    fitted = [(M.fit_text(text, 640, 200, size, "Black"), col) for text, size, col in lines]
    total = sum(len(wl) * int(sz * 1.1) + 12 for (f, wl, sz), col in fitted)
    y = (h - total) // 2
    for (f, wl, sz), col in fitted:
        for word in wl:
            d.text((60, y), word, font=f, fill=col, stroke_width=max(4, sz // 12), stroke_fill=(0, 0, 0))
            y += int(sz * 1.1)
        y += 12
    img.convert("RGB").save(path, quality=92)
