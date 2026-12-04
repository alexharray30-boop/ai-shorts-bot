"""Pick the next ready-made LONG video from a bank folder of .json files (name order: 000, 001, ...).

A banked video is STALE (deleted, never uploaded) when the same video already went up: same key
(e.g. "long:dua:quran3") or same title among the last 20 uploads of the channel.
Prints "STALE <name>" lines, then "NEXT <name>" (names without extension), or nothing if the bank is empty.

usage: python tools/long_bank_next.py <bank folder> <history.json>
"""
import json
import pathlib
import sys

folder, hist_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
hist = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []
recent = hist[-20:]
keys = {h.get("key") for h in recent if h.get("key")}
titles = {h.get("title") for h in recent if h.get("title")}
for jf in sorted(folder.glob("*.json")):
    try:
        m = json.loads(jf.read_text(encoding="utf-8"))
    except Exception:
        continue
    if (m.get("key") and m["key"] in keys) or m.get("title") in titles:
        print("STALE", jf.stem)
        continue
    print("NEXT", jf.stem)
    break
