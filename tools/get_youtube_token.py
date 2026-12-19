"""
Run this ONCE on your own computer to connect your YouTube channel.

  pip install google-auth-oauthlib
  python tools/get_youtube_token.py client_secret.json

A browser opens -> choose the Google account / channel -> Allow.
It prints YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN.
Paste them into GitHub -> Settings -> Secrets and variables -> Actions.
"""
import json
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube"]

if len(sys.argv) < 2:
    print("Usage: python tools/get_youtube_token.py client_secret.json")
    sys.exit(1)

flow = InstalledAppFlow.from_client_secrets_file(sys.argv[1], SCOPES)
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
info = json.load(open(sys.argv[1]))
info = info.get("installed") or info.get("web")
print("\nAdd these 3 GitHub secrets:\n")
print("YT_CLIENT_ID     =", info["client_id"])
print("YT_CLIENT_SECRET =", info["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
print("\nKeep them private. Never share them with anyone.")
