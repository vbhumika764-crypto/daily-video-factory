"""
Golu & Friends - daily cartoon factory.

Every day (see daily_plan in config.yaml):
  4 Hindi videos + 4 Hindi Shorts + 4 English videos + 4 English Shorts,
  all newly written (no clips, no repeats), posted in 4 rounds 2 hours apart.

  python main.py                 # make today's items and post them
  python main.py --no-upload     # make them only (see output/)
  python main.py --demo          # no API key needed: renders the samples
  python main.py --only 3        # make just the first 3 items (quick test)
"""
import argparse
import datetime as dt
import functools
import json
import os
import shutil
import traceback

import yaml

from factory import render, story, themes, voice
from factory.thumbnail import make_thumbnail

ROOT = os.path.dirname(os.path.abspath(__file__))
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
SAMPLES = {"story": "sample_{l}.json", "song": "sample_song_{l}.json", "rhymes": "sample_rhymes_{l}.json",
           "mini": "sample_mini_{l}.json", "rhyme": "sample_rhyme_short_{l}.json"}


def load_json(p, default):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def publish_time(today, hhmm):
    h, m = map(int, hhmm.split(":"))
    t = dt.datetime(today.year, today.month, today.day, h, m, tzinfo=IST)
    if t < dt.datetime.now(IST) + dt.timedelta(minutes=20):
        return None                           # too late today -> publish immediately
    return t.astimezone(dt.timezone.utc)


def description(ep, cfg, lang, short=False):
    ui = cfg["ui"][lang]
    tags = " ".join("#" + t.replace(" ", "") for t in ep.get("tags", [])[:3])
    extra = ("\n\nखुशीपुर गाँव के गोलू और दोस्तों के साथ हर दिन नई कहानियाँ और राइम्स! चैनल को Subscribe करें।"
             if lang == "hi" else
             "\n\nNew stories and rhymes every day with Golu & Friends from Khushipur village! Subscribe for more.")
    moral = f"\n\n{ui['moral_label']} {ep['moral']}" if ep.get("moral") else ""
    sh = " #Shorts" if short else ""
    return f"{ep.get('description', '')}{moral}{extra}\n\n{tags}{sh}"


def build_jobs(cfg):
    plan = cfg["daily_plan"]
    rounds = cfg["posting_rounds_ist"]
    jobs = []
    for r in range(len(rounds)):
        for lang in ("hi", "en"):
            if lang not in plan:
                continue
            v, sh = plan[lang].get("videos", []), plan[lang].get("shorts", [])
            if r < len(v):
                jobs.append({"lang": lang, "format": "video", "kind": v[r], "round": r})
            if r < len(sh):
                jobs.append({"lang": lang, "format": "short", "kind": sh[r], "round": r})
    return jobs


def assign_topics(jobs, history, today, extra):
    rhyme_jobs = [j for j in jobs if j["kind"].split(":")[0] in ("rhymes", "rhyme")]
    other = [j for j in jobs if j["kind"].split(":")[0] not in ("rhymes", "rhyme")]
    t1 = themes.pick_topics(len(other), history, today, extra=extra)
    t2 = themes.pick_topics(len(rhyme_jobs), history, today, bank=themes.RHYME_TOPICS)
    for j, t in zip(other, t1):
        j["topic"] = t
    for j, t in zip(rhyme_jobs, t2):
        j["topic"] = t


