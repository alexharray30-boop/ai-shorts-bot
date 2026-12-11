"""~8 minute landscape videos for the Islamic channel (2 a week).

Word-for-word safety: these videos use ONLY content that the Shorts already use and that is checked:
  - Allah ke 99 Naam: Arabic from deen_content.NAMES, each one checked against the standard list in bot/deen_verified.json
  - Masnoon Duaen: Arabic ONLY from bot/deen_verified.json (Quran text / Hisn al-Muslim)
Nothing new is written here: the voice only says the Urdu title / meaning already in deen_content,
plus fixed intro / outro lines that contain no Quran or hadith text. No music, no pictures of people.
"""
import json
import pathlib
import random

from PIL import Image

import deen
from deen_content import DUAS, NAMES

TARGET = 510.0  # seconds (8.5 minutes, so it is always over 8)
GAP = 0.55

# upload order, then it starts again
PARTS = [
    ("naam", 0, 33), ("dua", "quran3"), ("dua", "daily"), ("naam", 33, 66), ("dua", "quran"), ("naam", 66, 99),
    ("dua", "quran2"),
    # Round 4: Quran surahs, Arabic from quran.com + Urdu translation of Maulana Fateh Muhammad Jalandhari
    ("quran", "akhri10"), ("quran", "mulk"), ("quran", "s99"), ("quran", "kahf"), ("quran", "rahman"), ("quran", "s93"),
    # Round 5: 20 more Quran parts (same sources)
    ("quran", "naba"), ("quran", "yaseen1"), ("quran", "naziat"), ("quran", "yaseen2"), ("quran", "abasa"),
    ("quran", "waqiah"), ("quran", "infitar"), ("quran", "hujurat"), ("quran", "inshiqaq"), ("quran", "luqman"),
    ("quran", "ala"), ("quran", "sajdah"), ("quran", "balad"), ("quran", "maryam1"), ("quran", "muzzammil"),
    ("quran", "maryam2"), ("quran", "qiyamah"), ("quran", "yusuf1"), ("quran", "yusuf2"), ("quran", "yusuf3"),
]
QURAN = json.loads((pathlib.Path(__file__).with_name("deen_quran.json")).read_text(encoding="utf-8"))
SURAH_AYAAT = {12: 111, 18: 110, 19: 98, 36: 83}  # parts that start in the middle of these surahs (quran.com counts)
URDU_SAW = " صلی اللہ علیہ وسلم "
# Urdu number words 1-99 (the voice says "naam number chhattees", never the Arabic name itself)
URDU_1_99 = ("ایک دو تین چار پانچ چھ سات آٹھ نو دس گیارہ بارہ تیرہ چودہ پندرہ سولہ سترہ اٹھارہ انیس بیس "
             "اکیس بائیس تئیس چوبیس پچیس چھبیس ستائیس اٹھائیس انتیس تیس اکتیس بتیس تینتیس چونتیس پینتیس چھتیس "
             "سینتیس اڑتیس انتالیس چالیس اکتالیس بیالیس تینتالیس چوالیس پینتالیس چھیالیس سینتالیس اڑتالیس انچاس "
             "پچاس اکیاون باون ترپن چون پچپن چھپن ستاون اٹھاون انسٹھ ساٹھ اکسٹھ باسٹھ تریسٹھ چونسٹھ پینسٹھ چھیاسٹھ "
             "سڑسٹھ اڑسٹھ انہتر ستر اکہتر بہتر تہتر چوہتر پچھتر چھہتر ستتر اٹھہتر اناسی اسی اکاسی بیاسی تراسی "
             "چوراسی پچاسی چھیاسی ستاسی اٹھاسی نواسی نوے اکانوے بانوے ترانوے چورانوے پچانوے چھیانوے ستانوے "
             "اٹھانوے ننانوے").split()


