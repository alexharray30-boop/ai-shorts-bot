"""Islamic quiz round 2 (Dec 2026): questions about the Quran whose answers are checked against quran.com.

Every answer (number of aayaat, number of the surah) is compared with api.quran.com; the script stops
if even one is different. python tools/check_islami_quran.py  -> prints OK and the count
"""
import json
import sys
import urllib.request

# surah number -> (roman name, urdu name)
SURAH = {1: ("Surah Fatiha", "سورۃ الفاتحہ"), 2: ("Surah Baqarah", "سورۃ البقرہ"), 3: ("Surah Aal-e-Imran", "سورۃ آل عمران"),
         12: ("Surah Yusuf", "سورۃ یوسف"), 18: ("Surah Kahf", "سورۃ الکہف"), 19: ("Surah Maryam", "سورۃ مریم"),
         36: ("Surah Yaseen", "سورۃ یٰسین"), 47: ("Surah Muhammad", "سورۃ محمد"), 48: ("Surah Fath", "سورۃ الفتح"),
         49: ("Surah Hujurat", "سورۃ الحجرات"), 55: ("Surah Rahman", "سورۃ الرحمٰن"), 56: ("Surah Waqiah", "سورۃ الواقعہ"),
         62: ("Surah Jumuah", "سورۃ الجمعہ"), 67: ("Surah Mulk", "سورۃ الملک"), 73: ("Surah Muzzammil", "سورۃ المزمل"),
         102: ("Surah Takathur", "سورۃ التکاثر"), 103: ("Surah Asr", "سورۃ العصر"), 105: ("Surah Feel", "سورۃ الفیل"),
         108: ("Surah Kausar", "سورۃ الکوثر"), 110: ("Surah Nasr", "سورۃ النصر"), 112: ("Surah Ikhlas", "سورۃ الاخلاص"),
         113: ("Surah Falaq", "سورۃ الفلق"), 114: ("Surah Naas", "سورۃ الناس")}
URDU_NUM = {3: "تین", 4: "چار", 5: "پانچ", 6: "چھ", 7: "سات", 8: "آٹھ", 11: "گیارہ", 12: "بارہ", 18: "اٹھارہ",
            19: "انیس", 20: "بیس", 29: "انتیس", 30: "تیس", 36: "چھتیس", 47: "سینتالیس", 48: "اڑتالیس", 55: "پچپن",
            56: "چھپن", 67: "سڑسٹھ", 78: "اٹھہتر", 83: "تراسی", 96: "چھیانوے", 98: "اٹھانوے", 103: "ایک سو تین",
            105: "ایک سو پانچ", 108: "ایک سو آٹھ", 110: "ایک سو دس", 111: "ایک سو گیارہ", 112: "ایک سو بارہ",
            200: "دو سو", 286: "دو سو چھیاسی"}
AYAAT = {1: 7, 2: 286, 3: 200, 12: 111, 18: 110, 19: 98, 36: 83, 55: 78, 67: 30, 56: 96, 112: 4, 113: 5, 114: 6,
         108: 3, 102: 8, 62: 11, 49: 18, 73: 20, 48: 29}
NUMBER = [36, 18, 19, 12, 55, 67, 56, 112, 47, 48, 105, 103, 110, 108]


def _opts(v, k):
    step = 1 if v < 10 else 2 if v < 40 else 3 if v < 100 else 4
    cands = [v + d * step for d in (-2, -1, 1, 2, 3)]
    cands = [c for c in cands if c > 0 and c != v][:3]
    opts = sorted(cands)
    pos = k % 4
    opts.insert(pos, v)
    return [str(o) for o in opts], pos


def questions():
    out, k = [], 0
    for s, v in AYAAT.items():
        r, u = SURAH[s]
        opts, pos = _opts(v, k)
        out.append((f"{r} mein kitni aayaat hain?", f"{u} میں کتنی آیات ہیں؟", opts, pos, URDU_NUM[v], ("ayaat", s, v)))
        k += 1
    for s in NUMBER:
        r, u = SURAH[s]
        opts, pos = _opts(s, k)
        out.append((f"{r} Quran Pak ki kaun se number ki surah hai?", f"{u} قرآن پاک کی کون سے نمبر کی سورت ہے؟",
                    opts, pos, URDU_NUM[s], ("number", s, s)))
        k += 1
    return out


def main():
    req = urllib.request.Request("https://api.quran.com/api/v4/chapters?language=en", headers={"User-Agent": "check"})
    chap = {c["id"]: c for c in json.load(urllib.request.urlopen(req, timeout=30))["chapters"]}
    bad = []
    for q in questions():
        kind, s, v = q[5]
        real = chap[s]["verses_count"] if kind == "ayaat" else chap[s]["id"]
        if real != v or q[2][q[3]] != str(v) or len(set(q[2])) != 4:
            bad.append((q[0], v, real))
    if bad:
        sys.exit(f"WRONG: {bad}")
    print(f"OK: {len(questions())} questions match quran.com")


if __name__ == "__main__":
    main()
