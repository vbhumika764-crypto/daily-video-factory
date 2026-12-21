"""
Post already-made videos (downloaded from an earlier GitHub run) to the Facebook Page, right away.
Each folder holds video.mp4, thumbnail.jpg and upload_info.txt. Shorts go up as Reels, long videos as videos.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yaml
from factory import publish_facebook as FB

root = sys.argv[1] if len(sys.argv) > 1 else "files"
cfg = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config.yaml")))


def parse(path):
    txt = open(path, encoding="utf-8").read()
    title = re.search(r"^TITLE: (.*)$", txt, re.M).group(1).strip()
    desc = txt.split("DESCRIPTION:\n", 1)[1].rsplit("\n\nTAGS:", 1)[0].strip()
    tags = [t.strip() for t in re.search(r"^TAGS: (.*)$", txt, re.M).group(1).split(",") if t.strip()]
    return title, desc, tags


infos = sorted(glob.glob(os.path.join(root, "**", "upload_info.txt"), recursive=True))
print(f"Found {len(infos)} videos")
ok = fail = 0
for info in infos:
    d = os.path.dirname(info)
    title, desc, tags = parse(info)
    thumb = os.path.join(d, "thumbnail.jpg")
    thumb = thumb if os.path.exists(thumb) else None
    mp4 = os.path.join(d, "video.mp4")
    short = "#shorts" in title.lower() or "short" in d.lower()
    fb_title = re.sub(r"\s*#shorts\b", "", title, flags=re.I).strip()
    print(f"=== {os.path.basename(d)} -> Facebook {'Reel' if short else 'video'} now: {fb_title}")
    try:
        if short:
            FB.upload_reel(mp4, fb_title + "\n\n" + desc, None, cfg, thumb)
        else:
            FB.upload(mp4, thumb, {"youtube_title": title, "fb_title": fb_title, "description_full": desc,
                                   "tags": tags}, None, cfg)
        ok += 1
    except Exception as e:
        print("   Facebook failed:", str(e)[:300]); fail += 1
print(f"Done: {ok} posted, {fail} failed")
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    open(summary, "a").write(f"### Facebook: {ok} posted, {fail} failed\n")
if fail and not ok:
    sys.exit(1)
