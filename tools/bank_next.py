"""Pick the next Short from a bank folder of .json files (name order).

A banked Short is skipped as STALE when exactly the same items were uploaded recently
(e.g. a fresh Short went out while the bank was being made), so nothing is posted twice.
Prints "STALE <name>.mp4" lines, then "NEXT <name>.mp4" (or nothing if the bank is empty).

usage: python tools/bank_next.py <bank folder> <history.json>
"""
import json
import pathlib
import sys

folder, hist_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
hist = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []
recent = [frozenset(h.get("keys") or []) for h in hist[-6:] if h.get("keys")]
for jf in sorted(folder.glob("*.json")):
    try:
        keys = frozenset(json.loads(jf.read_text(encoding="utf-8")).get("keys") or [])
    except Exception:
        continue
    if keys and keys in recent:
        print("STALE", jf.stem + ".mp4")
        continue
    print("NEXT", jf.stem + ".mp4")
    break
