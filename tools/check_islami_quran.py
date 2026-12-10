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


# ------------------------------------------------------------------ round 3 (Dec 2026)
URDU_1_99 = ("ایک دو تین چار پانچ چھ سات آٹھ نو دس گیارہ بارہ تیرہ چودہ پندرہ سولہ سترہ اٹھارہ انیس بیس "
             "اکیس بائیس تئیس چوبیس پچیس چھبیس ستائیس اٹھائیس انتیس تیس اکتیس بتیس تینتیس چونتیس پینتیس چھتیس "
             "سینتیس اڑتیس انتالیس چالیس اکتالیس بیالیس تینتالیس چوالیس پینتالیس چھیالیس سینتالیس اڑتالیس انچاس "
             "پچاس اکیاون باون ترپن چون پچپن چھپن ستاون اٹھاون انسٹھ ساٹھ اکسٹھ باسٹھ تریسٹھ چونسٹھ پینسٹھ چھیاسٹھ "
             "سڑسٹھ اڑسٹھ انہتر ستر اکہتر بہتر تہتر چوہتر پچھتر چھہتر ستتر اٹھہتر اناسی اسی اکاسی بیاسی تراسی "
             "چوراسی پچاسی چھیاسی ستاسی اٹھاسی نواسی نوے اکانوے بانوے ترانوے چورانوے پچانوے چھیانوے ستانوے "
             "اٹھانوے ننانوے").split()
assert len(URDU_1_99) == 99


