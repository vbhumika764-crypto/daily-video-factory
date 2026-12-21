"""
Check what is really on Facebook and YouTube (posted AND scheduled) and compare it with the
used-topics list (data/life_history.json).

  python tools/check_socials.py            # report only
  python tools/check_socials.py --update   # keep only topics that are posted/scheduled on Facebook or YouTube
                                           # (topics found nowhere are removed, so they can be made again)
The report goes to the GitHub job summary. No keys are printed.
"""
import difflib
import json
import os
import re
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIST = os.path.join(ROOT, "data", "life_history.json")
VER = "v23.0"


def norm(s):
    s = re.sub(r"#\w+", " ", s or "")
    s = re.sub(r"[^a-z0-9 ]", " ", s.lower())
    return " ".join(s.split())


# ------------------------------------------------------------------ Facebook
def fb_items():
    page, raw = os.environ.get("FB_PAGE_ID", ""), os.environ.get("FB_PAGE_TOKEN", "").strip()
    if not page or not raw:
        return None, "Facebook keys missing"
    tok = raw
    try:
        me = requests.get(f"https://graph.facebook.com/{VER}/me", params={"fields": "id", "access_token": raw}, timeout=30).json()
        if str(me.get("id")) != str(page):
            pg = requests.get(f"https://graph.facebook.com/{VER}/{page}",
                              params={"fields": "access_token", "access_token": raw}, timeout=30).json()
            tok = pg.get("access_token", raw)
    except requests.RequestException:
        pass
    out, errors = [], []

    def pull(edge, fields, kind):
        url = f"https://graph.facebook.com/{VER}/{page}/{edge}"
        params = {"fields": fields, "limit": 100, "access_token": tok}
        for _ in range(20):
            r = requests.get(url, params=params, timeout=60).json()
            if "error" in r:
                errors.append(f"{edge}: {r['error'].get('message', '')[:150]}")
                return
            for v in r.get("data", []):
                text = v.get("title") or v.get("description") or v.get("message") or ""
                first = text.strip().split("\n")[0]
                when = v.get("scheduled_publish_time") or v.get("created_time") or ""
                sched = bool(v.get("scheduled_publish_time")) or v.get("is_published") is False \
                    or (v.get("status") or {}).get("video_status") == "scheduled"
                out.append({"kind": kind, "title": first[:150], "text": text[:400], "when": str(when),
                            "state": "scheduled" if sched else "posted", "id": v.get("id")})
            nxt = r.get("paging", {}).get("next")
            if not nxt:
                return
            url, params = nxt, None

    pull("videos", "id,title,description,created_time,published,scheduled_publish_time", "video")
    pull("video_reels", "id,description,created_time,status", "reel")
    pull("scheduled_posts", "id,message,created_time,scheduled_publish_time", "scheduled post")
    seen, uniq = set(), []
    for it in out:
        if it["id"] in seen:
            continue
        seen.add(it["id"])
        uniq.append(it)
    return uniq, "; ".join(errors)


# ------------------------------------------------------------------ YouTube
def yt_items():
    if not os.environ.get("YT_REFRESH_TOKEN"):
        return None, "YouTube keys missing"
    sys.path.insert(0, ROOT)
    from life.publish_youtube import _service
    yt = _service()
    ch = yt.channels().list(part="contentDetails", mine=True).execute()
    uploads = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    for _ in range(20):
        r = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=tok).execute()
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        tok = r.get("nextPageToken")
        if not tok:
            break
    out = []
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,status", id=",".join(ids[i:i + 50])).execute()
        for v in r.get("items", []):
            st = v["status"]
            state = "scheduled" if st.get("publishAt") and st.get("privacyStatus") == "private" else st.get("privacyStatus")
            out.append({"kind": "video", "title": v["snippet"]["title"], "text": v["snippet"].get("description", "")[:400],
                        "when": st.get("publishAt") or v["snippet"].get("publishedAt", ""), "state": state, "id": v["id"]})
    return out, ""


def found(title, items):
    t = norm(title)
    if not t or not items:
        return None
    for it in items:
        cand = norm(it["title"])
        if t == cand or (len(t) > 12 and (t in cand or cand in t)) or t in norm(it["text"])[:len(t) + 40]:
            return it
        if difflib.SequenceMatcher(None, t, cand).ratio() >= 0.85:
            return it
    return None


def main():
    update = "--update" in sys.argv
    hist = json.load(open(HIST))
    fb, fb_err = fb_items()
    yt, yt_err = yt_items()
    lines = ["## Social check", ""]
    lines.append(f"Facebook: {len(fb) if fb is not None else 'not checked'} items "
                 f"({sum(1 for i in fb or [] if i['state'] == 'scheduled')} scheduled)" + (f" - note: {fb_err}" if fb_err else ""))
    lines.append(f"YouTube: {len(yt) if yt is not None else 'not checked'} items "
                 f"({sum(1 for i in yt or [] if i['state'] == 'scheduled')} scheduled)" + (f" - note: {yt_err}" if yt_err else ""))
    lines += ["", "| # | Date | Kind | Title | Facebook | YouTube |", "|---|---|---|---|---|---|"]
    keep, drop = [], []
    for n, h in enumerate(hist, 1):
        f = found(h["title"], fb)
        y = found(h["title"], yt)
        fs = f["state"] if f else ("?" if fb is None else "-")
        ys = y["state"] if y else ("?" if yt is None else "-")
        lines.append(f"| {n} | {h['date']} | {h['kind']} | {h['title']} | {fs} | {ys} |")
        (keep if (f or y or fb is None or yt is None) else drop).append(h)
    lines += ["", f"On at least one social: **{len(keep)}**  -  on neither (free to reuse): **{len(drop)}**"]
    for h in drop:
        lines.append(f"- free again: {h['title']} ({h['topic']})")
    if fb is None or yt is None:
        lines.append("\nOne social could not be checked, so nothing was removed.")
    elif update and drop:
        json.dump(keep, open(HIST, "w"), ensure_ascii=False, indent=1)
        lines.append(f"\nUpdated used-topics list: removed {len(drop)} topics that are not on Facebook or YouTube.")
    elif update:
        lines.append("\nUsed-topics list already matches - nothing to change.")
    report = "\n".join(lines)
    print(report)
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        open(summ, "a").write(report + "\n")


if __name__ == "__main__":
    main()
