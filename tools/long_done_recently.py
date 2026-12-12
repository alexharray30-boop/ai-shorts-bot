"""Exit 0 (and print why) if a long video was uploaded to this channel in the last 18 hours, else exit 1.
Used by the retry runs of the long-video workflows: if the first try of the day worked, the retries do nothing."""
import datetime as dt
import json
import pathlib
import sys

LONG = ("deen_long", "islami_long8", "qaida_long8", "pkfacts_long", "lafzi_long", "verse_long", "geo_long8")
p = pathlib.Path(sys.argv[1])
hist = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
now = dt.datetime.now(dt.timezone.utc)
for h in reversed(hist):
    if h.get("video_id") and str(h.get("format", "")).startswith(LONG):
        t = dt.datetime.fromisoformat(h["time"])
        if t.tzinfo is None:
            t = t.replace(tzinfo=dt.timezone.utc)
        if now - t < dt.timedelta(hours=18):
            print(f"long video already uploaded {(now - t).total_seconds() / 3600:.1f}h ago: {h.get('title', '')[:60]}")
            sys.exit(0)
        break
sys.exit(1)
