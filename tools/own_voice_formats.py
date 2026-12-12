"""Prints the Deen Short formats (naam / dua / ayat) that have at least one line in the owner's own voice
(voice/clips.json). deen.yml remakes a banked Short of such a format fresh, so the new voice is used right away."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bot"))
import deen  # noqa: E402

norm = lambda t: re.sub(r"\s+", " ", t).strip()  # noqa: E731
try:
    have = {norm(t) for n, ts in json.loads((ROOT / "voice" / "clips.json").read_text(encoding="utf-8")).items()
            if not n.startswith("_") and (ROOT / "voice" / n).exists() for t in ([ts] if isinstance(ts, str) else ts)}
except Exception:
    have = set()
src = (ROOT / "bot" / "deen.py").read_text(encoding="utf-8")
intro = lambda fn: re.findall(r'voice = \["([^"{]+)"', src.split(f"def {fn}", 1)[1].split("\ndef ", 1)[0])  # noqa: E731
lines = {"naam": intro("make_name") + deen.NAAM_CTA, "dua": deen.DUA_CTA,
         "ayat": intro("make_ayat") + deen.AYAT_CTA}
print(" ".join(f for f, ls in lines.items() if have & {norm(x) for x in ls}))
