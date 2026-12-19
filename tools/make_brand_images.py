"""
Makes the official "Golu & Friends" character images and channel art,
drawn with the SAME code as the videos, so they always match.

  python tools/make_brand_images.py          -> images in brand/
"""
import io
import math
import os
import sys

import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import yaml                                                    # noqa: E402
from factory.characters import draw_character, rgb, set_style, STYLE   # noqa: E402
from factory.scenes import to_lineart                          # noqa: E402
set_style(yaml.safe_load(open(os.path.join(ROOT, "config.yaml"), encoding="utf-8")).get("style", "lineart"))
from factory.scenes import draw_background, draw_ambient, draw_prop   # noqa: E402

OUT = os.path.join(ROOT, "brand")
FONT = os.path.join(ROOT, "fonts", "Poppins-Bold.ttf")
FONT_M = os.path.join(ROOT, "fonts", "Poppins-Medium.ttf")

CHARS = {
    "golu":   {"name": "Golu",  "hi": "गोलू",  "col": "#3D8BD6", "bg": "#CFEAFB",
               "tag": "Brave & curious boy", "line": "Golu is here!"},
    "mishti": {"name": "Mishti", "hi": "मिष्टी", "col": "#8A55C9", "bg": "#EEDDFB",
               "tag": "Clever little girl", "line": "I have an idea!"},
    "toto":   {"name": "Toto",  "hi": "टोटो",  "col": "#2E9E4F", "bg": "#D6F5DD",
               "tag": "Funny little brother", "line": "Look look! Wow wow!"},
    "dadi":   {"name": "Dadi",  "hi": "दादी",  "col": "#E07A1F", "bg": "#FFE8CC",
               "tag": "Loving, wise grandma", "line": "Listen, my little ones..."},
}
EMOTIONS = [("happy", 0.0, "Happy"), ("laughing", 0.6, "Laughing"), ("surprised", 0.0, "Surprised"),
            ("sad", 0.0, "Sad"), ("scared", 0.0, "Scared"), ("angry", 0.0, "Angry"),
            ("thinking", 0.0, "Thinking"), ("happy", 0.7, "Talking")]
POSES = [("idle", 0.0, "Standing"), ("wave", 0.2, "Waving"), ("jump", 0.55, "Jumping"),
         ("dance", 0.0, "Dancing"), ("point", 0.0, "Pointing"), ("walk", 0.0, "Walking")]


def surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def to_pil(s):
    buf = io.BytesIO()
    s.write_to_png(buf)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


def char_img(name, scale, emotion="happy", talk=0.0, action="idle", at=0.0, facing=1, t=0.3, shadow=True):
    """Transparent PNG of one character, auto-cropped."""
    w, h = int(420 * scale), int(420 * scale)
    s, c = surface(w, h)
    st = {"t": t, "talk": talk, "emotion": emotion, "action": action, "action_t": at, "look": 0.2}
    if not shadow:
        c.push_group()
    draw_character(c, name, w / 2, h * 0.86, scale, facing, st)
    if not shadow:
        c.pop_group_to_source(); c.paint()
    im = to_pil(s)
    return im.crop(im.getbbox())


def font(size, medium=False):
    return ImageFont.truetype(FONT_M if medium else FONT, size, layout_engine=ImageFont.Layout.RAQM)


