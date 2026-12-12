"""Checks the WHOLE Quran for the Lafzi Tarjuma engine (bot/lafzi.py), offline from the live sources:
  * quran.com word-by-word Arabic lines up letter for letter with the quran_data Arabic of every ayat
  * every voice line of every suitable ayat is plain Urdu (no Arabic letters / harakat / digits)
  * how many Shorts and long videos are possible

usage: python tools/check_lafzi.py [quran_cache.json] [words.json]
  words.json (optional): {"S:N": [[char_type, text_imlaei, urdu], ...]} - otherwise fetched by chapter (114 calls)
"""
import json
import pathlib
import sys
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "bot"))
import lafzi  # noqa: E402
import quran_data  # noqa: E402

cache = sys.argv[1] if len(sys.argv) > 1 else None
q = quran_data.load(cache)
lafzi.M = types.SimpleNamespace(OUT=pathlib.Path(cache).parent if cache else pathlib.Path("out"))
lafzi._quran = lambda: q

if len(sys.argv) > 2:
    W = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
else:
    W = {}
    for s in range(1, 115):
        p = 1
        while True:
            d = lafzi._get_json(f"https://api.quran.com/api/v4/verses/by_chapter/{s}?language=ur&words=true"
                                f"&word_fields=text_imlaei&per_page=50&page={p}")
            for v in d["verses"]:
                W[v["verse_key"]] = [(w["char_type_name"], w.get("text_imlaei"), (w.get("translation") or {}).get("text"))
                                     for w in v["words"]]
            if not d["pagination"]["next_page"]:
                break
            p += 1
for key, ws in W.items():
    s, n = (int(x) for x in key.split(":"))
    lafzi._WORDS[(s, n)] = [((a or "").strip(), (u or "").strip()) for t, a, u in ws if t == "word"]

cand = lafzi.candidates()
ok, skipped, errors = [], 0, []
for s, n in cand:
    try:
        it = lafzi.ayat(s, n)
    except RuntimeError as e:
        errors.append(str(e))
        continue
    if it is None:
        skipped += 1
        continue
    lafzi.voice_lines(it, lafzi.LAFZI_CTA[0])  # raises if any voice line is not plain Urdu
    ok.append((s, n))
lafzi.assert_voice_ok(lafzi.LAFZI_CTA + [lafzi.LAFZI_LONG_MID, lafzi.LAFZI_LONG_INTRO])
print(f"candidates {len(cand)}, suitable {len(ok)}, skipped by word check {skipped}, errors {len(errors)}")
print(f"long videos: {max(1, len(cand) // lafzi.PER_LONG)}")
for e in errors[:20]:
    print("ERROR", e)
sys.exit(1 if errors else 0)