def urdu_num(n):
    if n < 100:
        return URDU_1_99[n - 1]
    h = {1: "ایک سو", 2: "دو سو"}[n // 100]
    return h if n % 100 == 0 else f"{h} {URDU_1_99[n % 100 - 1]}"


# ------------------------------------------------------------------ the whole Quran, part by part (endless)
_AUTO = None


def auto_chunks():
    """The rest of the Quran (every ayat not already in a hand-made part) cut in ~8-10 minute pieces, in order.
    Arabic + Jalandhari Urdu come from bot/quran_data.py at run time, exactly as the sources serve them."""
    global _AUTO
    if _AUTO is None:
        import quran_data
        M = getattr(deen, "M", None)
        q = quran_data.load((M.OUT / "quran_cache.json") if M is not None else None)
        covered = {(it["surah"], it["ayat"]) for p in QURAN.values() for it in p["items"]}
        chunks, cur, letters = [], [], 0
        for k in sorted(q["ayat"]):
            if k in covered:
                if cur and letters >= 3500:
                    chunks.append(cur)
                    cur, letters = [], 0
                continue
            cur.append(k)
            letters += len(q["ayat"][k][1])
            if letters >= 5200 or (k[1] == q["counts"][k[0]] and letters >= 3500):
                chunks.append(cur)
                cur, letters = [], 0
        if cur:
            if chunks and letters < 3500:
                chunks[-1] += cur
            else:
                chunks.append(cur)
        _AUTO = (q, chunks)
    return _AUTO


def qpart(key):
    """A Quran part: hand-made (deen_quran.json) or 'auto:N' (N-th piece of the rest of the Quran)."""
    if not str(key).startswith("auto:"):
        return QURAN[key]
    q, chunks = auto_chunks()
    k = int(str(key).split(":")[1]) % len(chunks)
    ch = chunks[k]
    items = [{"surah": s, "ayat": n, "name_r": f"Surah {q['names'][s]}", "name_u": f"سورۃ نمبر {urdu_num(s)}",
              "arabic": q["ayat"][(s, n)][0], "urdu": q["ayat"][(s, n)][1], "surah_total": q["counts"][s]}
             for s, n in ch]
    (s1, a1), (s2, b2) = ch[0], ch[-1]
    n1, n2 = q["names"][s1], q["names"][s2]
    surahs = sorted({x for x, _ in ch})
    if s1 == s2:
        where = f"Surah {n1} Ayat {a1}-{b2}"
    elif surahs == list(range(s1, s2 + 1)):
        where = f"Surah {n1} {s1}:{a1} se Surah {n2} {s2}:{b2}"
    else:  # some surahs in between are in other videos: name exactly the ones in this video
        names = [q["names"][x] for x in surahs]
        where = "Surah " + ", ".join(names[:-1]) + " aur " + names[-1]
    return {"title_r": f"{where} Urdu Tarjume ke Saath (Part {k + 1})", "title_u": "قرآن پاک کی آیات",
            "thumb": f"SURAH {n1.upper()}"[:24], "items": items}


# heartfelt lines (no reward or promise is claimed that the sources do not give)
LONG_MID = "اگر یہ ویڈیو آپ کے دل کو اچھی لگ رہی ہے، تو ابھی اسے اپنے گھر والوں کو بھیج دیں، اور چینل سبسکرائب کر لیں۔"
LONG_OUTROS = [
    "نیکی کی بات آگے پہنچانا بھی نیکی ہے۔ یہ ویڈیو اپنے پیاروں کے ساتھ ضرور شیئر کریں، اور ایسی مزید ویڈیوز کے لیے چینل سبسکرائب کریں۔ اللہ حافظ۔",
    "کیا پتا آپ کا ایک شیئر کسی پریشان دل کو اللہ کی یاد دلا دے۔ یہ ویڈیو آگے ضرور بھیجیں، اور چینل سبسکرائب کر لیں۔ اللہ حافظ۔",
    "اپنی امی، ابو اور بہن بھائیوں کو یہ ویڈیو بھیجیں تاکہ وہ بھی سیکھ سکیں، اور روز نئی ویڈیو کے لیے چینل سبسکرائب کریں۔ اللہ حافظ۔",
]
DUA_GROUPS = {
    "daily": ("Roz Ki 18 Masnoon Duaen", "روز کی اٹھارہ مسنون دعائیں",
              [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 20, 28, 29, 30, 31, 35, 32]),
    "quran": ("Qurani Duaen aur Azkaar (18)", "قرآنی دعائیں اور اذکار",
              [10, 11, 12, 13, 14, 15, 17, 18, 22, 23, 24, 25, 26, 19, 21, 27, 33, 34]),
    "quran2": ("Quran ki 17 Duaen (Rabbana aur Rabbi)", "قرآن کی سترہ دعائیں",
               list(range(36, 53))),
    # Round 3: 13 Quranic + 5 Masnoon duas, never made in a video before (see deen_content.py, DUAS 53-70)
    "quran3": ("Nayi Qurani aur Masnoon Duaen (18)", "نئی قرآنی اور مسنون دعائیں",
               list(range(53, 71))),
}


def _check_verified(kind, ids):
    """Refuse to make the video if any item is not in the verified list."""
    v = deen.VERIFIED
    for i in ids:
        if kind == "naam":
            ok = v["names"].get(str(i), {})
            # must match the standard list (Tirmidhi) letter by letter, or be spelled exactly as in the Quran
            if not (ok.get("letters_match_list") or ok.get("found_in_quran")):
                raise RuntimeError(f"naam {i + 1} is not verified - refusing to make the video")
        elif kind == "quran":
            if not qpart(i).get("items"):
                raise RuntimeError(f"Quran part {i} is missing in deen_quran.json - refusing to make the video")
        else:
            if str(i) not in v["duas"]:
                raise RuntimeError(f"dua {i} is not verified - refusing to make the video")


def _items(part):
    """Each item: dict with everything render() needs + the voice lines."""
    out = []
    if part[0] == "naam":
        _, a, b = part
        ids = list(range(a, b))
        _check_verified("naam", ids)
        for i in ids:
            ar, roman, mean_r, mean_u = NAMES[i]
            p = deen.plain(ar)
            out.append(dict(
                head="ALLAH KE 99 NAAM", icon="2728", sub=f"Naam number {i + 1} / 99", arabic=ar, ar_size=420,
                translit=roman, label="MATLAB", meaning=mean_r, source="",
                # the Arabic name is only SHOWN (correct harakat); an Urdu voice would mispronounce it
                voice=[f"نام نمبر {URDU_1_99[i]}", f"اس کا مطلب ہے: {mean_u}"], mean_idx=1,
                chapter=f"{i + 1}. {roman} - {mean_r}"))
    elif part[0] == "quran":
        _check_verified("quran", [part[1]])
        prev = None
        for it in qpart(part[1])["items"]:
            s, n = it["surah"], it["ayat"]
            voice, chapter = [], None
            if prev != (s, n - 1):  # a surah (or a new range of it) starts here
                last = max(x["ayat"] for x in qpart(part[1])["items"] if x["surah"] == s)
                total = it.get("surah_total") or SURAH_AYAAT.get(s)
                if n == 1:
                    head_line, chapter = it["name_u"], it["name_r"]
                elif total and last == total and last - n + 1 == 10:
                    head_line, chapter = f"{it['name_u']} کی آخری دس آیات", f"{it['name_r']} - Aakhri 10 Aayaat"
                else:
                    head_line, chapter = f"{it['name_u']}، آیت نمبر {urdu_num(n)} سے", f"{it['name_r']} - Ayat {n} se"
                voice.append(head_line)
            voice.append(it["urdu"].replace("ﷺ", URDU_SAW))
            out.append(dict(
                head="QURAN PAK", icon="1f4d6", sub=it["name_r"], arabic=it["arabic"], ar_size=230,
                translit=f"Ayat {n}", label="URDU TARJUMA", meaning=it["urdu"], meaning_urdu=True,
                source="Tarjuma: Maulana Fateh Muhammad Jalandhari", voice=voice, mean_idx=len(voice) - 1,
                chapter=chapter))
            prev = (s, n)
    else:
        title_r, title_u, ids = DUA_GROUPS[part[1]]
        _check_verified("dua", ids)
        for i in ids:
            t_r, t_u, _typed, tr, mean_r, mean_u, src = DUAS[i]
            out.append(dict(
                head="MASNOON DUA", icon="1f932", sub=t_r, arabic=deen.VERIFIED["duas"][str(i)]["arabic"],
                ar_size=230, translit=tr, label="TARJUMA", meaning=mean_r, source=f"Hawala: {src}",
                voice=[t_u, f"اس کا ترجمہ ہے: {mean_u}"], mean_idx=1, chapter=f"{t_r} ({src})"))
    return out


def _intro_outro(part, items):
    if part[0] == "naam":
        _, a, b = part
        intro = f"آئیے اللہ تعالیٰ کے خوبصورت نام سیکھتے ہیں، نام نمبر {URDU_1_99[a]} سے {URDU_1_99[b - 1]} تک، اردو مطلب کے ساتھ۔"
    elif part[0] == "quran":
        intro = f"آئیے پڑھتے اور سمجھتے ہیں: {qpart(part[1])['title_u']}، مولانا فتح محمد جالندھری کے اردو ترجمے کے ساتھ۔"
    else:
        intro = f"آئیے سیکھتے ہیں: {DUA_GROUPS[part[1]][1]}، اردو ترجمہ اور حوالے کے ساتھ۔"
    outro = LONG_OUTROS[sum(map(ord, str(part))) % len(LONG_OUTROS)]
    items[len(items) // 2]["voice"] = items[len(items) // 2]["voice"] + [LONG_MID]
    items[0]["voice"] = [intro] + items[0]["voice"]
    items[0]["mean_idx"] += 1
    items[-1]["voice"] = items[-1]["voice"] + [outro]
    items[-1]["cta"] = True


def next_part(history):
    """The hand-made parts first, then the rest of the Quran piece by piece; then everything again."""
    done = len([h for h in history if h.get("format") == "deen_long"])
    if done < len(PARTS):
        return PARTS[done]
    n_auto = len(auto_chunks()[1])
    k = (done - len(PARTS)) % (n_auto + len(PARTS))
    return ("quran", f"auto:{k}") if k < n_auto else PARTS[k - n_auto]


def make_long(M, workdir, final, history):
    deen.make(M)
    import os
    forced = os.getenv("DEEN_LONG_PART", "")  # bank repair: make exactly this part, e.g. "naam:33"
    if forced:
        kind, key = forced.split(":", 1)
        part = (kind, key) if key.startswith("auto:") else next(p for p in PARTS if p[0] == kind and str(p[1]) == key)
    else:
        part = next_part(history)
    items = _items(part)
    _intro_outro(part, items)

    # 1) measure the voice so the whole video comes out ~8 minutes:
    #    the left-over time is spread as calm pauses after each item (time to read along)
    durs = []
    for k, it in enumerate(items):
        d = 0.6
        for j, line in enumerate(it["voice"]):
            d += (M.tts(line, workdir / f"m{k}_{j}.mp3", 30.0) or 1.5) + GAP
        durs.append(d)
    spare = TARGET - sum(durs)
    tail = max(2.6, min(22.0, spare / len(items)))
    M.log(f"deen long: {len(items)} items, voice {sum(durs):.0f}s, pause {tail:.1f}s each")

    # 2) one clip per item (same colours all through), joined, then made 16:9
    pal = random.choice(deen.PALETTES)
    clips, chapters, t = [], [], 0.0
    for k, it in enumerate(items):
        cw = workdir / f"c{k:03d}"
        cw.mkdir(parents=True, exist_ok=True)
        clip = workdir / f"c{k:03d}.mp4"
        deen.render(cw, clip, it["head"], it["icon"], it["sub"], it["arabic"], M.S(it["ar_size"]), it["translit"],
                    it["label"], it["meaning"], it["source"], it["voice"], cta=it.get("cta", False),
                    mean_idx=it["mean_idx"], pal=pal, tail=tail + (2.6 if it.get("cta") else 0),
                    meaning_urdu=it.get("meaning_urdu", False))
        if it.get("chapter"):
            chapters.append(f"{int(t // 60)}:{int(t % 60):02d} {it['chapter']}")
        t += M.probe_duration(clip)
        clips.append(clip)
    lst = workdir / "list.txt"
    lst.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")
    vertical = workdir / "vertical.mp4"
    M.run([M.FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vertical)])
    LW, LH = M.S(3840), M.S(2160)
    fc = (f"[0:v]split[a][b];[a]scale={LW // 4}:{LH // 4}:force_original_aspect_ratio=increase,"
          f"crop={LW // 4}:{LH // 4},boxblur=12:3,scale={LW}:{LH},eq=brightness=-0.08[bg];"
          f"[b]scale=-2:{LH}[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p[v]")
    M.run([M.FFMPEG, "-y", "-i", str(vertical), "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
           "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-threads", "4", "-c:a", "copy",
           "-movflags", "+faststart", str(final)])

    thumbnail(M, part, items, pal, final.with_suffix(".jpg"), workdir)
    return meta(part, items, chapters, t)


# ------------------------------------------------------------------ thumbnail
def thumbnail(M, part, items, pal, path, workdir):
    """1280x720: dark green/gold, big Arabic of the first item, 3 big words people click on."""
    w, h = 1280, 720
    top, bot, gold = pal
    img = Image.new("RGB", (w, h), bot)
    px = img.load()
    for y in range(h):  # vertical gradient
        k = y / h
        c = tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3))
        for x in range(w):
            px[x, y] = c
    img = img.convert("RGBA")
    d = deen.ImageDraw.Draw(img)
    d.rectangle([10, 10, w - 10, h - 10], outline=gold + (255,), width=10)
    # soft gold glow behind the Arabic on the right
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    deen.ImageDraw.Draw(glow).ellipse([w - 600, h // 2 - 280, w - 40, h // 2 + 280], fill=gold + (70,))
    from PIL import ImageFilter
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(40)))
    d = deen.ImageDraw.Draw(img)
    try:
        # Arabic of the first name / dua, verified text only
        ar = deen.arabic_block(items[0]["arabic"], 560, 420, 200 if part[0] == "naam" else 90, (255, 250, 236))  # noqa
        img.paste(ar, (w - 40 - ar.width, (h - ar.height) // 2), ar)
    except Exception as e:  # never stop the upload for the thumbnail
        M.log("thumbnail arabic skipped:", e)
    if part[0] == "naam":
        _, a, b = part
        lines = [("ALLAH KE", 92, (255, 255, 255)), ("99 NAAM", 120, gold), (f"NAAM {a + 1}-{b}", 64, (255, 255, 255)),
                 ("Urdu Matlab", 54, gold)]
    elif part[0] == "quran":
        lines = [("QURAN PAK", 96, (255, 255, 255)), (qpart(part[1])["thumb"], 100, gold),
                 ("Urdu Tarjuma", 60, (255, 255, 255)), ("Arabic + Urdu", 50, gold)]
    else:
        name = DUA_GROUPS[part[1]][0]
        lines = [("MASNOON", 96, (255, 255, 255)), ("DUAEN", 120, gold), ({"daily": "ROZ KI 18 DUAEN", "quran": "QURANI DUAEN", "quran2": "RABBANA DUAEN", "quran3": "QURAN AUR SUNNAT"}[part[1]], 60, (255, 255, 255)),
                 ("Tarjuma + Hawala", 50, gold)]
    fitted = [(M.fit_text(text, 640, 200, size, "Black"), col) for text, size, col in lines]
    total = sum(len(wl) * int(sz * 1.1) + 12 for (f, wl, sz), col in fitted)
    y = (h - total) // 2
    for (f, wl, sz), col in fitted:
        for word in wl:
            d.text((60, y), word, font=f, fill=col, stroke_width=max(4, sz // 12), stroke_fill=(0, 0, 0))
            y += int(sz * 1.1)
        y += 12
    img.convert("RGB").save(path, quality=92)
    M.log("thumbnail ready:", path.name)


def meta(part, items, chapters, t):
    mins = round(t / 60)
    chap = "\n".join(chapters)
    if part[0] == "naam":
        _, a, b = part
        k = a // 33 + 1
        title = f"Allah Ke 99 Naam (Part {k}/3) | Naam {a + 1}-{b} Urdu Matlab Ke Saath 🤍 Asma ul Husna"
        desc = (f"Allah Ta'ala ke 99 khoobsurat naam - naam number {a + 1} se {b} tak, har naam ka Urdu matlab "
                f"({mins} minute).\n\nHar naam ke Arabic alfaaz Asma-ul-Husna ki standard fehrist (Tirmidhi) se harf-ba-harf mila kar check kiye gaye hain.\n\n{chap}\n\n"
                "Ye video apne ghar walon ko share karein aur channel subscribe karein 🤍\n\n"
                "#allah #asmaulhusna #99namesofallah #islam #urdu")
        tags = ["allah ke 99 naam", "asma ul husna", "99 names of allah", "allah ke 99 naam urdu tarjuma ke sath",
                "allah names with meaning in urdu", "asma ul husna with urdu translation", "allah ke naam",
                "islamic video urdu", f"allah ke 99 naam part {k}"]
    elif part[0] == "quran":
        q = qpart(part[1])
        title = f"{q['title_r']} 📖 Quran Pak Arabic + Urdu"
        desc = (f"{q['title_r']} - har ayat Arabic mein, Urdu tarjume ke saath ({mins} minute).\n\n"
                "Arabic matn quran.com se liya gaya hai, aur Urdu tarjuma Maulana Fateh Muhammad Jalandhari ka hai "
                "(bilkul waisa hi, koi lafz badla nahi gaya).\n\n"
                f"{chap}\n\nYe video apne ghar walon ko share karein aur channel subscribe karein 📖\n\n"
                "#quran #qurantranslation #urdutarjuma #islam #urdu")
        tags = ["quran urdu tarjuma", "quran with urdu translation", "quran urdu translation", "tarjuma quran",
                q["title_r"].lower()[:60], "fateh muhammad jalandhari", "islamic video urdu", "quran pak"]
    else:
        name, _u, ids = DUA_GROUPS[part[1]]
        title = f"{name} 🤲 Arabic, Urdu Tarjuma aur Hawala Ke Saath"
        desc = (f"{name} - har dua Arabic mein, Urdu tarjume aur hawale ke saath ({mins} minute).\n\n"
                f"Arabic alfaaz Quran-e-Pak aur Hisn al-Muslim se mila kar check kiye gaye hain.\n\n{chap}\n\n"
                "Ye duaen yaad karein aur apne ghar walon ko share karein 🤲\n\n#dua #masnoondua #islam #urdu")
        tags = ["masnoon duain", "masnoon dua", "dua in urdu", "daily duas in urdu", "roz ki duain",
                "qurani duain", "dua with urdu translation", "islamic video urdu", "hisnul muslim urdu"]
    key = f"long:{part[0]}:{part[1]}"
    return {"format": "deen_long", "key": key, "keys": [], "title": title[:100], "description": desc,
            "tags": tags, "made_for_kids": False, "channel": "deen", "long": True}
