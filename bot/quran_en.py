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
