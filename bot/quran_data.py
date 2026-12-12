"""The whole Quran for the Deen channel, loaded at run time from two authoritative sources:

  * Arabic  -> quran.com (Imlaei script), exactly as served
  * Urdu    -> Maulana Fateh Muhammad Jalandhari's translation (api.alquran.cloud "ur.jalandhry"), exactly as served
  * Surah names / ayat counts -> quran.com chapters

Nothing is typed by hand. If the two sources do not have the same 6236 ayat in the same order, load() fails
and no Quran video is made.
"""
import json
import pathlib
import time
import urllib.request

_CACHE = None
# copy of the sources kept in the repo (made 2026-12-12 from the same sites), so videos never stop if a site is down
SNAPSHOT = pathlib.Path(__file__).resolve().parents[1] / "data" / "quran_snapshot.json"


def _get(url):
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "deen-quran"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            time.sleep(3 + 4 * k)
    raise RuntimeError(f"could not load {url}")


def load(cache_file=None):
    """{"ayat": {(s, n): (arabic, urdu)}, "names": {s: "Al-Baqarah"}, "counts": {s: 286}}"""
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    p = pathlib.Path(cache_file) if cache_file else None
    if p and p.exists():
        raw = json.loads(p.read_text(encoding="utf-8"))
    elif SNAPSHOT.exists():
        raw = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    else:
        raw = {"ar": [(v["verse_key"], v["text_imlaei"])
                      for v in _get("https://api.quran.com/api/v4/quran/verses/imlaei")["verses"]],
               "ur": [(s["number"], a["numberInSurah"], a["text"])
                      for s in _get("https://api.alquran.cloud/v1/quran/ur.jalandhry")["data"]["surahs"] for a in s["ayahs"]],
               "ch": [(c["id"], c["name_simple"], c["verses_count"])
                      for c in _get("https://api.quran.com/api/v4/chapters?language=en")["chapters"]]}
        if p:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    if not (len(raw["ar"]) == len(raw["ur"]) == 6236 and len(raw["ch"]) == 114):
        raise RuntimeError("Quran sources do not have 6236 ayat - refusing to make a Quran video")
    ayat = {}
    for (key, ar), (s, n, ur) in zip(raw["ar"], raw["ur"]):
        if key != f"{s}:{n}":
            raise RuntimeError(f"Quran sources do not line up at {key} / {s}:{n} - refusing")
        ayat[(s, n)] = (ar, ur)
    counts = {c: k for c, _n, k in raw["ch"]}
    if any(sum(1 for (s, _) in ayat if s == c) != k for c, k in counts.items()):
        raise RuntimeError("ayat counts differ from quran.com chapters - refusing")
    _CACHE = {"ayat": ayat, "names": {c: n for c, n, _k in raw["ch"]}, "counts": counts}
    return _CACHE


_EDITIONS = {}


def load_edition(edition, cache_file=None):
    """{(s, n): text} of one alquran.cloud translation edition (e.g. "en.pickthall"), checked against the
    6236 ayat of quran.com (same numbering); raises if anything does not line up."""
    if edition in _EDITIONS:
        return _EDITIONS[edition]
    p = pathlib.Path(cache_file) if cache_file else None
    snap = json.loads(SNAPSHOT.read_text(encoding="utf-8")) if SNAPSHOT.exists() else {}
    if p and p.exists():
        rows = json.loads(p.read_text(encoding="utf-8"))
    elif edition in snap:
        rows = snap[edition]
    else:
        rows = [(s["number"], a["numberInSurah"], a["text"])
                for s in _get(f"https://api.alquran.cloud/v1/quran/{edition}")["data"]["surahs"] for a in s["ayahs"]]
        if p:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    base = load((p.parent / "quran_cache.json") if p else None)
    rows = [tuple(r) for r in rows]
    out = {(s, n): t for s, n, t in rows}
    if len(rows) != 6236 or set(out) != set(base["ayat"]):
        raise RuntimeError(f"{edition} does not have the same 6236 ayat - refusing")
    _EDITIONS[edition] = out
    return out
