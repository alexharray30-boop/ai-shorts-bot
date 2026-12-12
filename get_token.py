"""
Channel ko YouTube se dobara connect karne ke liye (jab upload "invalid_grant" se ruk jaye).
Poora tareeqa: AGAR-UPLOAD-RUK-JAYE.md

  1. Google Cloud se us app ki OAuth file download karein, naam client_secret.json rakhein,
     aur is script ke saath (isi folder mein) rakh dein
  2. pip install google-auth-oauthlib
  3. python get_token.py YT4        <- channel ka secret wala hissa: YT, YT2 ... YT6
  4. Browser mein SAHI Gmail chunein -> sahi channel chunein -> Allow
  5. Jo 1 value (REFRESH_TOKEN) screen par aaye, use GitHub Secret mein paste karein

client_secret.json aur token kabhi kisi ko na dein, aur GitHub par upload na karein.
"""
import json
import pathlib
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
prefix = (sys.argv[1] if len(sys.argv) > 1 else "YT").upper().rstrip("_")
if prefix not in ("YT", "YT2", "YT3", "YT4", "YT5", "YT6"):
    sys.exit("Likhein: python get_token.py YT  (ya YT2, YT3, YT4, YT5, YT6)")

secret = pathlib.Path(__file__).with_name("client_secret.json")
if not secret.exists():
    sys.exit("client_secret.json is folder mein nahi mili. Guide ka Step 2 dekhein.")
flow = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES)
# select_account: har baar Gmail chunne ka mauqa (ghalat account se connect na ho)
creds = flow.run_local_server(port=0, access_type="offline", prompt="select_account consent")
info = json.loads(secret.read_text())
info = info.get("installed") or info.get("web")

print("\n=== GitHub -> Settings -> Secrets and variables -> Actions ===\n")
print(f"{prefix}_REFRESH_TOKEN =", creds.refresh_token)
print(f"\n(Sirf agar app badli ho: {prefix}_CLIENT_ID = {info['client_id']}  aur  {prefix}_CLIENT_SECRET bhi update karein)")
print("\nHo gaya. Ye value kisi ko na dein.")
