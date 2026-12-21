"""
Eye-catching thumbnails (YouTube 1280x720 and Shorts/Reels 1080x1920).

What makes animated-channel thumbnails get clicked:
- one bold background colour with a light "burst" behind the characters
- 2-4 HUGE words, white with a thick black outline, one word in yellow
- Leo (always the same look = the channel's face) big and expressive,
  plus 1-2 other stick figures reacting to him
- every character has a white "sticker" outline so it pops off the background
- one extra eye-catcher: a speech bubble, a red arrow or a big icon
Each video gets a different layout, colour and cast, so no two thumbnails look the same.
"""
import math
import os
import random
import subprocess
import zlib

import cairocffi as cairo

from . import cast as C
from .draw import draw_icon, hexrgb, ICONS

BACKGROUNDS = [  # (background, burst) - strong colours that stand out in a white YouTube feed
    ("#1E3A8A", "#3B5BDB"), ("#7C2D12", "#C2410C"), ("#14532D", "#15803D"), ("#581C87", "#7E22CE"),
    ("#0F172A", "#334155"), ("#9F1239", "#E11D48"), ("#0E7490", "#06B6D4"), ("#B45309", "#F59E0B"),
    ("#111827", "#4B5563"), ("#065F46", "#10B981"), ("#3730A3", "#6366F1"), ("#831843", "#DB2777"),
]
YELLOW = (1.0, 0.85, 0.1)
RED = (0.93, 0.16, 0.18)
WHITE = (1, 1, 1)
BLACK = (0.05, 0.05, 0.07)
REACTIONS = ["scared", "facepalm", "point", "shrug", "happy", "think", "talk"]
BUBBLES = ["?!", "WAIT...", "WHY?!", "OMG", "...", "NO WAY", "HUH?", "SAME"]


def _rnd(ep):
    return random.Random(zlib.crc32(ep.get("title", "x").encode()))


def _companions(ep, rnd, k):
    """Pick the 1-2 most-used other characters in this script (or fun defaults)."""
    count = {}
    for b in ep.get("beats", []):
        for ch in b.get("chars", []):
            w = ch.get("who")
            if w and w not in ("leo", "crowd") and w in C.CAST:
                count[w] = count.get(w, 0) + 1
    picks = sorted(count, key=lambda w: -count[w])[:k]
    pool = [w for w in ("kai", "sam", "mia", "max", "sage", "ivy") if w not in picks]
    rnd.shuffle(pool)
    while len(picks) < k:
        picks.append(pool.pop())
    return picks


def _burst(c, cx, cy, r, col, rays=18):
    c.save()
    c.set_source_rgba(*col, 0.55)
    for i in range(rays):
        a0 = i * 2 * math.pi / rays
        a1 = a0 + math.pi / rays
        c.move_to(cx, cy)
        c.line_to(cx + math.cos(a0) * r, cy + math.sin(a0) * r)
        c.line_to(cx + math.cos(a1) * r, cy + math.sin(a1) * r)
        c.close_path()
    c.fill()
    pat = cairo.RadialGradient(cx, cy, 0, cx, cy, r * 0.75)
    pat.add_color_stop_rgba(0, 1, 1, 1, 0.35)
    pat.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(pat)
    c.arc(cx, cy, r * 0.75, 0, 2 * math.pi)
    c.fill()
    c.restore()


def _sticker_person(c, name, x, y, scale, facing, pose, t=1.3):
    """Draw a character with a thick white outline (sticker look), then the character itself."""
    saved = dict(C.CAST[name])
    lw = C.STYLE["lw"]
    C.CAST[name] = dict(saved, color="#FFFFFF", detail=saved["detail"] if saved["detail"] != "classic" else None)
    C.STYLE["lw"] = lw + 16
    C.draw_person(c, name, x, y, scale, facing, pose, t, 1.0)
    C.CAST[name] = saved
    C.STYLE["lw"] = lw
    C.draw_person(c, name, x, y, scale, facing, pose, t, 1.0)


def _font(c, size):
    c.select_font_face("DejaVu Sans", 0, 1)
    c.set_font_size(size)