def text(draw, xy, txt, size, fill="#FFFFFF", stroke="#1F1F33", sw=None, anchor="mm", medium=False):
    sw = sw if sw is not None else max(2, size // 12)
    draw.text(xy, txt, font=font(size, medium), fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def bg_scene(w, h, location="park", tod="day", seed=5, t=3.0, weather="clear"):
    s, c = surface(w, h)
    sc = max(w / 1280, h / 720)
    c.translate((w - 1280 * sc) / 2, (h - 720 * sc) / 2)
    c.scale(sc, sc)
    draw_background(c, location, tod, seed, weather)
    if STYLE["mono"]:
        to_lineart(s, night=(tod == "night"))
    draw_ambient(c, location, tod, weather, t, seed)
    return to_pil(s)


def radial(w, h, inner, outer):
    s, c = surface(w, h)
    g = cairo.RadialGradient(w / 2, h / 2, 0, w / 2, h / 2, max(w, h) * 0.7)
    g.add_color_stop_rgb(0, *rgb(inner))
    g.add_color_stop_rgb(1, *rgb(outer))
    c.set_source(g); c.paint()
    # soft dots for a playful look
    for i in range(60):
        x = (i * 137.5 % 1) * w if False else (i * 97 % 100) / 100 * w
        y = (i * 53 % 100) / 100 * h
        c.arc(x, y, 6 + (i % 5) * 4, 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    return to_pil(s)


def fit(im, max_w, max_h):
    k = min(max_w / im.width, max_h / im.height, 1.0)
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS) if k < 1 else im


def paste(base, im, cx, bottom):
    base.alpha_composite(im, (int(cx - im.width / 2), int(bottom - im.height)))


def glow(im, radius=18, color=(255, 255, 255, 255)):
    pad = radius * 3
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
    big.alpha_composite(im, (pad, pad))
    im = big
    a = im.split()[-1].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(radius))
    g = Image.new("RGBA", im.size, color)
    g.putalpha(a.point(lambda v: min(255, v * 2)))
    out = Image.new("RGBA", im.size)
    out.alpha_composite(g); out.alpha_composite(im)
    return out.crop(out.getbbox())


def card(draw, box, fill, outline="#1F1F33", r=40, w=6):
    draw.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)


# ------------------------------------------------------------------ assets
def single_pngs():
    d = os.path.join(OUT, "characters_transparent")
    os.makedirs(d, exist_ok=True)
    for n in CHARS:
        char_img(n, 5.0, "happy", shadow=False).save(os.path.join(d, f"{n}.png"))
        char_img(n, 5.0, "laughing", 0.6, "wave", 0.2, shadow=False).save(os.path.join(d, f"{n}_waving.png"))


def model_sheet():
    W, H = 2400, 1350
    base = radial(W, H, "#FFF8E1", "#FFD8A8")
    dr = ImageDraw.Draw(base)
    text(dr, (W / 2, 105), "Golu & Friends", 120, fill="#FFD23F", sw=10)
    text(dr, (W / 2, 205), "गोलू और दोस्त  •  Meet the cast!", 52, fill="#FFFFFF", sw=6)
    xs = [330, 910, 1490, 2070]
    for x, (n, info) in zip(xs, CHARS.items()):
        card(dr, (x - 260, 290, x + 260, 1270), info["bg"])
        im = fit(glow(char_img(n, 2.6, "happy")), 480, 640)
        paste(base, im, x, 970)
        dr = ImageDraw.Draw(base)
        text(dr, (x, 1020), info["name"], 76, fill=info["col"], stroke="#FFFFFF", sw=7)
        text(dr, (x, 1092), info["hi"], 46, fill="#1F1F33", stroke="#FFFFFF", sw=4)
        text(dr, (x, 1158), info["tag"], 28, fill="#1F1F33", stroke="#FFFFFF", sw=0, medium=True)
        text(dr, (x, 1210), f"“{info['line']}”", 28, fill=info["col"], stroke="#FFFFFF", sw=0)
    base.convert("RGB").save(os.path.join(OUT, "01_cast_model_sheet.png"))


