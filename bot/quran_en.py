"""Daily Quran Verse (English): one ayat a day, in Quran order, for viewers in the US / UK / Canada.

Arabic from quran.com and the English translation of Marmaduke Pickthall (1930, public domain), both exactly
as the sources serve them (bot/quran_data.py). The English voice reads ONLY the English translation - never
Arabic. Nothing is written by hand.
"""
import deen
import kids
import quran_data

M = None
VOICE = "en-US-AndrewNeural"
EDITION = "en.pickthall"
CTA = [
    "If this verse touched your heart, share it with someone you love, and subscribe for a new verse every day.",
    "Send this to a friend who needs these words today, and subscribe so you never miss a verse.",
    "Your one share could remind someone of Allah today. Please share it, and subscribe for more.",
    "Subscribe for one verse of the Holy Quran every day, and share it with your family.",
]


def make(main_module):
    global M
    M = main_module
    kids.M = main_module
    deen.M = main_module
    kids.STYLE.update(voice=VOICE)
    return pick


def ok(arabic, english):
    return 40 <= len(english) <= 260 and len(arabic.split()) <= 35


def pick(workdir, final, history, force_format=None):
    used = set()
    for h in history:
        used.add(h.get("key", ""))
        used.update(h.get("keys", []))
    q = quran_data.load(M.OUT / "quran_cache.json")
    en = quran_data.load_edition(EDITION, M.OUT / "quran_en_cache.json")
    s, n = next(k for k in sorted(q["ayat"]) if f"verse:{k[0]}:{k[1]}" not in used and ok(q["ayat"][k][0], en[k]))
    ar, text, name = q["ayat"][(s, n)][0], en[(s, n)], q["names"][s]
    voice = ["A verse from the Holy Quran.", text, CTA[(s * 7 + n) % len(CTA)]]
    deen.render(workdir, final, "HOLY QURAN", "1f4d6", f"Surah {name} • Verse {n}", ar, M.S(230), f"Quran {s}:{n}",
                "TRANSLATION", text, "Translation: Marmaduke Pickthall", voice, cta_text="Share  •  Subscribe")
    title = f"Daily Quran Verse 📖 Surah {name} {s}:{n} | English Translation #shorts"
    desc = (f"Surah {name}, verse {n} ({s}:{n})\n\n{ar}\n\n\"{text}\"\n(Translation: Marmaduke Pickthall)\n\n"
            "Arabic text from quran.com. One verse of the Holy Quran every day - subscribe and share with your family.\n\n"
            "#quran #quranverses #islamicreminder #islam #shorts")
    # what people in the US search on YouTube (YouTube suggestions, Dec 2026)
    tags = ["quran verses", "quran verses in english", "daily quran verse", "quran english translation",
            f"surah {name.lower()}", "daily quran reflection", "islamic reminder", "islamic reminder short",
            "quran verse of the day", "holy quran", "quran shorts", "islam", "muslim"]
    return {"format": "verse", "key": f"verse:{s}:{n}", "keys": [f"verse:{s}:{n}"], "title": title[:100],
            "description": desc, "tags": tags, "made_for_kids": False, "channel": "quran_en", "lang": "en",
            "category": "27"}


# ------------------------------------------------------------------ 8+ minute video (2 a week)
LONG_LETTERS = 5200  # English letters per video, about 8-10 minutes with calm pauses
TARGET = 510.0
LONG_MID = "If these verses are touching your heart, share this video with your family right now, and subscribe."
LONG_OUTRO = ("Thank you for reading the Holy Quran with us. Please share this video with someone you love, "
              "and subscribe for more.")


