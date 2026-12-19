"""
Run this ONCE to get a Facebook Page token that does not expire.

  python tools/get_facebook_token.py APP_ID APP_SECRET SHORT_USER_TOKEN

SHORT_USER_TOKEN comes from the Graph API Explorer (see SETUP.md) with permissions:
pages_show_list, pages_read_engagement, pages_manage_posts.
It prints FB_PAGE_ID and FB_PAGE_TOKEN for each Page you manage.
"""
import sys

import requests

VER = "v23.0"
if len(sys.argv) < 4:
    print(__doc__)
    sys.exit(1)
app_id, app_secret, short = sys.argv[1:4]

r = requests.get(f"https://graph.facebook.com/{VER}/oauth/access_token", params={
    "grant_type": "fb_exchange_token", "client_id": app_id,
    "client_secret": app_secret, "fb_exchange_token": short}, timeout=30)
r.raise_for_status()
long_user = r.json()["access_token"]

r = requests.get(f"https://graph.facebook.com/{VER}/me/accounts",
                 params={"access_token": long_user, "fields": "id,name,access_token"}, timeout=30)
r.raise_for_status()
pages = r.json().get("data", [])
if not pages:
    print("No Pages found. Make sure you selected your Page and the 3 permissions.")
for p in pages:
    print(f"\nPage: {p['name']}")
    print("FB_PAGE_ID    =", p["id"])
    print("FB_PAGE_TOKEN =", p["access_token"])
print("\nPage tokens made from a long-lived user token do not expire. Keep them private.")
