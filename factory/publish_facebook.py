"""
Post the video to your Facebook Page with the Meta Graph API.
Needs env: FB_PAGE_ID, FB_PAGE_TOKEN (a never-expiring Page token, see SETUP.md).
"""
import os
import time

import requests

_CACHE = {}


def _token(ver, page):
    """Return a Page token. Works whether FB_PAGE_TOKEN holds a Page token or a User token."""
    if page in _CACHE:
        return _CACHE[page]
    raw = os.environ["FB_PAGE_TOKEN"].strip()
    tok = raw
    try:
        me = requests.get(f"https://graph.facebook.com/{ver}/me",
                          params={"fields": "id,name", "access_token": raw}, timeout=30).json()
        if "error" in me:
            print("   Facebook key problem:", me["error"].get("message", "")[:200])
        elif str(me.get("id")) == str(page):
            print(f"   Facebook key: Page key for '{me.get('name')}' (good)")
        else:
            print(f"   Facebook key: personal key of '{me.get('name')}' -> getting the Page key")
            pg = requests.get(f"https://graph.facebook.com/{ver}/{page}",
                              params={"fields": "name,access_token", "access_token": raw}, timeout=30).json()
            if pg.get("access_token"):
                tok = pg["access_token"]
                print(f"   Facebook key: got Page key for '{pg.get('name')}'")
            else:
                print("   Facebook key: could not get Page key:", str(pg.get("error", pg))[:200])
    except requests.RequestException as e:
        print("   Facebook key check skipped:", str(e)[:120])
    _CACHE[page] = tok
    return tok


def upload(video_path, thumb_path, meta, publish_at_utc, cfg):
    ver = cfg["facebook"].get("graph_version", "v23.0")
    page = os.environ["FB_PAGE_ID"]
    url = f"https://graph-video.facebook.com/{ver}/{page}/videos"
    data = {"access_token": _token(ver, page),
            "title": meta["fb_title"][:250],
            "description": meta["description_full"][:5000]}
    if publish_at_utc is not None and publish_at_utc.timestamp() > time.time() + 11 * 60:
        data["published"] = "false"
        data["scheduled_publish_time"] = str(int(publish_at_utc.timestamp()))
    last = None
    for attempt in range(3):
        has_thumb = bool(thumb_path) and os.path.exists(thumb_path)
        with open(video_path, "rb") as v, open(thumb_path if has_thumb else video_path, "rb") as th:
            files = {"source": ("episode.mp4", v, "video/mp4")}
            if has_thumb:
                files["thumb"] = ("thumb.jpg", th, "image/jpeg")       # our own thumbnail image
            try:
                r = requests.post(url, data=data, files=files, timeout=1800)
            except requests.RequestException as e:
                last = str(e); time.sleep(30); continue
        if r.status_code == 200:
            vid = r.json().get("id")
            print(f"   Facebook uploaded: video id {vid}"
                  + (" (scheduled)" if "scheduled_publish_time" in data else ""))
            return vid
        last = f"HTTP {r.status_code}: {r.text[:300]}"
        if r.status_code < 500:
            break
        time.sleep(30)
    raise RuntimeError("Facebook upload failed: " + str(last))


def _reel_cover(ver, vid, token, thumb_path):
    """Set our own cover image on a Reel (optional: never stops the post)."""
    if not thumb_path or not os.path.exists(thumb_path):
        return
    try:
        with open(thumb_path, "rb") as th:
            r = requests.post(f"https://graph.facebook.com/{ver}/{vid}/thumbnails",
                              data={"access_token": token, "is_preferred": "true"},
                              files={"source": ("cover.jpg", th, "image/jpeg")}, timeout=120)
        print("   Reel cover:", "set" if r.status_code == 200 else f"skipped ({r.status_code} {r.text[:150]})")
    except requests.RequestException as e:
        print("   Reel cover skipped:", str(e)[:120])


def upload_reel(video_path, caption, publish_at_utc, cfg, thumb_path=None):
    """Facebook Reels: 3-step upload (start -> upload bytes -> cover -> finish)."""
    ver = cfg["facebook"].get("graph_version", "v23.0")
    page = os.environ["FB_PAGE_ID"]
    token = _token(ver, page)
    base = f"https://graph.facebook.com/{ver}/{page}/video_reels"
    r = requests.post(base, data={"upload_phase": "start", "access_token": token}, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"Reel start failed: {r.status_code} {r.text[:300]}")
    vid = r.json()["video_id"]
    up_url = r.json().get("upload_url", f"https://rupload.facebook.com/video-upload/{ver}/{vid}")
    size = os.path.getsize(video_path)
    with open(video_path, "rb") as f:
        r = requests.post(up_url, data=f, timeout=1800, headers={
            "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)})
    if r.status_code != 200:
        raise RuntimeError(f"Reel upload failed: {r.status_code} {r.text[:300]}")
    _reel_cover(ver, vid, token, thumb_path)
    fin = {"upload_phase": "finish", "video_id": vid, "access_token": token,
           "description": caption[:2200], "video_state": "PUBLISHED"}
    if publish_at_utc is not None and publish_at_utc.timestamp() > time.time() + 11 * 60:
        fin["video_state"] = "SCHEDULED"
        fin["scheduled_publish_time"] = str(int(publish_at_utc.timestamp()))
    r = requests.post(base, data=fin, timeout=120)
    if r.status_code != 200:
        raise RuntimeError(f"Reel finish failed: {r.status_code} {r.text[:300]}")
    print(f"   Facebook Reel uploaded: {vid}" + (" (scheduled)" if fin["video_state"] == "SCHEDULED" else ""))
    return vid
