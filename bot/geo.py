"""World Geography Quiz (English) for viewers in the US / UK / Canada / Australia.

Facts come only from the open mledoze/countries dataset (the data behind REST Countries, ODbL licence):
UN member states with exactly one capital and one currency. A few countries whose capital or status is
disputed or in transition are left out. Nothing is written by hand. 5 questions per Short.
"""
import json
import math
import random
import time
import urllib.request

from PIL import ImageDraw

import kids
import pk

M = None
VOICE = "en-US-AndrewNeural"
DATA_URL = "https://raw.githubusercontent.com/mledoze/countries/master/countries.json"
# capital disputed, more than one, or moving: never asked
SKIP = {"ISR", "PSE", "TWN", "XKX", "ESH", "IDN", "BOL", "ZAF", "CYP", "PRK", "KOR", "SSD", "MMR"}
LONG_INFO = {"geo": (["GEOGRAPHY", "QUIZ!"], "World geography quiz! How many can you get right?",
                     ["World Geography Quiz 🌍 Can You Get All {n}?", "Capitals & Currencies Quiz 🌍 {n} Questions",
                      "Only Geniuses Get {n}/{n} 🌍 Geography Quiz"])}
OUTRO = (["SUBSCRIBE", "& SHARE!"], "How many did you get right? Tell us in the comments, share this quiz with a friend, "
         "and subscribe for a new quiz every day!", "SUBSCRIBE  •  SHARE")
FOOTER = ("\n\nA new world geography quiz every day! Comment your score, share with a friend and subscribe 🔔\n"
          "Facts: mledoze/countries open dataset (UN member states).\n\n#geography #quiz #trivia #capitals #shorts")
TAGS = ["geography quiz", "geography quizzes", "geography quiz hard", "geography quiz countries", "capital cities quiz",
        "world capitals quiz", "world capitals trivia", "trivia quiz", "trivia quiz multiple choice", "trivia quiz hard",
        "general knowledge quiz", "quiz shorts"]  # US YouTube searches (Dec 2026)
_BANK = None


def _get():
    for k in range(5):
        try:
            req = urllib.request.Request(DATA_URL, headers={"User-Agent": "geo-quiz"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            time.sleep(3 + 4 * k)
    raise RuntimeError("could not load the countries dataset")


def bank():
    """[(key, question, [4 options], correct index, spoken answer)] - stable keys like 'geo:cap:PAK'."""
    global _BANK
    if _BANK is None:
        rows = []
        for c in _get():
            if not c.get("unMember") or c["cca3"] in SKIP:
                continue
            if len(c.get("capital", [])) != 1 or len(c.get("currencies", {})) != 1:
                continue
            rows.append((c["cca3"], c["name"]["common"], c["capital"][0], list(c["currencies"].values())[0]["name"],
                         c.get("region", "")))
        if len(rows) < 150:
            raise RuntimeError("countries dataset looks wrong - refusing")
        rows.sort()
        out = []
        for kind in ("cap", "rev", "cur"):
            for code, name, cap, cur, region in rows:
                rnd = random.Random(f"{kind}:{code}")
                same = [r for r in rows if r[0] != code and r[4] == region] or [r for r in rows if r[0] != code]
                if kind == "cap":
                    q, right, pool = f"What is the capital of {name}?", cap, [r[2] for r in same]
                elif kind == "rev":
                    q, right, pool = f"{cap} is the capital of which country?", name, [r[1] for r in same]
                else:
                    q, right, pool = f"What is the currency of {name}?", cur, [r[3] for r in same]
                wrong = sorted({p for p in pool if p.lower() != right.lower()})
                if len(wrong) < 3:
                    continue
                opts = rnd.sample(wrong, 3)
                pos = rnd.randrange(4)
                opts.insert(pos, right)
                out.append((f"geo:{kind}:{code}", q, opts, pos, right))
        rnd = random.Random(2026)
        rnd.shuffle(out)  # mix question types and countries, same order every run
        _BANK = out
    return _BANK


def make(main_module):
    global M
    M = main_module
    kids.M = main_module
    pk.M = main_module
    kids.STYLE.update(voice=VOICE, palettes=pk.PALETTES, long_info=LONG_INFO, play="LET'S GO!", footer=FOOTER,
                      round_lines=True, outro=OUTRO)
    kids.ROUND_SECONDS = 11.0
    return pick


def geo(workdir, final, used):
    key, q, opts, correct, ans = next((b for b in bank() if b[0] not in used), random.choice(bank()))
    pal = kids.FORCE_PAL or random.choice(pk.PALETTES)
    acc = pk._acc(pal)
    sc = kids.Scene(workdir, pal)
    head = pk.header("GEO QUIZ", "1f30d", workdir)
    card = pk.text_card(q, M.S(1900), M.S(900), M.S(150))
    letters = "ABCD"
    pills = [(pk.option_pill(letters[k], o, "normal", acc), pk.option_pill(letters[k], o, "right" if k == correct else "dim", acc))
             for k, o in enumerate(opts)]
    sc.fx_at("whoosh", 0, 0.7)
    sc.fx_at("pop", 0.35)
    ql = sc.say(q, 0.45, "q", max_len=5.4)
    cd = min(max(0.45 + ql + 0.3, 3.4), M.D - 4.4)
    reveal = cd + 3
    for k in range(3):
        sc.fx_at("tick", cd + k)
    sc.fx_at("ding", reveal, 0.9)
    sc.say(f"The answer is {ans}.", reveal + 0.15, "a", max_len=M.D - reveal - 0.4)
    ys = [M.S(2050) + k * M.S(300) for k in range(4)]
    conf = kids.Confetti(M.W / 2, ys[correct], reveal, n=90, seed=len(used))

    def draw(t):
        f, d = sc.base_frame(t)
        sc.paste(f, head, M.W / 2, M.S(-200) + M.S(560) * M.ease_out_back(t / 0.5))
        sc.paste(f, card, M.W / 2, M.S(1250), M.ease_out_back((t - 0.3) / 0.45))
        for k, (normal, after) in enumerate(pills):
            layer = after if t >= reveal else normal
            s = M.ease_out_back((t - (0.7 + k * 0.12)) / 0.35)
            if t >= reveal and k == correct:
                s *= 1.04 + 0.03 * math.sin(t * 8)
            sc.paste(f, layer, M.W / 2, ys[k], s)
        d = ImageDraw.Draw(f)
        kids.countdown(f, d, t, cd, M.W / 2, M.S(3330), acc)
        conf.draw(d, t)
        return f

    sc.encode(draw, final)
    return {"format": "geo", "key": key, "line": f"❓ {q}  ✅ {ans}", "title": "",
            "description": "World Geography Quiz 🌍 How many can you answer? Comment your score! 👇", "tags": TAGS}


def pick(workdir, final, history, force_format=None):
    meta = kids.pick_long(workdir, final, history, geo, rounds=5)
    meta.update(made_for_kids=False, channel="geo", lang="en", category="27")
    return meta