def make_long(main_module, workdir, final, history):
    """The next verses in Quran order (after the last long video), Arabic + Pickthall English, about 8-10 minutes.
    The verses are marked as used, so the daily Shorts never repeat them."""
    import random
    make(main_module)
    q = quran_data.load(M.OUT / "quran_cache.json")
    en = quran_data.load_edition(EDITION, M.OUT / "quran_en_cache.json")
    # start right after the furthest verse used so far (Shorts or long), so nothing is ever repeated
    last = (1, 0)
    for h in history:
        for k in h.get("keys", []) + [h.get("key", "")]:
            if k.startswith("verse:"):
                _, a, b = k.split(":")
                last = max(last, (int(a), int(b)))
    order = [k for k in sorted(q["ayat"]) if k > last] or sorted(q["ayat"])
    picked, letters = [], 0
    for k in order:
        picked.append(k)
        letters += len(en[k])
        if letters >= LONG_LETTERS and k[1] == q["counts"][k[0]] or letters >= LONG_LETTERS * 1.4:
            break
        if letters >= LONG_LETTERS and len(picked) >= 8:
            break
    items, prev = [], None
    for s, n in picked:
        voice = []
        if prev != (s, n - 1):
            voice.append(f"Chapter {s}, verse {n}.")
        voice.append(en[(s, n)])
        items.append(dict(s=s, n=n, voice=voice, chapter=f"Surah {q['names'][s]} {s}:{n}" if prev != (s, n - 1) else None))
        prev = (s, n)
    items[0]["voice"] = ["Verses from the Holy Quran, with English translation."] + items[0]["voice"]
    items[len(items) // 2]["voice"] = items[len(items) // 2]["voice"] + [LONG_MID]
    items[-1]["voice"] = items[-1]["voice"] + [LONG_OUTRO]
    durs = []
    for k, it in enumerate(items):
        d = 0.6
        for j, line in enumerate(it["voice"]):
            d += (M.tts(line, workdir / f"m{k}_{j}.mp3", 40.0) or 1.5) + 0.55
        durs.append(d)
    tail = max(2.6, min(14.0, (TARGET - sum(durs)) / len(items)))
    pal = random.choice(deen.PALETTES)
    clips, chapters, t = [], [], 0.0
    for k, it in enumerate(items):
        cw = workdir / f"c{k:03d}"
        cw.mkdir(parents=True, exist_ok=True)
        clip = workdir / f"c{k:03d}.mp4"
        s, n = it["s"], it["n"]
        mean_idx = it["voice"].index(en[(s, n)])
        deen.render(cw, clip, "HOLY QURAN", "1f4d6", f"Surah {q['names'][s]} • Verse {n}", q["ayat"][(s, n)][0], M.S(230),
                    f"Quran {s}:{n}", "TRANSLATION", en[(s, n)], "Translation: Marmaduke Pickthall", it["voice"],
                    cta=(k == len(items) - 1), mean_idx=mean_idx, pal=pal, tail=tail, cta_text="Share  •  Subscribe")
        if it["chapter"]:
            chapters.append(f"{int(t // 60)}:{int(t % 60):02d} {it['chapter']}")
        t += M.probe_duration(clip)
        clips.append(clip)
    lst = workdir / "list.txt"
    lst.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")
    vertical = workdir / "vertical.mp4"
    M.run([M.FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vertical)])
    kids.to_landscape(vertical, final)
    (s1, a1), (s2, b2) = picked[0], picked[-1]
    where = f"Surah {q['names'][s1]} {s1}:{a1}-{b2}" if s1 == s2 else f"Surah {q['names'][s1]} {s1}:{a1} to {q['names'][s2]} {s2}:{b2}"
    _long_thumb(final.with_suffix(".jpg"), q["names"][s1], f"{s1}:{a1}-{s2}:{b2}")
    return {"format": "verse_long", "key": f"verse_long:{s1}:{a1}", "keys": [f"verse:{s}:{n}" for s, n in picked],
            "last": list(picked[-1]), "long": True, "made_for_kids": False, "channel": "quran_en", "lang": "en",
            "category": "27",
            "title": f"Quran in English 📖 {where} | Arabic + English Translation"[:100],
            "description": (f"{where} - Arabic text with the English translation of Marmaduke Pickthall ({round(t / 60)} minutes).\n\n"
                            "Arabic text from quran.com; translation exactly as published.\n\n" + "\n".join(chapters) +
                            "\n\nSubscribe for a new verse every day and share with your family.\n\n#quran #quranverses #islam"),
            "tags": ["quran in english", "quran english translation", "quran verses in english", f"surah {q['names'][s1].lower()}",
                     "holy quran", "quran recitation with english translation", "islamic reminder", "daily quran reflection"]}


def _long_thumb(path, name, ref):
    from PIL import Image, ImageDraw
    w, h = 1280, 720
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=(int(12 * (1 - k) + 3 * k), int(20 * (1 - k) + 6 * k), int(52 * (1 - k) + 20 * k)))
    gold = (234, 196, 88)
    d.rectangle([10, 10, w - 10, h - 10], outline=gold, width=10)
    img = img.convert("RGBA")
    try:
        em = kids.emoji("1f4d6", 330, path.parent)
        img.alpha_composite(em, (w - 400, (h - 330) // 2))
    except Exception as e:
        M.log("thumbnail emoji skipped:", e)
    d = ImageDraw.Draw(img)
    y = 150
    for text, size, col in (("QURAN", 120, (255, 255, 255)), ("IN ENGLISH", 90, gold), (f"Surah {name}", 64, (255, 255, 255)), (ref, 54, gold)):
        f, wl, sz = M.fit_text(text, 760, 200, size, "Black")
        for word in wl:
            d.text((60, y), word, font=f, fill=col, stroke_width=max(4, sz // 12), stroke_fill=(5, 10, 30))
            y += int(sz * 1.1)
        y += 10
    img.convert("RGB").save(path, quality=92)
