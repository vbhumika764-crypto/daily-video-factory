"""Vertical (9:16) cover image for Shorts / Reels."""
import math
import os
import subprocess

import cairocffi as cairo

from .cast import draw_person, CAST
from .draw import paper, hand_text, draw_icon, fill_now, hexrgb, tint


def thumbnail_vertical(ep, path, seed=0):
    W, H = 1080, 1920
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    paper(c, W, H, seed)
    hero = ep.get("hero", "leo")
    if hero not in CAST:
        hero = "leo"
    col = hexrgb(CAST[hero]["color"])
    # big title at the top
    text = ep.get("thumbnail_text") or ep["title"]
    if len(ep["title"].split()) <= 8 and ep["title"].lower().startswith(text.replace("*", "").strip().lower()):
        text = ep["title"]                         # use the full title when the short text is just a cut-off copy
    hand_text(c, text, W / 2, 470, 120, 1.0, hot=col, max_w=940)
    # coloured circle + character in the lower half
    c.arc(W / 2, 1330, 360, 0, 2 * math.pi)
    fill_now(c, tint(col, 0.9))
    draw_person(c, hero, W / 2, 1760, 2.3, 1, ep.get("thumbnail_pose", "think"), 1.3, 1.0)
    ic = ep.get("thumbnail_icon")
    if ic:
        draw_icon(c, ic, W / 2 + 300, 1020, 0.8, 1.0, 6)
    png = path + ".png"
    s.write_to_png(png)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", png, "-q:v", "3", path], check=True)
    os.remove(png)
