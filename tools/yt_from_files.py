"""
Upload already-made videos (downloaded from an earlier GitHub run) to YouTube.
Each folder holds video.mp4, thumbnail.jpg and upload_info.txt.
If the folder's posting time is still ahead, the video is scheduled for that time;
otherwise it goes public right away. Long videos first, then Shorts.
"""
import datetime as dt
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yaml
from life import publish_youtube as YT

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
root = sys.argv[1] if len(sys.argv) > 1 else "files"
cfg = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config.yaml")))


def parse(path):
    txt = open(path, encoding="utf-8").read()
    title = re.search(r"^TITLE: (.*)$", txt, re.M).group(1).strip()
    when = re.search(r"^POST AT \(India time\): (.*)$", txt, re.M).group(1).strip()
    desc = txt.split("DESCRIPTION:\n", 1)[1].rsplit("\n\nTAGS:", 1)[0].strip()
    tags = [t.strip() for t in re.search(r"^TAGS: (.*)$", txt, re.M).group(1).split(",") if t.strip()]
    return title, when, desc, tags


def num(p):
    m = re.match(r"(\d+)", os.path.basename(os.path.dirname(p)))
    return int(m.group(1)) if m else 99


infos = sorted(glob.glob(os.path.join(root, "**", "upload_info.txt"), recursive=True), key=num)
print(f"Found {len(infos)} videos")
ok = fail = 0
for info in infos:
    d = os.path.dirname(info)
    title, when, desc, tags = parse(info)
    publish = None
    try:
        t = dt.datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=IST)
        if t > dt.datetime.now(IST) + dt.timedelta(minutes=20):
            publish = t.astimezone(dt.timezone.utc)
    except ValueError:
        pass
    thumb = os.path.join(d, "thumbnail.jpg")
    meta = {"youtube_title": title, "description_full": desc, "tags": tags}
    print(f"=== {os.path.basename(d)} -> {'scheduled ' + when if publish else 'public now'}")
    try:
        YT.upload(os.path.join(d, "video.mp4"), thumb if os.path.exists(thumb) else None, meta, publish, cfg, "en")
        ok += 1
    except Exception as e:
        print("   YouTube failed:", str(e)[:300]); fail += 1
print(f"Done: {ok} uploaded, {fail} failed")
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    open(summary, "a").write(f"### YouTube: {ok} uploaded, {fail} failed\n")
