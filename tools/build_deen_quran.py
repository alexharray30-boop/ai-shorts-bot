"""Builds bot/deen_quran.json: Quran parts for the Deen channel's 8+ minute videos.

Nothing here is typed by hand:
  * Arabic of every ayat  -> quran.com (Imlaei script), exactly as served
  * Urdu meaning          -> the published Urdu translation of Maulana Fateh Muhammad Jalandhari
                             (api.alquran.cloud edition "ur.jalandhry"), exactly as served
The script checks that both sources have the same ayat count for every surah.
python tools/build_deen_quran.py
"""
import json
import pathlib
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]

# surah number -> (roman name, urdu name)
NAMES = {18: ("Surah Al-Kahf", "سورۃ الکہف"), 55: ("Surah Ar-Rahman", "سورۃ الرحمٰن"), 67: ("Surah Al-Mulk", "سورۃ الملک"),
         93: ("Surah Ad-Duha", "سورۃ الضحیٰ"), 94: ("Surah Ash-Sharh", "سورۃ الم نشرح"), 95: ("Surah At-Tin", "سورۃ التین"),
         96: ("Surah Al-Alaq", "سورۃ العلق"), 97: ("Surah Al-Qadr", "سورۃ القدر"), 98: ("Surah Al-Bayyinah", "سورۃ البینہ"),
         99: ("Surah Az-Zalzalah", "سورۃ الزلزال"), 100: ("Surah Al-Adiyat", "سورۃ العادیات"),
         101: ("Surah Al-Qariah", "سورۃ القارعہ"), 102: ("Surah At-Takathur", "سورۃ التکاثر"), 103: ("Surah Al-Asr", "سورۃ العصر"),
         104: ("Surah Al-Humazah", "سورۃ الہمزہ"), 105: ("Surah Al-Fil", "سورۃ الفیل"), 106: ("Surah Quraish", "سورۃ قریش"),
         107: ("Surah Al-Maun", "سورۃ الماعون"), 108: ("Surah Al-Kausar", "سورۃ الکوثر"),
         109: ("Surah Al-Kafirun", "سورۃ الکافرون"), 110: ("Surah An-Nasr", "سورۃ النصر"), 111: ("Surah Al-Lahab", "سورۃ اللہب"),
         112: ("Surah Al-Ikhlas", "سورۃ الاخلاص"), 113: ("Surah Al-Falaq", "سورۃ الفلق"), 114: ("Surah An-Nas", "سورۃ الناس"),
         12: ("Surah Yusuf", "سورۃ یوسف"), 19: ("Surah Maryam", "سورۃ مریم"), 31: ("Surah Luqman", "سورۃ لقمان"),
         32: ("Surah As-Sajdah", "سورۃ السجدہ"), 36: ("Surah Yaseen", "سورۃ یٰسین"), 49: ("Surah Al-Hujurat", "سورۃ الحجرات"),
         56: ("Surah Al-Waqiah", "سورۃ الواقعہ"), 73: ("Surah Al-Muzzammil", "سورۃ المزمل"),
         74: ("Surah Al-Muddaththir", "سورۃ المدثر"), 75: ("Surah Al-Qiyamah", "سورۃ القیامہ"),
         76: ("Surah Ad-Dahr", "سورۃ الدہر"), 78: ("Surah An-Naba", "سورۃ النبا"), 79: ("Surah An-Naziat", "سورۃ النازعات"),
         80: ("Surah Abasa", "سورۃ عبس"), 81: ("Surah At-Takwir", "سورۃ التکویر"), 82: ("Surah Al-Infitar", "سورۃ الانفطار"),
         83: ("Surah Al-Mutaffifin", "سورۃ المطففین"), 84: ("Surah Al-Inshiqaq", "سورۃ الانشقاق"),
         85: ("Surah Al-Buruj", "سورۃ البروج"), 86: ("Surah At-Tariq", "سورۃ الطارق"), 87: ("Surah Al-Ala", "سورۃ الاعلیٰ"),
         88: ("Surah Al-Ghashiyah", "سورۃ الغاشیہ"), 89: ("Surah Al-Fajr", "سورۃ الفجر"), 90: ("Surah Al-Balad", "سورۃ البلد"),
         91: ("Surah Ash-Shams", "سورۃ الشمس"), 92: ("Surah Al-Layl", "سورۃ اللیل")}