def expression_sheets():
    for n, info in CHARS.items():
        W, H = 2400, 1350
        base = radial(W, H, "#FFFFFF", info["bg"])
        dr = ImageDraw.Draw(base)
        text(dr, (W / 2, 90), f"{info['name']} ({info['hi']}) - Expressions", 80, fill=info["col"], stroke="#FFFFFF", sw=8)
        for i, (emo, talk, label) in enumerate(EMOTIONS):
            cx = 300 + (i % 4) * 600
            top = 180 + (i // 4) * 585
            card(dr, (cx - 270, top, cx + 270, top + 555), "#FFFFFF", outline=info["col"], w=5)
            im = fit(char_img(n, 1.85, emo, talk, t=0.0 if emo != "laughing" else 0.1), 500, 440)
            paste(base, im, cx, top + 475)
            dr = ImageDraw.Draw(base)
            text(dr, (cx, top + 515), label, 40, fill="#1F1F33", stroke="#FFFFFF", sw=0)
        base.convert("RGB").save(os.path.join(OUT, f"02_expressions_{n}.png"))


def pose_sheet():
    W, H = 2400, 1760
    base = radial(W, H, "#F2FBFF", "#BDE6FF")
    dr = ImageDraw.Draw(base)
    text(dr, (W / 2, 80), "Golu & Friends - Poses", 84, fill="#FFD23F", sw=8)
    names = list(CHARS)
    for r, n in enumerate(names):
        y = 560 + r * 375
        text(dr, (120, y - 120), CHARS[n]["name"], 46, fill=CHARS[n]["col"], stroke="#FFFFFF", sw=5)
        for i, (act, at, label) in enumerate(POSES):
            cx = 420 + i * 350
            im = char_img(n, 1.05, "laughing" if act in ("dance", "jump") else "happy", 0, act, at, t=0.15)
            paste(base, im, cx, y)
            dr = ImageDraw.Draw(base)
            if r == 0:
                text(dr, (cx, 165), label, 36, fill="#1F1F33", stroke="#FFFFFF", sw=0)
    base.convert("RGB").save(os.path.join(OUT, "03_pose_sheet.png"))


def profile_picture():
    S = 1600
    base = radial(S, S, "#FFE97A", "#FFB020")
    im = char_img("golu", 5.4, "laughing", 0.5)
    paste(base, im, S / 2 + 40, S * 1.08)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, S, S), fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(base, (0, 0), mask)
    out.resize((800, 800), Image.LANCZOS).save(os.path.join(OUT, "04_profile_picture_800.png"))