def _words(ep):
    """2-4 punchy words; *word* = the yellow word."""
    t = (ep.get("thumbnail_text") or "").strip()
    if not t or len(t.replace("*", "").split()) > 5:
        words = [w for w in ep.get("title", "").replace("#shorts", "").split() if w]
        t = " ".join(words[:4])
    if "*" not in t:
        ws = t.split()
        if ws:
            longest = max(range(len(ws)), key=lambda i: len(ws[i]))
            ws[longest] = "*" + ws[longest] + "*"
            t = " ".join(ws)
    return t.upper()


def _lines(c, text, max_w, size):
    _font(c, size)
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if c.text_extents(test.replace("*", ""))[4] > max_w and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


def _big_text(c, text, x, y, max_w, max_h, size, align="left"):
    """Huge outlined text that fits in the box (shrinks if needed)."""
    while size > 40:
        lines = _lines(c, text, max_w, size)
        widest = max(c.text_extents(l.replace("*", ""))[4] for l in lines)
        if len(lines) * size * 1.05 <= max_h and widest <= max_w:
            break
        size -= 6
    _font(c, size)
    lh = size * 1.05
    ty = y - (len(lines) * lh) / 2 + size * 0.8
    for line in lines:
        parts, hot, cur = [], False, ""
        for ch in line:
            if ch == "*":
                if cur:
                    parts.append((cur, hot))
                cur, hot = "", not hot
            else:
                cur += ch
        if cur:
            parts.append((cur, hot))
        width = sum(c.text_extents(p)[4] for p, _ in parts)
        tx = x if align == "left" else x - width / 2
        for p, is_hot in parts:
            c.move_to(tx, ty)
            c.text_path(p)
            c.set_line_join(1)
            c.set_source_rgb(*BLACK)
            c.set_line_width(size * 0.16)
            c.stroke_preserve()
            c.set_source_rgb(*(YELLOW if is_hot else WHITE))
            c.fill()
            tx += c.text_extents(p)[4]
        ty += lh


def _bubble(c, x, y, text, size=64, W=1280):
    _font(c, size)
    w = c.text_extents(text)[4] + 60
    h = size * 1.6
    x = max(w / 2 + 20, min(W - w / 2 - 20, x))
    c.save()
    c.translate(x, y)
    c.rotate(-0.08)
    c.new_path()
    c.move_to(-w / 2 + 30, -h / 2)
    c.line_to(w / 2 - 30, -h / 2)
    c.arc(w / 2 - 30, -h / 2 + 30, 30, -math.pi / 2, 0)
    c.line_to(w / 2, h / 2 - 30)
    c.arc(w / 2 - 30, h / 2 - 30, 30, 0, math.pi / 2)
    c.line_to(-w / 2 + 70, h / 2)
    c.line_to(-w / 2 + 20, h / 2 + 50)        # tail
    c.line_to(-w / 2 + 40, h / 2)
    c.line_to(-w / 2 + 30, h / 2)
    c.arc(-w / 2 + 30, h / 2 - 30, 30, math.pi / 2, math.pi)
    c.line_to(-w / 2, -h / 2 + 30)
    c.arc(-w / 2 + 30, -h / 2 + 30, 30, math.pi, 1.5 * math.pi)
    c.close_path()
    c.set_source_rgb(*WHITE)
    c.fill_preserve()
    c.set_source_rgb(*BLACK)
    c.set_line_width(7)
    c.stroke()
    c.move_to(-c.text_extents(text)[4] / 2, size * 0.36)
    c.set_source_rgb(*BLACK)
    c.show_text(text)
    c.restore()


def _arrow(c, x0, y0, x1, y1, w=26):
    a = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    c.save()
    c.translate(x0, y0)
    c.rotate(a)
    c.move_to(0, -w / 2)
    c.curve_to(L * 0.4, -w / 2 - 18, L * 0.7, -w / 2 - 10, L - w * 2, -w / 2)
    c.line_to(L - w * 2, -w * 1.5)
    c.line_to(L, 0)
    c.line_to(L - w * 2, w * 1.5)
    c.line_to(L - w * 2, w / 2)
    c.curve_to(L * 0.7, w / 2 - 10, L * 0.4, w / 2 - 18, 0, w / 2)
    c.close_path()
    c.set_source_rgb(*RED)
    c.fill_preserve()
    c.set_source_rgb(*WHITE)
    c.set_line_width(7)
    c.stroke()
    c.restore()