def write(job, cfg, history, today_items, demo):
    lang = job["lang"]
    kind, _, genre = job["kind"].partition(":")
    if demo:
        p = os.path.join(ROOT, "samples", f"sample_{kind}_{genre}_{lang}.json")
        if not genre or not os.path.exists(p):
            p = os.path.join(ROOT, "samples", SAMPLES[kind].format(l=lang))
        if not os.path.exists(p):
            p = os.path.join(ROOT, "samples", SAMPLES[kind].format(l="en"))
            lang = job["lang"] = "en"
        ep = load_json(p, None)
        ep.setdefault("type", {"story": "story", "song": "song"}.get(kind, kind))
        ep["lang"] = lang
        ep["topic"] = ep.get("theme", "demo")
        return ep
    titles = [h.get("title") for h in history] + [t.get("title") for t in today_items]
    if kind == "story":
        return story.write_episode(lang, job["topic"], titles, cfg, history=history, today_items=today_items,
                                   genre=genre or None)
    if kind == "song":
        return story.write_song_episode(lang, job["topic"], titles, cfg, history=history, today_items=today_items)
    if kind == "rhymes":
        return story.write_rhymes_episode(lang, job["topic"], history, today_items, cfg)
    if kind == "mini":
        return story.write_mini_story(lang, job["topic"], history, today_items, cfg, genre=genre or None)
    if kind == "rhyme":
        return story.write_rhyme_short(lang, job["topic"], history, today_items, cfg)
    raise ValueError(f"unknown kind {kind}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--demo", action="store_true", help="render the samples, no AI key needed")
    ap.add_argument("--only", type=int, default=0)
    ap.add_argument("--offline-voices", action="store_true")
    a = ap.parse_args()

    cfg = yaml.safe_load(open(os.path.join(ROOT, "config.yaml"), encoding="utf-8"))
    from factory.characters import set_style
    set_style(cfg.get("style", "lineart"))
    hist_path = os.path.join(ROOT, "data", "history.json")
    history = load_json(hist_path, [])
    extra_fest = {}
    fest_path = os.path.join(ROOT, "data", "festivals.yaml")
    if os.path.exists(fest_path):
        extra_fest = {str(k): v for k, v in (yaml.safe_load(open(fest_path, encoding="utf-8")) or {}).items()}

    today = dt.datetime.now(IST).date()
    jobs = build_jobs(cfg)[: a.only or None]
    assign_topics(jobs, history, today, extra_fest)
    out_root = os.path.join(ROOT, "output", today.isoformat())
    os.makedirs(out_root, exist_ok=True)
    today_items, summary = [], []

    for n, job in enumerate(jobs):
        lang, fmt, rnd = job["lang"], job["format"], job["round"]
        kind = job["kind"].split(":")[0]
        print(f"\n=== {n + 1}/{len(jobs)}  round {rnd + 1}  [{lang} {fmt}: {kind}]  topic: {job.get('topic', ('', ''))[1]}")
        item_dir = os.path.join(out_root, f"r{rnd + 1}_{lang}_{fmt}_{job['kind'].replace(':', '_')}")
        work = os.path.join(item_dir, "work")
        os.makedirs(work, exist_ok=True)
        try:
            ep = write(job, cfg, history, today_items, a.demo)
            lang = ep["lang"]
            synth = functools.partial(voice.synthesize_lines, lang=lang, voices_cfg=cfg["voices"],
                                      cache_dir=os.path.join(work, "voice"), force_offline=a.offline_voices)
            seed = today.toordinal() * 100 + n
            ui = cfg["ui"][lang]
            when = publish_time(today, cfg["posting_rounds_ist"][rnd])
            if fmt == "video":
                for _ in range(5):                          # guarantee 5+ minutes
                    length = render.measure(ep, ui, synth, os.path.join(work, "measure"))
                    print(f"   length with voices: {length:.0f}s")
                    if length >= cfg["min_video_seconds"]:
                        break
                    if kind in ("song", "rhymes"):
                        ep["song_rounds"] = int(ep.get("song_rounds", 2 if kind == "song" else 1)) + 1
                    elif not a.demo:
                        ep = story.extend_episode(ep, cfg["min_video_seconds"] - length, cfg)
                    else:
                        break
                mp4 = os.path.join(item_dir, "video.mp4")
                r = render.render_episode(ep, ui, cfg["voices"], os.path.join(work, "r"), mp4, seed, synth)
                raw = os.path.join(work, "thumb_raw.png")
                r.thumbnail_frame(raw, ep.get("hero", "golu") if ep.get("hero") in render.CAST else "golu")
                thumb = make_thumbnail(raw, ep.get("thumbnail_text", ""), ui["series"],
                                       os.path.join(item_dir, "thumbnail.jpg"))
                title = ep.get("youtube_title") or ep["title"]
            else:
                mp4 = os.path.join(item_dir, "short.mp4")
                r = render.render_short(ep, ui, os.path.join(work, "r"), mp4, seed, synth,
                                        cfg.get("shorts", {}).get("max_seconds", 75))
                thumb = None
                title = (ep.get("youtube_title") or ep["title"])[:88]
                if "#shorts" not in title.lower():
                    title += " #Shorts"
            meta = {"youtube_title": title[:100], "fb_title": title[:250],
                    "description_full": description(ep, cfg, lang, short=(fmt == "short")),
                    "tags": ep.get("tags", [])}
            json.dump(ep, open(os.path.join(item_dir, "script.json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
            with open(os.path.join(item_dir, "upload_info.txt"), "w", encoding="utf-8") as f:
                f.write(f"FILE: {os.path.basename(mp4)}\nTITLE:\n{meta['youtube_title']}\n\nDESCRIPTION:\n"
                        f"{meta['description_full']}\n\nTAGS:\n{', '.join(meta['tags'])}\n\nPUBLISH AT (IST): "
                        f"{when.astimezone(IST).strftime('%Y-%m-%d %H:%M') if when else 'now'}\n"
                        f"AUDIENCE: Yes, it's made for kids\n")
            shutil.rmtree(work, ignore_errors=True)
            rec = {"date": today.isoformat(), "lang": lang, "format": fmt, "type": job["kind"], "title": ep["title"],
                   "topic": ep.get("topic"), "hooks": story.hooks_of(ep), "seconds": round(r.total)}

            if not a.no_upload:
                from factory import publish_facebook, publish_youtube
                if cfg["facebook"]["enabled"] and os.environ.get("FB_PAGE_TOKEN"):
                    try:
                        rec["facebook"] = (publish_facebook.upload(mp4, thumb, meta, when, cfg) if fmt == "video"
                                           else publish_facebook.upload_reel(mp4, meta["description_full"], when, cfg))
                    except Exception as e:
                        print("   FACEBOOK ERROR:", e)
                if (cfg["youtube"]["enabled"] and cfg["youtube"]["mode"] == "auto"
                        and os.environ.get("YT_REFRESH_TOKEN")):
                    try:
                        rec["youtube"] = publish_youtube.upload(mp4, thumb, meta, when, cfg, lang)
                    except Exception as e:
                        print("   YOUTUBE ERROR:", e)
                elif cfg["youtube"]["enabled"]:
                    print("   YouTube manual mode: download from GitHub Artifacts (see upload_info.txt)")
            today_items.append(rec)
            if not a.demo:
                history.append(rec)
                json.dump(history[-1500:], open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            summary.append(rec)
            print(f"   DONE: {mp4}  ({r.total:.0f}s)")
        except Exception:
            traceback.print_exc()
            summary.append({"job": f"{lang} {fmt} {kind}", "error": True})

    os.makedirs(os.path.dirname(hist_path), exist_ok=True)
    if not a.demo:
        json.dump(history[-1500:], open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(1 for s in summary if not s.get("error"))
    print(f"\nSUMMARY: {ok}/{len(summary)} made")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if ok == 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