# part key -> (title roman, title urdu, thumbnail words, [(surah, first ayat, last ayat or None = till the end)])
PARTS = {
    "akhri10": ("Quran ki Aakhri 10 Surtein Urdu Tarjume ke Saath", "قرآن کی آخری دس سورتیں", "AAKHRI 10 SURTEIN",
                [(s, 1, None) for s in range(105, 115)]),
    "mulk": ("Surah Al-Mulk Urdu Tarjume ke Saath", "سورۃ الملک", "SURAH MULK", [(67, 1, None)]),
    "s99": ("Surah Zalzalah se Surah Humazah tak Urdu Tarjume ke Saath", "سورۃ الزلزال سے سورۃ الہمزہ تک", "6 SURTEIN",
            [(s, 1, None) for s in range(99, 105)]),
    "kahf": ("Surah Al-Kahf ki Pehli aur Aakhri 10 Aayaat Urdu Tarjume ke Saath", "سورۃ الکہف کی پہلی اور آخری دس آیات",
             "SURAH KAHF", [(18, 1, 10), (18, 101, 110)]),
    "rahman": ("Surah Ar-Rahman Urdu Tarjume ke Saath", "سورۃ الرحمٰن", "SURAH RAHMAN", [(55, 1, None)]),
    "s93": ("Surah Ad-Duha se Surah Al-Bayyinah tak Urdu Tarjume ke Saath", "سورۃ الضحیٰ سے سورۃ البینہ تک", "6 SURTEIN",
            [(s, 1, None) for s in range(93, 99)]),
    # Round 5 (Dec 2026): 20 more parts
    "naba": ("Surah An-Naba Urdu Tarjume ke Saath", "سورۃ النبا", "SURAH NABA", [(78, 1, None)]),
    "naziat": ("Surah An-Naziat Urdu Tarjume ke Saath", "سورۃ النازعات", "SURAH NAZIAT", [(79, 1, None)]),
    "abasa": ("Surah Abasa aur Surah At-Takwir Urdu Tarjume ke Saath", "سورۃ عبس اور سورۃ التکویر", "ABASA • TAKWIR",
              [(80, 1, None), (81, 1, None)]),
    "infitar": ("Surah Al-Infitar aur Surah Al-Mutaffifin Urdu Tarjume ke Saath", "سورۃ الانفطار اور سورۃ المطففین",
                "INFITAR • MUTAFFIFIN", [(82, 1, None), (83, 1, None)]),
    "inshiqaq": ("Surah Al-Inshiqaq, Al-Buruj aur At-Tariq Urdu Tarjume ke Saath", "سورۃ الانشقاق، البروج اور الطارق",
                 "3 SURTEIN", [(84, 1, None), (85, 1, None), (86, 1, None)]),
    "ala": ("Surah Al-Ala, Al-Ghashiyah aur Al-Fajr Urdu Tarjume ke Saath", "سورۃ الاعلیٰ، الغاشیہ اور الفجر", "3 SURTEIN",
            [(87, 1, None), (88, 1, None), (89, 1, None)]),
    "balad": ("Surah Al-Balad, Ash-Shams aur Al-Layl Urdu Tarjume ke Saath", "سورۃ البلد، الشمس اور اللیل", "3 SURTEIN",
              [(90, 1, None), (91, 1, None), (92, 1, None)]),
    "yaseen1": ("Surah Yaseen (Part 1/2) Ayat 1-40 Urdu Tarjume ke Saath", "سورۃ یٰسین، پہلا حصہ", "SURAH YASEEN",
                [(36, 1, 40)]),
    "yaseen2": ("Surah Yaseen (Part 2/2) Ayat 41-83 Urdu Tarjume ke Saath", "سورۃ یٰسین، دوسرا حصہ", "SURAH YASEEN",
                [(36, 41, None)]),
    "waqiah": ("Surah Al-Waqiah Urdu Tarjume ke Saath", "سورۃ الواقعہ", "SURAH WAQIAH", [(56, 1, None)]),
    "muzzammil": ("Surah Al-Muzzammil aur Al-Muddaththir Urdu Tarjume ke Saath", "سورۃ المزمل اور سورۃ المدثر",
                  "MUZZAMMIL • MUDDATHTHIR", [(73, 1, None), (74, 1, None)]),
    "qiyamah": ("Surah Al-Qiyamah aur Ad-Dahr Urdu Tarjume ke Saath", "سورۃ القیامہ اور سورۃ الدہر", "QIYAMAH • DAHR",
                [(75, 1, None), (76, 1, None)]),
    "hujurat": ("Surah Al-Hujurat Urdu Tarjume ke Saath", "سورۃ الحجرات", "SURAH HUJURAT", [(49, 1, None)]),
    "luqman": ("Surah Luqman Urdu Tarjume ke Saath", "سورۃ لقمان", "SURAH LUQMAN", [(31, 1, None)]),
    "sajdah": ("Surah As-Sajdah Urdu Tarjume ke Saath", "سورۃ السجدہ", "SURAH SAJDAH", [(32, 1, None)]),
    "maryam1": ("Surah Maryam (Part 1/2) Ayat 1-40 Urdu Tarjume ke Saath", "سورۃ مریم، پہلا حصہ", "SURAH MARYAM",
                [(19, 1, 40)]),
    "maryam2": ("Surah Maryam (Part 2/2) Ayat 41-98 Urdu Tarjume ke Saath", "سورۃ مریم، دوسرا حصہ", "SURAH MARYAM",
                [(19, 41, None)]),
    "yusuf1": ("Surah Yusuf (Part 1/3) Ayat 1-38 Urdu Tarjume ke Saath", "سورۃ یوسف، پہلا حصہ", "SURAH YUSUF",
               [(12, 1, 38)]),
    "yusuf2": ("Surah Yusuf (Part 2/3) Ayat 39-79 Urdu Tarjume ke Saath", "سورۃ یوسف، دوسرا حصہ", "SURAH YUSUF",
               [(12, 39, 79)]),
    "yusuf3": ("Surah Yusuf (Part 3/3) Ayat 80-111 Urdu Tarjume ke Saath", "سورۃ یوسف، تیسرا حصہ", "SURAH YUSUF",
               [(12, 80, None)]),
}


