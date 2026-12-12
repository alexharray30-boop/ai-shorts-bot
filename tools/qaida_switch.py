"""The Urdu Qaida channel's one-time automatic decision (run daily by .github/workflows/qaida-switch.yml).

On or after 15 January 2027 (Pakistan time), if state/qaida_mode.json does not exist yet, it reads the channel
(YT_ secrets, read-only scope):
  * subscribers                                   (channels.list statistics)
  * average views of the last 20 uploads          (playlistItems.list + videos.list statistics)
and writes state/qaida_mode.json once:
  mode "lafzi" (Quran Lafzi Tarjuma) if subscribers < 50 OR average views < 100, else "qaida" (no change).
After that the file exists and nothing is decided again. shorts.yml / qaida-long.yml read the file.

usage: python tools/qaida_switch.py [--dry-run]     (prints mode=... / switched=... for GitHub Actions)
"""
import datetime as dt
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "state" / "qaida_mode.json"
SWITCH_DAY = dt.date(2027, 1, 15)
MIN_SUBS = 50
MIN_AVG_VIEWS = 100


def decide(subs, avg_views):
    return "lafzi" if (subs < MIN_SUBS or avg_views < MIN_AVG_VIEWS) else "qaida"


def due(today):
    return today >= SWITCH_DAY


def today_pk():
    from zoneinfo import ZoneInfo
    return dt.datetime.now(ZoneInfo("Asia/Karachi")).date()


def channel_stats():
    """(subscribers, average views of the last 20 uploads) - a few quota units."""
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
                        client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token",
                        scopes=["https://www.googleapis.com/auth/youtube.readonly"])
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    ch = yt.channels().list(part="statistics,contentDetails,snippet", mine=True).execute()["items"][0]
    print("channel:", ch["snippet"]["title"])
    subs = int(ch["statistics"].get("subscriberCount", 0))
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=20).execute()["items"]
    ids = [i["contentDetails"]["videoId"] for i in items]
    if not ids:
        return subs, 0.0
    vids = yt.videos().list(part="statistics", id=",".join(ids)).execute()["items"]
    views = [int(v["statistics"].get("viewCount", 0)) for v in vids]
    return subs, round(sum(views) / len(views), 1)


def run(path, today, stats=channel_stats, dry=False):
    """Returns the new mode when it decided now, else None."""
    if path.exists() and not dry:
        print("already decided:", path.read_text(encoding="utf-8").strip())
        return None
    if not due(today) and not dry:
        print(f"{today}: not yet (decision on/after {SWITCH_DAY})")
        return None
    subs, avg = stats()
    mode = decide(subs, avg)
    print(f"subscribers {subs}, average views of last 20 uploads {avg} -> mode {mode}")
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"mode": mode, "date": today.isoformat(), "subs": subs, "avg_views": avg},
                                   indent=2) + "\n", encoding="utf-8")
    return mode


def main():
    dry = "--dry-run" in sys.argv
    mode = run(STATE, today_pk(), dry=dry)
    out = os.getenv("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"mode={mode or ''}\nswitched={'true' if (mode == 'lafzi' and not dry) else 'false'}\n")


if __name__ == "__main__":
    main()