def group_scene(W, H, location, tod, scale, ground, xs, title=True, sub=None, emotions=None, title_y=None,
                title_size=None, props=(), acts=None):
    base = bg_scene(W, H, location, tod)
    if props:
        s, c = surface(W, H)
        sc = max(W / 1280, H / 720)
        c.translate((W - 1280 * sc) / 2, (H - 720 * sc) / 2); c.scale(sc, sc)
        for p, x, y in props:
            draw_prop(c, p, x, y, 1.2, 1.6)
        base.alpha_composite(to_pil(s))
    emos = emotions or ["laughing", "happy", "laughing", "happy"]
    acts = acts or ["wave", "jump", "dance", "wave"]
    for i, (n, x) in enumerate(zip(["dadi", "golu", "mishti", "toto"], xs)):
        im = char_img(n, scale, emos[i], 0.4 if emos[i] == "laughing" else 0,
                      acts[i] if n != "dadi" else "wave", 0.3 if n != "golu" else 0.5,
                      facing=1 if x < W / 2 else -1, t=0.2 + i)
        paste(base, glow(im, 10), x, ground)
    dr = ImageDraw.Draw(base)
    if title:
        ty = title_y or H * 0.2
        ts = title_size or int(H * 0.13)
        text(dr, (W / 2, ty), "Golu & Friends", ts, fill="#FFD23F", sw=max(8, ts // 10))
        if sub:
            text(dr, (W / 2, ty + ts * 0.95), sub, int(ts * 0.42), fill="#FFFFFF", sw=max(4, ts // 18))
    return base


def youtube_banner():
    W, H = 2560, 1440        # safe area: centre 1546 x 423
    b = group_scene(W, H, "park", "day", 1.12, 925, [585, 765, 1810, 1985], title_y=650, title_size=92,
                    sub="हर दिन नई कहानी!  •  New story every day!",
                    acts=["wave", "wave", "wave", "dance"])
    b.convert("RGB").save(os.path.join(OUT, "05_youtube_banner_2560x1440.png"))


def facebook_cover():
    W, H = 1640, 624
    b = group_scene(W, H, "garden", "day", 1.2, 612, [140, 340, 1300, 1500], title_y=230, title_size=92,
                    sub="हर दिन नई कहानी • A new story every day",
                    acts=["wave", "wave", "wave", "dance"])
    b.convert("RGB").save(os.path.join(OUT, "06_facebook_cover_1640x624.png"))


def meet_posts():
    locs = {"golu": "park", "mishti": "garden", "toto": "forest", "dadi": "village"}
    for n, info in CHARS.items():
        S = 1080
        base = bg_scene(S, S, locs[n], "day", seed=11)
        im = fit(glow(char_img(n, 3.4, "laughing", 0.5, "wave", 0.25), 16), 900, 700)
        paste(base, im, S / 2, S - 115)
        dr = ImageDraw.Draw(base)
        card(dr, (60, 40, S - 60, 230), info["col"], outline="#FFFFFF", w=8)
        text(dr, (S / 2, 115), f"Meet {info['name']}!", 92, fill="#FFFFFF", sw=8)
        text(dr, (S / 2, 192), f"{info['hi']} • {info['tag']}", 38, fill="#FFFFFF", stroke=info["col"], sw=0)
        card(dr, (S / 2 - 330, S - 125, S / 2 + 330, S - 35), "#FFFFFF", outline=info["col"], r=45)
        text(dr, (S / 2, S - 80), f"“{info['line']}”", 44, fill=info["col"], stroke="#FFFFFF", sw=0)
        base.convert("RGB").save(os.path.join(OUT, f"07_post_meet_{n}_1080.png"))


def poster():
    W, H = 1080, 1350            # Instagram/Facebook portrait post
    b = group_scene(W, H, "playground", "evening", 1.45, 1270, [180, 420, 680, 920], title_y=230,
                    title_size=118, sub="गोलू और दोस्त", props=[("balloon", 1080, 230), ("star", 200, 210)])
    dr = ImageDraw.Draw(b)
    card(dr, (W / 2 - 360, 470, W / 2 + 360, 580), "#FF0000", outline="#FFFFFF", r=55, w=8)
    text(dr, (W / 2, 525), "SUBSCRIBE • New story daily", 46, fill="#FFFFFF", sw=0)
    b.convert("RGB").save(os.path.join(OUT, "08_promo_poster_1080x1350.png"))







# ======================================================= whole village
VILLAGE = [
    ("golu", "Golu", "गोलू", "Brave, curious boy"), ("mishti", "Mishti", "मिष्टी", "Clever cousin"),
    ("toto", "Toto", "टोटो", "Funny little brother"), ("dadi", "Dadi", "दादी", "Loving grandma"),
    ("papa", "Papa", "पापा", "Jokes & big heart"), ("mummy", "Mummy", "मम्मी", "Caring, amazing cook"),
    ("moti", "Moti", "मोती", "Golu's pet dog"),
    ("chintu", "Chintu", "चिंटू", "Smart, easily scared"), ("pinky", "Pinky", "पिंकी", "Fast & fearless"),
    ("bablu", "Bablu", "बबलू", "Always hungry, funny"), ("masterji", "Masterji", "मास्टरजी", "School teacher"),
    ("lala", "Lala Uncle", "लाला अंकल", "Village shopkeeper"), ("kisan", "Kisan Chacha", "किसान चाचा", "Wise farmer"),
    ("doctor", "Doctor Didi", "डॉक्टर दीदी", "Village doctor"),
]


def village_cast_sheet():
    W, H = 2800, 1700
    s, c = surface(W, H)
    c.set_source_rgb(0.985, 0.98, 0.96); c.paint()
    for i, (n, *_r) in enumerate(VILLAGE):
        x = 200 + (i % 7) * 400
        y = 760 + (i // 7) * 720
        draw_character(c, n, x, y, 1.35 if n != "moti" else 1.6, 1,
                       {"t": 0.3 + i, "emotion": "laughing" if i % 3 == 0 else "happy", "talk": 0.3 if i % 2 else 0})
    base = to_pil(s)
    dr = ImageDraw.Draw(base)
    text(dr, (W / 2, 80), "Welcome to Khushipur!", 96, fill="#1F1F33", stroke="#FFD23F", sw=0)
    text(dr, (W / 2, 165), "खुशीपुर में आपका स्वागत है  •  Golu & Friends", 46, fill="#1F1F33", stroke="#FFFFFF", sw=0, medium=True)
    for i, (n, en, hi, role) in enumerate(VILLAGE):
        x = 200 + (i % 7) * 400
        y = 760 + (i // 7) * 720
        text(dr, (x, y + 50), en, 46, fill="#1F1F33", stroke="#FFFFFF", sw=0)
        text(dr, (x, y + 102), hi, 36, fill="#1F1F33", stroke="#FFFFFF", sw=0, medium=True)
        text(dr, (x, y + 148), role, 28, fill="#555566", stroke="#FFFFFF", sw=0, medium=True)
    base.convert("RGB").save(os.path.join(OUT, "09_village_cast_all_characters.png"))


def village_map():
    """Panorama of the whole village with every place labelled."""
    import random
    from factory.scenes import sky, hills, ground, house, round_tree, ellipse as e_
    from factory.characters import fill_stroke as fs, rrect as rr, OUT as INK_
    W, H = 3200, 1500
    sc = W / 1280
    s, c = surface(W, H)
    c.save(); c.scale(sc, sc)                       # world units: 1280 x 600
    sky(c, "day", 0, 300)
    hills(c, "day", random.Random(3), 230, "#A6DE86", 40)
    ground(c, "day", "#7CCB5B", 260)
    c.move_to(150, 340); c.curve_to(300, 420, 500, 380, 640, 380); c.curve_to(800, 380, 950, 360, 1120, 330)
    c.set_source_rgb(*rgb("#D9B77A")); c.set_line_width(18); c.stroke()      # path
    e_(c, 170, 480, 150, 34); fs(c, rgb("#56B8F0"), lw=2.5)                     # pond
    house(c, 150, 330, 0.6, "day", wall="#FFD8A8", roof="#E15A4F")          # Golu's home
    house(c, 400, 315, 0.55, "day", wall="#FFF3C4", roof="#4D96FF")         # school
    rr(c, 395, 200, 10, 40, 2); fs(c, rgb("#8B5A2B"), lw=2)
    c.move_to(405, 202); c.line_to(440, 210); c.line_to(405, 220); c.close_path(); fs(c, rgb("#FF8C42"), lw=2)
    e_(c, 640, 360, 110, 16); fs(c, rgb("#F3E7C8"), lw=2.5)                   # banyan square
    rr(c, 620, 250, 40, 110, 10); fs(c, rgb("#8B5A2B"), lw=2.5)
    for dx, dy, r in ((-80, -10, 45), (-30, -40, 55), (40, -42, 55), (95, -10, 45), (0, 0, 50)):
        e_(c, 640 + dx, 240 + dy, r, r * 0.8); fs(c, rgb("#3FA34D"), lw=2.5)
    rr(c, 760, 330, 60, 34, 4); fs(c, rgb("#C8925A"), lw=2.5)                 # well
    e_(c, 790, 330, 30, 7); fs(c, rgb("#5E6B78"), lw=2)
    rr(c, 860, 250, 150, 90, 4); fs(c, rgb("#F2C38B"), lw=2.5)                # shop
    for i in range(6):
        c.rectangle(855 + i * 27, 250, 27, 22); c.set_source_rgb(*rgb("#E8443A" if i % 2 else "#FFFFFF")); c.fill()
    c.rectangle(855, 250, 162, 22); c.set_source_rgb(*INK_); c.set_line_width(2); c.stroke()
    house(c, 1120, 315, 0.5, "day", wall="#FFFFFF", roof="#9AA5B1")         # clinic
    c.rectangle(1112, 200, 16, 44); c.rectangle(1098, 214, 44, 16); c.set_source_rgb(*rgb("#E8443A")); c.fill()
    for k in range(6):                                                       # farm
        y = 440 + k * 24
        c.move_to(900, y); c.line_to(1280, y - 10); c.set_source_rgb(*INK_); c.set_line_width(1.6); c.stroke()
        for x in range(910, 1280, 40):
            c.move_to(x, y - 2); c.line_to(x - 4, y - 12); c.move_to(x, y - 2); c.line_to(x + 4, y - 12)
            c.set_source_rgb(*rgb("#3E9E4A")); c.set_line_width(2); c.stroke()
    for x, y, k in ((40, 300, 0.6), (285, 290, 0.45), (530, 300, 0.42), (1020, 300, 0.45), (1250, 300, 0.6)):
        round_tree(c, x, y, k, "day", fruit="#FFB020", rnd=random.Random(x))
    c.restore()
    if STYLE["mono"]:
        to_lineart(s)
    spots = [("golu", 235, 420), ("mummy", 95, 410), ("toto", 280, 425), ("masterji", 470, 395),
             ("mishti", 560, 440), ("dadi", 700, 440), ("chintu", 610, 500), ("lala", 940, 400),
             ("doctor", 1185, 395), ("kisan", 1110, 560), ("pinky", 860, 560), ("bablu", 760, 510),
             ("papa", 340, 520), ("moti", 410, 540)]
    for n, x, y in spots:
        draw_character(c, n, x * sc, y * sc, 0.95, 1 if x < 640 else -1,
                       {"t": 0.2 + x, "emotion": "happy", "action": "wave" if n in ("golu", "pinky") else "idle",
                        "action_t": 0.3})
    base = to_pil(s)
    dr = ImageDraw.Draw(base)
    labels = [("Golu's Home", "गोलू का घर", 150, 175), ("School", "स्कूल", 405, 160),
              ("Banyan Square & Well", "बरगद चौक और कुआँ", 700, 150), ("Lala Store", "लाला की दुकान", 935, 215),
              ("Clinic", "दवाखाना", 1120, 165), ("Pond", "तालाब", 170, 548), ("Farm", "खेत", 1190, 430)]
    for en, hi, x, y in labels:
        X, Y = x * sc, y * sc
        tw = max(dr.textlength(en, font=font(40)), dr.textlength(hi, font=font(30, True))) + 50
        card(dr, (X - tw / 2, Y - 50, X + tw / 2, Y + 50), "#FFFFFF", outline="#1F1F33", r=26, w=4)
        text(dr, (X, Y - 16), en, 40, fill="#1F1F33", sw=0)
        text(dr, (X, Y + 26), hi, 30, fill="#555566", sw=0, medium=True)
    card(dr, (W / 2 - 560, 20, W / 2 + 560, 190), "#FFD23F", outline="#1F1F33", r=40, w=6)
    text(dr, (W / 2, 72), "Khushipur Village Map", 70, fill="#1F1F33", sw=0)
    text(dr, (W / 2, 150), "खुशीपुर गाँव  •  Golu & Friends", 40, fill="#1F1F33", sw=0, medium=True)
    base.convert("RGB").save(os.path.join(OUT, "10_khushipur_village_map.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    for f in (single_pngs, model_sheet, expression_sheets, pose_sheet, profile_picture,
              youtube_banner, facebook_cover, meet_posts, poster, village_cast_sheet, village_map):
        if only and f.__name__ not in only:
            continue
        f()
        print("made", f.__name__)
    print("All images in", OUT)
