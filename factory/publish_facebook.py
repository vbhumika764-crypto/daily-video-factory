"""
Post the video to your Facebook Page with the Meta Graph API.
Needs env: FB_PAGE_ID, FB_PAGE_TOKEN (a never-expiring Page token, see SETUP.md).
"""
import os
import time

import requests


def upload(video_path, thumb_path, meta, publish_at_utc, cfg):
    ver = cfg["facebook"].get("graph_version", "v23.0")
    page = os.environ["FB_PAGE_ID"]
    url = f"https://graph-video.facebook.com/{ver}/{page}/videos"
    data = {"access_token": os.environ["FB_PAGE_TOKEN"],
            "title": meta["fb_title"][:250],
            "description": meta["description_full"][:5000]}
    if publish_at_utc is not None and publish_at_utc.timestamp() > time.time() + 11 * 60:
        data["published"] = "false"
        data["scheduled_publish_time"] = str(int(publish_at_utc.timestamp()))
    last = None
    for attempt in range(3):
        with open(video_path, "rb") as v, open(thumb_path, "rb") as th:
            try:
                r = requests.post(url, data=data, files={"source": ("episode.mp4", v, "video/mp4"),
                                                         "thumb": ("thumb.jpg", th, "image/jpeg")},
                                  timeout=1800)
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


def upload_reel(video_path, caption, publish_at_utc, cfg):
    """Facebook Reels: 3-step upload (start -> upload bytes -> finish)."""
    ver = cfg["facebook"].get("graph_version", "v23.0")
    page = os.environ["FB_PAGE_ID"]
    token = os.environ["FB_PAGE_TOKEN"]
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
