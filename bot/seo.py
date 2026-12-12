"""
Live US/UK YouTube SEO
----------------------
Right before each upload, asks YouTube's own search suggestions (what people in
the US and UK are typing right now) for every topic of the video, ranks the
phrases, and uses the best ones for the title, description, tags and hashtags.

Brand / other-channel names are filtered out (using them would be misleading
metadata, which YouTube penalises).
"""
import re
import time

import requests

SUGGEST = "https://suggestqueries.google.com/complete/search"
REGIONS = ["US", "GB"]

SEEDS = {
    "guess_animal": ["guess the animal", "animals for kids", "animal quiz for kids", "animal names for kids",
                     "guess the animal for kids"],
    "count": ["counting for kids", "learn numbers for kids", "count with me", "numbers for toddlers",
              "counting 1 to 10"],
    "colors": ["learn colors", "colors for kids", "colors for toddlers", "colours for kids", "learning colors"],
    "odd_one_out": ["find the odd one out", "odd one out", "spot the difference for kids", "brain games for kids",
                    "puzzles for kids"],
    "abc": ["abc for toddlers", "learn abc", "phonics for kids", "alphabet for kids", "learn letters for kids"],
    "shapes": ["shapes for kids", "learn shapes", "shapes for toddlers", "shapes for preschool"],
    "_all": ["learning videos for toddlers", "educational videos for kids", "preschool learning", "kids learning"],
}
MAIN = {  # the phrase each title should lead with
    "guess_animal": "Guess the Animal", "count": "Counting for Kids", "colors": "Learn Colors",
    "odd_one_out": "Find the Odd One Out", "abc": "ABC for Toddlers", "shapes": "Learn Shapes",
}
HASHTAG = {
    "guess_animal": "#guesstheanimal", "count": "#counting", "colors": "#learncolors",
    "odd_one_out": "#oddoneout", "abc": "#abc", "shapes": "#shapes",
}
# brands, shows, people and off-topic words we must never put in our metadata
BLOCK = re.compile(
    r"\b(vhs|dvd|logo|promo|concert|live|intro|trailer|cocomelon|blippi|pinkfong|baby ?shark|super simple|"
    r"ms ?rachel|rachel|kevin|langue|little baby bum|sesame|peppa|bluey|disney|nick|pbs|cartoon network|"
    r"chuchu|lingokids|bounce patrol|dave and ava|jack hartmann|kids tv|hey bear|numberblocks|alphablocks|"
    r"roblox|minecraft|fortnite|tiktok|meme|prank|scary|horror|showtime|favourites|hits|video hits|"
    r"song|songs|sound|sounds|noise|noises|rhyme|rhymes|asmr|movie|full episode|episode|season|in hindi|in urdu|in spanish|"
    r"espanol|español|tamil|telugu|arabic|bangla|nepali|sinhala|\d{4})\b", re.I)