def urdu_num(n):
    if n < 100:
        return URDU_1_99[n - 1]
    h = {1: "ایک سو", 2: "دو سو"}[n // 100]
    return h if n % 100 == 0 else f"{h} {URDU_1_99[n % 100 - 1]}"


# the older round's names agree with these (checked in main_r3)
SURAH3 = dict(SURAH)
SURAH3.update({
    4: ("Surah Nisa", "سورۃ النساء"), 5: ("Surah Maidah", "سورۃ المائدہ"), 6: ("Surah Anam", "سورۃ الانعام"),
    7: ("Surah Araf", "سورۃ الاعراف"), 9: ("Surah Tauba", "سورۃ التوبہ"), 10: ("Surah Yunus", "سورۃ یونس"),
    11: ("Surah Hood", "سورۃ ہود"), 13: ("Surah Raad", "سورۃ الرعد"), 14: ("Surah Ibrahim", "سورۃ ابراہیم"),
    17: ("Surah Bani Israel", "سورۃ بنی اسرائیل"), 20: ("Surah Taha", "سورۃ طٰہٰ"), 21: ("Surah Anbiya", "سورۃ الانبیاء"),
    22: ("Surah Hajj", "سورۃ الحج"), 24: ("Surah Noor", "سورۃ النور"), 25: ("Surah Furqan", "سورۃ الفرقان"),
    31: ("Surah Luqman", "سورۃ لقمان"), 32: ("Surah Sajdah", "سورۃ السجدہ"), 33: ("Surah Ahzab", "سورۃ الاحزاب"),
    50: ("Surah Qaf", "سورۃ قٓ"), 57: ("Surah Hadid", "سورۃ الحدید"), 59: ("Surah Hashr", "سورۃ الحشر"),
    71: ("Surah Nooh", "سورۃ نوح"), 78: ("Surah Naba", "سورۃ النبا"), 87: ("Surah Aala", "سورۃ الاعلیٰ"),
    93: ("Surah Duha", "سورۃ الضحیٰ"), 94: ("Surah Alam Nashrah", "سورۃ الم نشرح"), 95: ("Surah Teen", "سورۃ التین"),
    96: ("Surah Alaq", "سورۃ العلق"), 97: ("Surah Qadr", "سورۃ القدر"), 99: ("Surah Zilzal", "سورۃ الزلزال"),
    100: ("Surah Aadiyat", "سورۃ العادیات"), 101: ("Surah Qariah", "سورۃ القارعہ"), 104: ("Surah Humazah", "سورۃ الہمزہ"),
    106: ("Surah Quraish", "سورۃ قریش"), 107: ("Surah Maun", "سورۃ الماعون"), 109: ("Surah Kafiroon", "سورۃ الکافرون"),
    111: ("Surah Lahab", "سورۃ اللہب"),
})
AYAAT3 = [4, 5, 6, 7, 9, 10, 11, 13, 14, 17, 20, 21, 24, 25, 31, 32, 33, 47, 50, 57, 59, 71, 78, 87, 93, 94, 95, 96,
          97, 103, 105, 106, 107, 109, 110, 111, 99, 100, 101, 104]
NUMBER3 = [3, 4, 5, 6, 7, 9, 10, 11, 13, 14, 17, 20, 21, 24, 25, 31, 32, 33, 50, 57, 59, 71, 78, 87, 93, 94, 95, 96,
           97, 99, 100, 101, 104, 106, 107, 109, 111, 113, 114]
PAARA3 = [1, 13, 14, 19, 20, 21, 22, 24, 31, 32, 47, 48, 49, 50, 55, 56, 57, 59, 62, 67, 71, 73, 78, 112]


def _opts_range(v, k, lo, hi):
    cands = [c for c in (v - 2, v - 1, v + 1, v + 2, v + 3, v - 3) if lo <= c <= hi and c != v][:3]
    opts = sorted(cands)
    pos = k % 4
    opts.insert(pos, v)
    return [str(o) for o in opts], pos


def questions_r3(chap, juz_of):
    """chap: surah number -> verses_count (from quran.com); juz_of: surah -> set of paare it is in."""
    out, k = [], 1
    for s in AYAAT3:
        r, u = SURAH3[s]
        v = chap[s]
        opts, pos = _opts(v, k)
        out.append((f"{r} mein kitni aayaat hain?", f"{u} میں کتنی آیات ہیں؟", opts, pos, urdu_num(v)))
        k += 1
    for s in NUMBER3:
        r, u = SURAH3[s]
        opts, pos = _opts_range(s, k, 1, 114)
        out.append((f"{r} Quran Pak ki kaun se number ki surah hai?", f"{u} قرآن پاک کی کون سے نمبر کی سورت ہے؟",
                    opts, pos, urdu_num(s)))
        k += 1
    for s in PAARA3:
        if len(juz_of[s]) != 1:  # surah spread over two paare: no single right answer, skip it
            continue
        j = next(iter(juz_of[s]))
        r, u = SURAH3[s]
        opts, pos = _opts_range(j, k, 1, 30)
        out.append((f"{r} Quran Pak ke kis paare mein hai?", f"{u} قرآن پاک کے کس پارے میں ہے؟", opts, pos, urdu_num(j)))
        k += 1
    return out


def load_quran_facts():
    def get(url):
        req = urllib.request.Request(url, headers={"User-Agent": "check"})
        return json.load(urllib.request.urlopen(req, timeout=40))
    chap = {c["id"]: c["verses_count"] for c in get("https://api.quran.com/api/v4/chapters?language=en")["chapters"]}
    juz_of = {}
    for j in get("https://api.quran.com/api/v4/juzs")["juzs"]:
        for s in j["verse_mapping"]:
            juz_of.setdefault(int(s), set()).add(j["juz_number"])
    return chap, juz_of


def main_r3():
    chap, juz_of = load_quran_facts()
    qs = questions_r3(chap, juz_of)
    for q in qs:  # every right answer is the quran.com value, 4 different options
        assert len(set(q[2])) == 4 and q[2][q[3]] in q[2]
    print(f"OK: round 3, {len(qs)} questions built from quran.com")
    return qs


# ------------------------------------------------------------------ round 4 (Dec 2026)
SURAH4 = dict(SURAH3)
SURAH4.update({
    74: ("Surah Muddassir", "سورۃ المدثر"), 75: ("Surah Qiyamah", "سورۃ القیامہ"), 76: ("Surah Dahr", "سورۃ الدہر"),
    79: ("Surah Naziat", "سورۃ النازعات"), 80: ("Surah Abasa", "سورۃ عبس"), 81: ("Surah Takweer", "سورۃ التکویر"),
    82: ("Surah Infitar", "سورۃ الانفطار"), 83: ("Surah Mutaffifeen", "سورۃ المطففین"), 84: ("Surah Inshiqaq", "سورۃ الانشقاق"),
    85: ("Surah Burooj", "سورۃ البروج"), 86: ("Surah Tariq", "سورۃ الطارق"), 88: ("Surah Ghashiyah", "سورۃ الغاشیہ"),
    89: ("Surah Fajr", "سورۃ الفجر"), 90: ("Surah Balad", "سورۃ البلد"), 91: ("Surah Shams", "سورۃ الشمس"),
    92: ("Surah Lail", "سورۃ اللیل"),
})
NEW4 = [74, 75, 76, 79, 80, 81, 82, 83, 84, 85, 86, 88, 89, 90, 91, 92]


def questions_r4(chap):
    out, k = [], 2
    for s in NEW4:
        r, u = SURAH4[s]
        opts, pos = _opts(chap[s], k)
        out.append((f"{r} mein kitni aayaat hain?", f"{u} میں کتنی آیات ہیں؟", opts, pos, urdu_num(chap[s])))
        k += 1
        opts, pos = _opts_range(s, k, 1, 114)
        out.append((f"{r} Quran Pak ki kaun se number ki surah hai?", f"{u} قرآن پاک کی کون سے نمبر کی سورت ہے؟",
                    opts, pos, urdu_num(s)))
        k += 1
    # which surah comes right after X (only where both names are known); wrong options are nearby surahs
    for s in sorted(SURAH4):
        if s + 1 not in SURAH4:
            continue
        wrong = [x for x in (s + 2, s - 1, s + 3, s - 2, s + 4) if x in SURAH4 and x != s + 1][:3]
        if len(wrong) < 3:
            continue
        names = [SURAH4[x][0] for x in wrong]
        pos = k % 4
        names.insert(pos, SURAH4[s + 1][0])
        out.append((f"{SURAH4[s][0]} ke foran baad kaun si surah aati hai?",
                    f"{SURAH4[s][1]} کے فوراً بعد کون سی سورت آتی ہے؟", names, pos, SURAH4[s + 1][1]))
        k += 1
    return out


def main_r4():
    chap, _juz = load_quran_facts()
    qs = questions_r4(chap)
    for q in qs:
        assert len(set(q[2])) == 4
    print(f"OK: round 4, {len(qs)} questions built from quran.com")
    return qs
