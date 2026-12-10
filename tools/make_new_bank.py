"""Make ready-to-upload Shorts for the Urdu Qaida (KIDS_ENGINE=qaida) or Pakistan Facts
(CHANNEL=story, STORY_ENGINE=pakfacts) channel. Each Short has a fixed position after the
Shorts already uploaded, so parallel jobs never repeat anything and the order stays right.

python tools/make_new_bank.py --first 0 --count 5 --out bank
-> bank/000.mp4 + bank/000.json, bank/001.mp4 + ...
"""
import argparse
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bot"))
import main as M  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--first", type=int, required=True)
ap.add_argument("--count", type=int, default=5)
ap.add_argument("--out", default="bank")
ap.add_argument("--prefix", default="", help="name prefix so a new batch sorts after the Shorts already in the bank")
args = ap.parse_args()

out = pathlib.Path(args.out)
out.mkdir(parents=True, exist_ok=True)
history = M.load_history()
made = 0
for pos in range(args.first, args.first + args.count):
    os.environ["BANK_POS"] = str(pos)
    wd = M.OUT / f"bank-{pos:03d}"
    wd.mkdir(parents=True, exist_ok=True)
    name = f"{args.prefix}{pos:03d}"
    final = out / f"{name}.mp4"
    meta = M.make_kids(wd, final, history, "kids")
    if meta is None:
        sys.exit(f"Short {pos} could not be made")
    (out / f"{name}.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    M.log(f"bank Short {pos} ready: {meta['title']}")
    made += 1
print("made", made)