def suggestions(q, region):
    try:
        r = requests.get(SUGGEST, params={"client": "firefox", "ds": "yt", "hl": "en", "gl": region, "q": q},
                         timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        return [s for s in r.json()[1] if isinstance(s, str)]
    except Exception:
        return []


def live_keywords(fmt, limit=30):
    """Ranked list of phrases US/UK viewers are searching for this topic."""
    score = {}
    seeds = SEEDS.get(fmt, []) + SEEDS["_all"]
    for seed in seeds:
        for region in REGIONS:
            for pos, s in enumerate(suggestions(seed, region)):
                s = re.sub(r"\s+", " ", s.lower()).strip()
                if len(s) < 4 or len(s) > 40 or BLOCK.search(s):
                    continue
                score[s] = score.get(s, 0) + (10 - pos) + (3 if region == "US" else 2)
            time.sleep(0.15)
    for seed in seeds:  # our own seed phrases always count
        score[seed] = score.get(seed, 0) + 5
    return [k for k, _ in sorted(score.items(), key=lambda kv: -kv[1])][:limit]


def enhance(meta, log=print):
    """Rewrite title / description / tags with live US+UK search phrases. Safe: on any error the
    original metadata is kept."""
    fmt = meta.get("format", "").replace("_long", "").replace("_compilation", "")
    long_video = bool(meta.get("long"))
    if fmt not in SEEDS:
        return meta
    try:
        kws = live_keywords(fmt)
    except Exception as e:
        log("seo: keyword lookup failed, keeping original metadata:", e)
        return meta
    if len(kws) < 5:
        log("seo: too few live keywords, keeping original metadata")
        return meta
    m = dict(meta)

    # title: lead with the main searched phrase, keep the fun hook, end with #shorts
    title = re.sub(r"\s*#shorts\s*$", "", meta.get("title", ""), flags=re.I).strip()
    main = MAIN[fmt]
    if main.lower() not in title.lower() and not long_video:
        title = f"{main} | {title}"
    limit = 100 if long_video else 90
    if len(title) > limit:
        title = title[:limit].rsplit(" ", 1)[0]
    m["title"] = title if long_video else title + " #shorts"

    # description: keyword-rich first lines (what search + Shorts shelf read), then the original text
    top = [k for k in kws if k.lower() != main.lower()][:6]
    parts = meta.get("description", "").split("\n\n")
    first = parts[0]
    middle = ("\n\n".join(p for p in parts[1:] if not p.startswith("#")) + "\n\n") if long_video else ""
    m["description"] = (
        f"{first}\n\n{middle}"
        f"Perfect for toddlers and preschool kids in the USA and UK: {', '.join(top)}.\n"
        "New fun learning videos for kids every day - subscribe so you never miss one! 🎉\n\n"
        + ("" if long_video else "#shorts ") + f"#kidslearning {HASHTAG[fmt]} #toddlerlearning #preschool"
    )

    # tags: live phrases first, then our own
    tags = []
    for t in kws + meta.get("tags", []):
        if t not in tags:
            tags.append(t)
    m["tags"] = tags
    m["seo_keywords"] = kws[:15]
    log("seo: title ->", m["title"])
    log("seo: top US/UK searches ->", ", ".join(kws[:8]))
    return m


# --------------------------------------------------------------------------- #
# Pakistan channel (Dimagh Lagao)
# --------------------------------------------------------------------------- #
SEEDS_PK = {
    "gk": ["gk quiz in urdu", "general knowledge questions in urdu", "general knowledge questions and answers pakistan",
           "gk questions about pakistan", "urdu quiz", "pakistan gk"],
    "cricket": ["cricket quiz", "cricket quiz pakistan", "pakistan cricket", "cricket gk", "cricket quiz urdu"],
    "paheli": ["paheliyan in urdu", "paheliyan in urdu with answer", "urdu paheliyan", "paheliyan mushkil",
               "riddles in urdu"],
    "fact": ["amazing facts urdu", "amazing facts in urdu", "kya aap jante hain", "interesting facts in urdu",
             "amazing facts shorts"],
    "gta": ["gta 6", "gta 6 quiz", "gta vi", "gta 6 facts", "gta vice city"],
    "islami": ["islamic quiz in urdu", "islamic questions in urdu", "islami sawal jawab", "islamic gk",
               "islamic quiz"],
    "game": ["gaming quiz", "free fire quiz", "pubg quiz", "minecraft quiz", "gamer quiz urdu"],
    "_all": ["urdu quiz", "quiz in urdu", "dimagh lagao"],
}
MAIN_PK = {"gk": "GK Quiz in Urdu", "cricket": "Cricket Quiz Pakistan", "paheli": "Urdu Paheliyan",
           "fact": "Amazing Facts in Urdu", "gta": "GTA 6 Quiz", "islami": "Islamic Quiz in Urdu",
           "game": "Gaming Quiz"}
HASHTAG_PK = {"gk": "#gkquiz", "cricket": "#cricketquiz", "paheli": "#paheliyan", "fact": "#amazingfacts",
              "gta": "#gta6", "islami": "#islamicquiz", "game": "#gamingquiz"}
BLOCK_PK = re.compile(
    r"\b(hub|world|point|master|channel|ducky|techno|gamerz|bhai|hindi|english|tamil|bangla|bengali|"
    r"kaise|banaye|song|songs|live|stream|trailer|gameplay|ending|leak|leaks|download|apk|mod|"
    r"bhejo|funny|vlog|prank|\d{4})\b", re.I)


def live_keywords_pk(fmt, limit=30):
    score = {}
    seeds = SEEDS_PK.get(fmt, []) + SEEDS_PK["_all"]
    for seed in seeds:
        for pos, s in enumerate(suggestions(seed, "PK")):
            s = re.sub(r"\s+", " ", s.lower()).strip()
            if len(s) < 4 or len(s) > 45 or BLOCK.search(s) or BLOCK_PK.search(s) or KIDS_WORDS.search(s):
                continue
            score[s] = score.get(s, 0) + (10 - pos)
        time.sleep(0.15)
    for seed in seeds:
        score[seed] = score.get(seed, 0) + 5
    return [k for k, _ in sorted(score.items(), key=lambda kv: -kv[1])][:limit]


def enhance_pk(meta, log=print):
    fmt = meta.get("format", "").replace("_long", "")
    if fmt not in SEEDS_PK:
        return meta
    try:
        kws = live_keywords_pk(fmt)
    except Exception as e:
        log("seo-pk: lookup failed, keeping metadata:", e)
        return meta
    if len(kws) < 5:
        return meta
    m = dict(meta)
    title = re.sub(r"\s*#shorts\s*$", "", meta.get("title", ""), flags=re.I).strip()
    main = MAIN_PK[fmt]
    if main.lower() not in title.lower():
        title = f"{main} | {title}"
    if len(title) > 90:
        title = title[:90].rsplit(" ", 1)[0]
    m["title"] = title + " #shorts"
    top = [k for k in kws if k.lower() != main.lower()][:6]
    body = meta.get("description", "")
    m["description"] = (
        f"{body.split(chr(10) + chr(10))[0]}\n\n"
        f"Is video mein: {', '.join(top)}.\n\n"
        + "\n\n".join(body.split("\n\n")[1:2]) +
        "\n\nDimagh Lagao (@DimaghLagaoQuiz): roz naye Islamic Quiz, GK Quiz, paheliyan aur facts! Channel subscribe karein 🔔\n\n"
        f"#shorts #urdu {HASHTAG_PK[fmt]} #pakistan #dimaghlagao"
    )
    tags = []
    for t in kws + meta.get("tags", []):
        if t not in tags:
            tags.append(t)
    m["tags"] = tags
    m["seo_keywords"] = kws[:15]
    log("seo-pk: title ->", m["title"])
    log("seo-pk: top Pakistan searches ->", ", ".join(kws[:8]))
    return m


SEEDS_SERIES = ["suspense story urdu", "urdu kahani", "mystery story urdu", "urdu story", "sachi kahani",
                "suspense kahani", "urdu thriller story", "pakistani story", "jasoosi kahani", "emotional story urdu"]


def enhance_series(meta, log=print):
    """Suspense series: keep the exact searchable title ("<Name> | Part n/10"), add the phrases people in
    Pakistan are searching right now to the tags and description."""
    try:
        score = {}
        name = meta.get("tags", [""])[0]
        for seed in [name] + SEEDS_SERIES:
            for pos, sug in enumerate(suggestions(seed, "PK")):
                sug = re.sub(r"\s+", " ", sug.lower()).strip()
                if len(sug) < 4 or len(sug) > 45 or BLOCK.search(sug) or BLOCK_PK.search(sug):
                    continue
                score[sug] = score.get(sug, 0) + (10 - pos)
            time.sleep(0.15)
        kws = [k for k, _ in sorted(score.items(), key=lambda kv: -kv[1])][:20]
    except Exception as e:
        log("seo-series: lookup failed, keeping metadata:", e)
        return meta
    if len(kws) < 3:
        return meta
    m = dict(meta)
    tags = []
    for t in meta.get("tags", [])[:4] + kws + meta.get("tags", [])[4:]:
        if t not in tags:
            tags.append(t)
    m["tags"] = tags
    body = meta.get("description", "")
    m["description"] = body + "\n\nSearch: " + ", ".join(kws[:10])
    m["seo_keywords"] = kws
    log("seo-series: top keywords ->", ", ".join(kws[:8]))
    return m


# --------------------------------------------------------------------------- #
# Dimagh Lagao: one unique title per video, built from the video's own questions
# --------------------------------------------------------------------------- #
PK_LABEL = {"gk": "GK Quiz Urdu 🧠", "islami": "Islamic Quiz Urdu 🕌", "cricket": "Cricket Quiz 🏏",
            "paheli": "Urdu Paheli 🤔", "fact": "Amazing Facts Urdu 🤯", "game": "Gaming Quiz 🎮",
            "gta": "GTA 6 Quiz 🎮"}


def _norm(t):
    t = re.sub(r"#\w+", "", str(t).lower())
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def unique_pk_title(meta, history):
    """Title = first question of the video + format label; if that was used before, the next question,
    then a numbered fallback. Checked against every past upload title of the channel."""
    fmt = meta.get("format", "").replace("_long", "")
    label = PK_LABEL.get(fmt, "Dimagh Lagao Quiz 🧠")
    used = set()
    for h in history:
        for k in ("title", "uploaded_title"):
            if h.get(k):
                used.add(_norm(h[k]))
                used.add(_norm(str(h[k]).split("|")[0]))  # the question part on its own
    questions = []
    for line in meta.get("description", "").splitlines():
        line = line.strip()
        if line[:1] in ("❓", "🤔", "💡"):
            q = line[1:].split("✅")[0].strip()
            if q:
                questions.append(q)
    for q in questions:
        q = q if len(q) <= 62 else q[:62].rsplit(" ", 1)[0] + "…"
        if fmt == "fact" and not q.lower().startswith("kya"):
            cand = f"{q} 🤯 | Kya Aap Jante The?"
        elif fmt in ("paheli",):
            cand = f"Paheli: {q} | Bujho To Jaanein 🤔"
        else:
            cand = f"{q} | {label}"
        if _norm(cand) not in used and _norm(q) not in used:
            return cand[:90] + " #shorts"
    n = sum(1 for h in history if str(h.get("format", "")).startswith(fmt)) + 1
    while _norm(f"{label} No. {n}") in used and n < 10000:
        n += 1
    return f"{label} No. {n} | {len(questions) or 5} Naye Sawal"[:90] + " #shorts"


# ------------------------------------------------------------------ live tags for Deen, Urdu Qaida, Pakistan Facts
# Only the TAGS change: titles and descriptions stay exactly as written (no keyword stuffing, nothing misleading).
TAG_SEEDS = {
    "deen_naam": ["allah ke 99 naam", "asma ul husna", "allah ke naam", "99 names of allah"],
    "deen_dua": ["masnoon dua", "dua in urdu", "rozana ki duain", "quran ki duain"],
    "deen_quran": ["quran urdu tarjuma", "surah urdu tarjuma", "quran pak urdu translation"],
    "lafzi": ["quran lafzi tarjuma", "quran word by word urdu", "lafzi tarjuma", "quran urdu tarjuma",
              "lafz ba lafz tarjuma"],
    "qaida": ["urdu qaida", "alif bay pay", "urdu haroof", "bachon ki urdu", "islamic words for kids"],
    "pkfacts": ["pakistan facts", "pakistan gk", "pakistan general knowledge", "pakistan ki maloomat"],
    "pk_quiz": ["islamic quiz in urdu", "islamic sawal jawab", "islami quiz", "quran quiz urdu"],
}
TAG_BLOCK = re.compile(
    r"\b(song|songs|live|download|apk|mod|status|whatsapp|ringtone|naat|qawwali|tiktok|prank|funny|hindi|"
    r"video song|cartoon|movie|drama|episode|mp3|pdf|book|\d{4}|"
    # people's names and other kinds of videos: tags must describe THIS video
    r"atif|aslam|nouman|ali khan|mishary|sudais|qari|tilawat|recitation|bhejo|gane|gana|kahani|kahaniyan|story|"
    r"poem|nazam|nazm\w*|english|para|mcqs?|class|sounds|phonics|written|channel|shorts|ptv|bhejen|emotional|"
    r"lyrics|kitab|writing|ashkal|activities|playgroup|tafseer|quiz|questions?|answers?|only|40|pak id|gaus|"
    r"nasheed|kabir|batao|bataiye|movies?|supplementary|reader|telugu|tamil|talent|scholar|gks|full|short video|umrah|hajj|pashto|sindhi|punjabi|bangla|earning|app|kaise|banaye|banana|option|apps)\b", re.I)
KIDS_WORDS = re.compile(r"\b(kids?|bach\w*|bacch\w*|children|nursery|toddlers?)\b", re.I)
# a surah named in a tag must be one this video really has
SURAH_WORDS = re.compile(r"\b(baqarah|baqara|yaseen|yasin|mulk|rahman|kahf|waqiah|waqia|muzammil|fatiha|ikhlas|naba|"
                         r"jumma|juma|maryam|yusuf|kausar|falaq|naas|nas|asr|fil|qadr)\b", re.I)
# a tag must be about the same thing as the video
TAG_MUST = {"deen_naam": ("allah", "asma"), "deen_dua": ("dua",), "deen_quran": ("quran", "surah"),
            "qaida": ("urdu", "alif", "haroof", "qaida"), "lafzi": ("quran", "lafz", "word by word"), "pkfacts": ("pakistan",),
            "pk_quiz": ("quiz", "sawal", "question")}


def _tag_key(meta):
    ch, fmt = meta.get("channel", ""), str(meta.get("format", ""))
    if ch == "deen":
        title = meta.get("title", "").lower()
        if fmt == "ayat" or (meta.get("long") and ("surah" in title or "quran ki" in title or "surtein" in title)):
            return "deen_quran"
        return "deen_naam" if (fmt == "naam" or "99 naam" in title) else "deen_dua"
    if fmt.startswith("lafzi"):
        return "lafzi"
    if ch == "qaida":
        return "qaida"
    if ch == "pk" and meta.get("long"):
        return "pk_quiz"
    if ch == "story" or fmt.startswith("pkfacts"):
        return "pkfacts"
    return None


def add_live_tags(meta, log=print):
    """Adds what people in Pakistan are searching on YouTube right now (YouTube's own suggestions) to the tags."""
    key = _tag_key(meta)
    if not key:
        return meta
    score = {}
    title = (meta.get("title", "") + " " + meta.get("description", "")[:300]).lower()
    for seed in TAG_SEEDS[key]:
        for pos, s in enumerate(suggestions(seed, "PK")):
            s = re.sub(r"\s+", " ", s.lower()).strip()
            if len(s) < 4 or len(s) > 45 or TAG_BLOCK.search(s) or not any(w in s for w in TAG_MUST[key]) \
                    or any(w.lower() not in title for w in SURAH_WORDS.findall(s)) \
                    or (key != "qaida" and KIDS_WORDS.search(s)):  # only the kids channel gets "for kids" tags
                continue
            score[s] = score.get(s, 0) + (10 - pos)
        time.sleep(0.15)
    live = [k for k, _ in sorted(score.items(), key=lambda kv: -kv[1])][:20]
    if not live:
        return meta
    m = dict(meta)
    tags = []
    for t in list(meta.get("tags", [])) + TAG_SEEDS[key] + live:
        if t.lower() not in (x.lower() for x in tags):
            tags.append(t)
    m["tags"] = tags
    log("live tags:", ", ".join(live[:8]))
    return m


# ------------------------------------------------------------------ English channels: live US + UK keywords
EN_SEEDS = {
    "quran_en": ["quran verses", "quran verses in english", "quran english translation", "daily quran",
                 "islamic reminder", "quran verse"],
    "geo": ["geography quiz", "capital cities quiz", "world capitals quiz", "countries quiz", "trivia quiz",
            "general knowledge quiz"],
}
EN_MUST = {"quran_en": ("quran", "verse", "ayah", "ayat", "islamic", "surah"),
           "geo": ("geography", "capital", "countr", "trivia", "quiz", "world")}
# only phrases that describe THIS video: no promises it doesn't keep (sleep, healing...), no other people's
# names or shows, no other languages, no things the video doesn't have (flags, maps, songs, recitation audio)
EN_BLOCK = re.compile(
    r"\b(song|songs|music|live|download|apk|pdf|book|mp3|lyrics|status|tiktok|prank|funny|meme|movie|episode|"
    r"sleep|anxiety|healing|peace|calm|relax\w*|poem|poetry|planet|the quiz|rush|dose|success|jesus|bible|christian|hindu|wealth|money|rizq|love|marriage|death|"
    r"recitation|recite|reciter|tilawat|qari|mishary|sudais|alafasy|nouman|zakir|mufti|menk|sheikh|"
    r"urdu|hindi|arabic|bangla|bengali|tamil|telugu|malayalam|indonesian|malay|turkish|french|spanish|german|"
    r"tafseer|tafsir|explanation|class|academy|course|full|audiobook|no ads|kids|children|toddler|"
    r"flag|flags|map|maps|emoji|logo|song|singer|beta squad|sidemen|junytony|asmr|fail|fails|"
    r"india|indian|usa|states|europe|european|africa|african|asia|asian|america|american|uk|"
    r"mcq|mcqs|gk|upsc|ssc|exam|\d{4}|part \d+)\b", re.I)


def add_live_tags_en(meta, log=print):
    """Tags from what people in the USA and UK are typing into YouTube search right now (YouTube's own
    suggestions), filtered so every tag really describes this video. Our own tags stay first."""
    key = meta.get("channel")
    if key not in EN_SEEDS:
        return meta
    text = (meta.get("title", "") + " " + meta.get("description", "")[:400]).lower()
    score = {}
    for seed in EN_SEEDS[key]:
        for region in REGIONS:
            for pos, s in enumerate(suggestions(seed, region)):
                s = re.sub(r"\s+", " ", s.lower()).strip()
                if len(s) < 5 or len(s) > 40 or EN_BLOCK.search(s) or not any(w in s for w in EN_MUST[key]):
                    continue
                # a surah named in a tag must be the one in this video
                if "surah" in s and s.split("surah", 1)[1].strip() and s.split("surah", 1)[1].strip().split()[0] not in text:
                    continue
                score[s] = score.get(s, 0) + (10 - pos) + (3 if region == "US" else 2)
            time.sleep(0.15)
    live = [k for k, _ in sorted(score.items(), key=lambda kv: -kv[1])][:15]
    if not live:
        return meta
    m = dict(meta)
    tags, size = [], 0
    for t in list(meta.get("tags", [])) + live:
        if t.lower() not in (x.lower() for x in tags) and size + len(t) + 3 <= 480:  # YouTube allows 500 characters
            tags.append(t)
            size += len(t) + 3
    m["tags"] = tags
    log("live US/UK tags:", ", ".join(live[:8]))
    return m