def _icon_badge(c, name, x, y, r):
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgb(*WHITE)
    c.fill_preserve()
    c.set_source_rgb(*BLACK)
    c.set_line_width(7)
    c.stroke()
    draw_icon(c, name if name in ICONS else "brain", x, y, r / 125, 1.0, 7)


def _save(s, path):
    png = path + ".png"
    s.write_to_png(png)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", png, "-q:v", "2", path], check=True)
    os.remove(png)


def thumbnail_wide(ep, path, seed=0):
    W, H = 1280, 720
    rnd = _rnd(ep)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    bg, burst = BACKGROUNDS[rnd.randrange(len(BACKGROUNDS))]
    c.set_source_rgb(*hexrgb(bg))
    c.paint()
    text_left = rnd.random() < 0.6
    cx = 935 if text_left else 345                       # centre of the character group
    _burst(c, cx, 420, 760, hexrgb(burst))
    k = rnd.choice([1, 2, 2])
    comps = _companions(ep, rnd, k)
    leo_pose = ep.get("thumbnail_pose") if ep.get("thumbnail_pose") in C.POSES else rnd.choice(["think", "scared", "sad", "shrug"])
    side = 1 if text_left else -1
    if k == 2:                                           # one friend on each side of Leo
        _sticker_person(c, comps[1], cx - 205 * side, 715, 1.3, side, rnd.choice(REACTIONS))
        _sticker_person(c, comps[0], cx + 205 * side, 715, 1.3, -side, rnd.choice(REACTIONS))
        _sticker_person(c, "leo", cx, 730, 1.9, side, leo_pose)
    else:                                                # Leo big + one friend reacting
        _sticker_person(c, comps[0], cx + 175 * side, 715, 1.45, -side, rnd.choice(REACTIONS))
        _sticker_person(c, "leo", cx - 50 * side, 730, 2.0, side, leo_pose)
    # extra eye-catcher
    extra = rnd.choice(["bubble", "icon"] + (["arrow"] if k == 1 else []))
    if extra == "bubble":
        _bubble(c, cx + 200 * side, 95, rnd.choice(BUBBLES), 54)
    elif extra == "arrow":
        _arrow(c, 640 - 20 * side, 640, cx - 150 * side, 470)
    else:
        _icon_badge(c, ep.get("thumbnail_icon") or "brain", cx + 215 * side, 110, 82)
    # the words
    tx = 45 if text_left else 675
    _big_text(c, _words(ep), tx, H / 2, 565, 640, 170, "left")
    _save(s, path)


def thumbnail_tall(ep, path, seed=0):
    W, H = 1080, 1920
    rnd = _rnd(ep)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    bg, burst = BACKGROUNDS[rnd.randrange(len(BACKGROUNDS))]
    c.set_source_rgb(*hexrgb(bg))
    c.paint()
    _burst(c, W / 2, 1250, 1300, hexrgb(burst))
    text = _words(ep)
    if ep.get("title", "").upper().startswith("QUIZ") or "?" in ep.get("title", ""):
        text = text if text.endswith("?") else text + "?"
    _big_text(c, text, W / 2, 380, 990, 560, 190, "center")
    comps = _companions(ep, rnd, 2)
    leo_pose = ep.get("thumbnail_pose") if ep.get("thumbnail_pose") in C.POSES else rnd.choice(["think", "scared", "shrug"])
    _sticker_person(c, comps[1], 215, 1860, 2.35, 1, rnd.choice(REACTIONS))
    _sticker_person(c, comps[0], 865, 1860, 2.35, -1, rnd.choice(REACTIONS))
    _sticker_person(c, "leo", W / 2, 1890, 3.3, 1, leo_pose)
    if rnd.random() < 0.5:
        _bubble(c, 820, 790, rnd.choice(BUBBLES), 74, W)
    else:
        _icon_badge(c, ep.get("thumbnail_icon") or "brain", 860, 790, 115)
    _save(s, path)
