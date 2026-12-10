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
         112: ("Surah Al-Ikhlas", "سورۃ الاخلاص"), 113: ("Surah Al-Falaq", "سورۃ الفلق"), 114: ("Surah An-Nas", "سورۃ الناس")}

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