def get(url):
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "deen-quran-build"})
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception:
            time.sleep(3 + 3 * k)
    raise RuntimeError(f"could not load {url}")


def main():
    out = {}
    cache = {}
    for key, (title_r, title_u, thumb, ranges) in PARTS.items():
        items = []
        for s, a, b in ranges:
            if s not in cache:
                ar = get(f"https://api.quran.com/api/v4/quran/verses/imlaei?chapter_number={s}")["verses"]
                ur = get(f"https://api.alquran.cloud/v1/surah/{s}/ur.jalandhry")["data"]["ayahs"]
                if len(ar) != len(ur):
                    raise SystemExit(f"surah {s}: {len(ar)} Arabic vs {len(ur)} Urdu ayat - stopping")
                for v, u in zip(ar, ur):
                    if int(v["verse_key"].split(":")[1]) != u["numberInSurah"]:
                        raise SystemExit(f"surah {s}: ayat numbers do not line up - stopping")
                cache[s] = [(v["text_imlaei"], u["text"]) for v, u in zip(ar, ur)]
            last = b or len(cache[s])
            for n in range(a, last + 1):
                arabic, urdu = cache[s][n - 1]
                items.append({"surah": s, "ayat": n, "name_r": NAMES[s][0], "name_u": NAMES[s][1],
                              "arabic": arabic, "urdu": urdu})
        out[key] = {"title_r": title_r, "title_u": title_u, "thumb": thumb, "items": items}
        print(f"{key}: {len(items)} ayat, Urdu {sum(len(i['urdu']) for i in items)} letters")
    (ROOT / "bot" / "deen_quran.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("written bot/deen_quran.json")


if __name__ == "__main__":
    main()
