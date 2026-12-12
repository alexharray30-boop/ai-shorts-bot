"""World Geography Quiz (English) for viewers in the US / UK / Canada / Australia.

Facts come only from the open mledoze/countries dataset (the data behind REST Countries, ODbL licence):
UN member states with exactly one capital and one currency. A few countries whose capital or status is
disputed or in transition are left out. Nothing is written by hand. 5 questions per Short.
"""
import json
import math
import pathlib

import geomap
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
INFO = {}       # cca3 -> (name, lon, lat, area km2, region, subregion)  (map pin: Natural Earth label point)
NAME2CODE = {}
CLEAR_NAMES = {"Congo": "Republic of the Congo", "DR Congo": "Democratic Republic of the Congo"}
CONTINENTS = ["Africa", "Asia", "Europe", "North America", "South America", "Oceania"]
TRANSCONTINENTAL = {"RUS", "TUR", "KAZ", "AZE", "GEO", "ARM", "EGY", "TLS", "PAN"}


def _continent(code, region, subregion):
    if code in TRANSCONTINENTAL:
        return None
    if region == "Americas":
        return "South America" if subregion == "South America" else "North America"
    return region if region in CONTINENTS else None


def _get():
    snap = pathlib.Path(__file__).resolve().parents[1] / "data" / "countries_snapshot.json"
    if snap.exists():  # copy kept in the repo, so the quiz never depends on a website
        return json.loads(snap.read_text(encoding="utf-8"))
    for k in range(5):
        try:
            req = urllib.request.Request(DATA_URL, headers={"User-Agent": "geo-quiz"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            time.sleep(3 + 4 * k)
    raise RuntimeError("could not load the countries dataset")


def _bigger(area, count=6000):
    """'Which of these countries is the largest by area?' - only when the largest is at least 1.5x the next one,
    so the answer can never be in doubt (small border disputes don't matter). Stable keys geo:big:A|B|C|D."""
    names = sorted(area)
    rnd = random.Random("bigger-2026")
    out, seen = [], set()
    for _ in range(count * 30):
        if len(out) >= count:
            break
        four = rnd.sample(names, 4)
        by = sorted(four, key=lambda n: -area[n])
        if area[by[0]] < 1.5 * area[by[1]]:
            continue
        key = "geo:big:" + "|".join(sorted(four))
        if key in seen:
            continue
        seen.add(key)
        out.append((key, "Which of these countries is the largest by area?", four, four.index(by[0]), by[0]))
    return out


def bank():
    """[(key, question, [4 options], correct index, spoken answer)] - stable keys like 'geo:cap:PAK'."""
    global _BANK
    if _BANK is None:
        rows, sub_of, area = [], {}, {}
        for c in _get():
            c["name"]["common"] = CLEAR_NAMES.get(c["name"]["common"], c["name"]["common"])
            if not c.get("unMember") or c["cca3"] in SKIP:
                continue
            if len(c.get("capital", [])) != 1 or len(c.get("currencies", {})) != 1:
                continue
            rows.append((c["cca3"], c["name"]["common"], c["capital"][0], list(c["currencies"].values())[0]["name"],
                         c.get("region", "")))
            sub_of[c["cca3"]] = c.get("subregion", "")
            if c.get("area", 0) > 0:
                area[c["name"]["common"]] = c["area"]
            if c.get("label"):
                INFO[c["cca3"]] = (c["name"]["common"], c["label"][1], c["label"][0], c.get("area") or 1000.0,
                                   c.get("region", ""), c.get("subregion", ""))
                NAME2CODE[c["name"]["common"]] = c["cca3"]
        if len(rows) < 150:
            raise RuntimeError("countries dataset looks wrong - refusing")
        rows.sort()
        out = []
        for kind in ("cap", "rev", "cur", "con"):
            for code, name, cap, cur, region in rows:
                rnd = random.Random(f"{kind}:{code}")
                same = [r for r in rows if r[0] != code and r[4] == region] or [r for r in rows if r[0] != code]
                if kind == "cap":
                    q, right, pool = f"What is the capital of {name}?", cap, [r[2] for r in same]
                elif kind == "rev":
                    q, right, pool = f"{cap} is the capital of which country?", name, [r[1] for r in same]
                elif kind == "cur":
                    q, right, pool = f"What is the currency of {name}?", cur, [r[3] for r in same]
                else:
                    cont = _continent(code, region, sub_of.get(code, ""))
                    if not cont:
                        continue
                    q, right, pool = f"On which continent is {name}?", cont, [c for c in CONTINENTS if c != cont]
                wrong = sorted({p for p in pool if p.lower() != right.lower()})
                if len(wrong) < 3:
                    continue
                opts = rnd.sample(wrong, 3)
                pos = rnd.randrange(4)
                opts.insert(pos, right)
                out.append((f"geo:{kind}:{code}", q, opts, pos, right))
        rnd = random.Random(2026)
        rnd.shuffle(out)  # mix question types and countries, same order every run
        out += _bigger(area)  # after those: thousands of "which is the largest" questions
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


def _cameras(key, ans, opts):
    """(camera before the answer, camera after it, country to pin, pin before the answer?)"""
    kind = key.split(":")[1]
    if kind == "big":
        code = NAME2CODE[ans]
        pts = [INFO[NAME2CODE[o]] for o in opts]
        lon0 = math.degrees(math.atan2(sum(math.sin(math.radians(p[1])) for p in pts),
                                       sum(math.cos(math.radians(p[1])) for p in pts)))
        lat0 = sum(p[2] for p in pts) / 4
        before = (lon0, max(-50.0, min(60.0, lat0)), 1500.0)
        early_pin = False
    else:
        code = key.split(":")[2]
        name, lon, lat, area, region, sub = INFO[code]
        if kind in ("cap", "cur"):  # the country is in the question: fly to it straight away
            before, early_pin = (lon, lat, geomap.zoom_for(area) * 1.9), True
        else:  # "rev" / "con": the map must not give the answer away - start over the whole region / world
            same = [v for v in INFO.values() if v[4] == region] if kind == "rev" else list(INFO.values())
            lon0 = math.degrees(math.atan2(sum(math.sin(math.radians(v[1])) for v in same),
                                           sum(math.cos(math.radians(v[1])) for v in same)))
            lat0 = sum(v[2] for v in same) / len(same)
            before, early_pin = (lon0, max(-45.0, min(55.0, lat0)), 1500.0), False
    name, lon, lat, area = INFO[code][:4]
    return before, (lon, lat, geomap.zoom_for(area)), code, early_pin


def geo(workdir, final, used):
    key, q, opts, correct, ans = next((b for b in bank() if b[0] not in used), random.choice(bank()))
    pal = kids.FORCE_PAL or random.choice(pk.PALETTES)
    acc = pk._acc(pal)
    sc = kids.Scene(workdir, pal)
    head = pk.header("GEO QUIZ", "1f30d", workdir)
    card = pk.text_card(q, M.S(1900), M.S(560), M.S(130))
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
    ys = [M.S(2250) + k * M.S(265) for k in range(4)]
    conf = kids.Confetti(M.W / 2, ys[correct], reveal, n=90, seed=len(used))
    before, after, code, early_pin = _cameras(key, ans, opts)
    fy = 0.43  # where the camera centre sits (between the question and the answers)
    label = pk.text_card(INFO[code][0], M.S(1150), M.S(330), M.S(120), fill=(255, 255, 255))

    def cam_at(t):
        if early_pin:  # slow zoom in on the country while the question runs
            k = min(1.0, t / max(reveal, 1.0))
            return geomap.mix(before, after, 1 - (1 - k) ** 2)
        if t < reveal:  # gentle drift over the region
            return (before[0] + 6 * math.sin(t * 0.35), before[1], before[2] * (1 - 0.04 * t / max(reveal, 1)))
        k = min(1.0, (t - reveal) / 1.3)  # fly to the answer
        return geomap.mix((before[0] + 6 * math.sin(reveal * 0.35), before[1], before[2] * 0.96), after,
                          k * k * (3 - 2 * k))

    def draw(t):
        f, rect = geomap.frame(cam_at(t), M.W, M.H, fy)
        if early_pin or t >= reveal + 1.0:
            x, y = geomap.screen_pos(INFO[code][1], INFO[code][2], rect, M.W, M.H)
            geomap.pin(f, x, y, t, M.SCALE)
            if early_pin or t >= reveal + 1.1:
                a = min(1.0, (t - (0.6 if early_pin else reveal + 1.1)) / 0.3)
                ly = y - M.S(230) if y > M.S(1400) else y + M.S(230)
                sc.paste(f, label, min(max(x, M.S(600)), M.W - M.S(600)), ly, alpha=max(0.0, a))
        d = ImageDraw.Draw(f)
        sc.paste(f, head, M.W / 2, M.S(-200) + M.S(530) * M.ease_out_back(t / 0.5))
        sc.paste(f, card, M.W / 2, M.S(830), M.ease_out_back((t - 0.3) / 0.45))
        for k, (normal, after_) in enumerate(pills):
            layer = after_ if t >= reveal else normal
            s = M.ease_out_back((t - (0.7 + k * 0.12)) / 0.35)
            if t >= reveal and k == correct:
                s *= 1.04 + 0.03 * math.sin(t * 8)
            sc.paste(f, layer, M.W / 2, ys[k], s)
        kids.countdown(f, d, t, cd, M.W / 2, M.S(3480), acc)
        conf.draw(d, t)
        return f

    sc.encode(draw, final)
    return {"format": "geo", "key": key, "line": f"❓ {q}  ✅ {ans}", "title": "",
            "description": "World Geography Quiz 🌍 How many can you answer? Comment your score! 👇", "tags": TAGS}


def pick(workdir, final, history, force_format=None):
    meta = kids.pick_long(workdir, final, history, geo, rounds=5)
    meta.update(made_for_kids=False, channel="geo", lang="en", category="27")
    return meta


# ------------------------------------------------------------------ 8+ minute quiz (2 a week)
LONG_ROUNDS = 46  # 46 x 11 s + intro/outro = about 8.6 minutes


def make_long(main_module, workdir, final, history):
    from PIL import Image, ImageDraw
    make(main_module)
    kids.STYLE["long_info"] = {"geo": (["GEOGRAPHY", "QUIZ!"], f"World geography quiz! {LONG_ROUNDS} questions. How many can you get right?",
                                       ["x"])}
    vertical = workdir / "vertical.mp4"
    meta = kids.pick_long(workdir, vertical, history, geo, rounds=LONG_ROUNDS)
    kids.to_landscape(vertical, final)
    # thumbnail
    w, h = 1280, 720
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=(int(29 * (1 - k) + 15 * k), int(78 * (1 - k) + 23 * k), int(216 * (1 - k) + 42 * k)))
    d.rectangle([10, 10, w - 10, h - 10], outline=(56, 189, 248), width=10)
    img = img.convert("RGBA")
    try:
        img.alpha_composite(kids.emoji("1f30d", 340, workdir), (w - 400, (h - 340) // 2))
    except Exception as e:
        M.log("thumbnail emoji skipped:", e)
    d = ImageDraw.Draw(img)
    y = 150
    for text, size, col in (("GEOGRAPHY", 110, (255, 255, 255)), ("QUIZ", 140, (56, 189, 248)), (f"{LONG_ROUNDS} QUESTIONS", 70, (255, 255, 255))):
        f, wl, sz = M.fit_text(text, 760, 200, size, "Black")
        for word in wl:
            d.text((60, y), word, font=f, fill=col, stroke_width=max(4, sz // 12), stroke_fill=(5, 10, 30))
            y += int(sz * 1.1)
        y += 10
    img.convert("RGB").save(final.with_suffix(".jpg"), quality=92)
    questions = "\n".join(ln for ln in meta["description"].splitlines() if ln.startswith("❓"))
    n = sum(1 for x in history if x.get("format") == "geo_long8") + 1
    meta.update(format="geo_long8", long=True, made_for_kids=False, channel="geo", lang="en", category="27",
                title=f"World Geography Quiz 🌍 {LONG_ROUNDS} Questions - Capitals, Countries & Currencies (Part {n})"[:100],
                description=(f"{LONG_ROUNDS} world geography trivia questions: capital cities, countries, currencies and continents. "
                             "Pause, guess, and comment your score!\n\n" + questions[:3500] +
                             "\n\nFacts: mledoze/countries open dataset (UN member states).\n"
                             "Subscribe for a new quiz every day and share it with a friend!\n\n#geographyquiz #triviaquiz #quiz"),
                tags=TAGS)
    return meta
