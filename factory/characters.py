"""
The cast of "Golu & Friends" - drawn 100% with code (cairo), so every
episode shows exactly the same characters. No AI image tool, no cost.

Each character is drawn with feet at (0, 0), facing right, roughly
200-260 px tall at scale 1.0.  The renderer translates / scales / mirrors.

state = {
  "t": seconds,             # global time (for idle motion)
  "talk": 0..1,             # mouth openness (from voice loudness)
  "blink": bool,
  "emotion": "happy|sad|surprised|scared|angry|laughing|thinking|neutral",
  "action": "idle|walk|jump|wave|dance|shake|nod|point|sleep",
  "action_t": seconds since action started,
  "look": -1..1             # pupils left/right
}
"""
import math

OUT = (0.13, 0.13, 0.2)          # common dark outline colour
LW = 4.0                          # outline width


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


STYLE = {"mono": True, "name": "lineart"}          # True = black line-art on white paper
PAPER = (0.985, 0.98, 0.96)
INK = (0.1, 0.1, 0.12)


NIGHT_PAPER = (0.11, 0.13, 0.22)
NIGHT_INK = (0.93, 0.91, 0.87)


def ink_col():
    return NIGHT_INK if STYLE.get("night") else INK


def paper_col():
    return NIGHT_PAPER if STYLE.get("night") else PAPER


def line_col():
    return ink_col() if STYLE["mono"] else OUT


def fill_stroke(ctx, fill, stroke=OUT, lw=LW):
    if STYLE["mono"]:
        fill, stroke, lw = paper_col(), ink_col(), min(lw, 3.4)
    ctx.set_source_rgb(*fill)
    ctx.fill_preserve()
    ctx.set_source_rgb(*stroke)
    ctx.set_line_width(lw)
    ctx.stroke()


def ellipse(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


# ----------------------------------------------------------------- face
def draw_eye(ctx, x, y, r, emotion, blink, look, scale_y=1.0):
    if blink or emotion == "sleep":
        ctx.move_to(x - r, y)
        ctx.curve_to(x - r / 2, y + r * 0.5, x + r / 2, y + r * 0.5, x + r, y)
        ctx.set_source_rgb(*line_col())
        ctx.set_line_width(3.2)
        ctx.stroke()
        return
    if emotion == "laughing":
        ctx.move_to(x - r, y + r * 0.3)
        ctx.curve_to(x - r / 2, y - r * 0.8, x + r / 2, y - r * 0.8, x + r, y + r * 0.3)
        ctx.set_source_rgb(*line_col())
        ctx.set_line_width(3.6)
        ctx.stroke()
        return
    big = 1.25 if emotion in ("surprised", "scared") else 1.0
    ellipse(ctx, x, y, r * 0.85 * big, r * 1.05 * big * scale_y)
    fill_stroke(ctx, (1, 1, 1), lw=2.6)
    pr = r * (0.38 if emotion == "scared" else 0.55)
    px = x + look * r * 0.3
    py = y + r * 0.12
    ellipse(ctx, px, py, pr, pr * 1.1)
    ctx.set_source_rgb(*(ink_col() if STYLE["mono"] else (0.08, 0.08, 0.12)))
    ctx.fill()
    ellipse(ctx, px + pr * 0.35, py - pr * 0.4, pr * 0.35, pr * 0.35)
    ctx.set_source_rgb(*(paper_col() if STYLE["mono"] else (1, 1, 1)))
    ctx.fill()


def draw_brows(ctx, eyes, r, emotion):
    tilt = {"sad": 0.35, "angry": -0.45, "surprised": 0.0, "scared": 0.3,
            "thinking": -0.15}.get(emotion)
    if tilt is None:
        return
    lift = -r * (1.9 if emotion in ("surprised", "scared") else 1.45)
    ctx.set_source_rgb(*line_col())
    ctx.set_line_width(3.4)
    ctx.set_line_cap(1)
    for i, (x, y) in enumerate(eyes):
        side = -1 if i == 0 else 1
        inner = -side * tilt * r * 0.6
        ctx.move_to(x - r * 0.8, y + lift + (inner if side == 1 else -inner))
        ctx.line_to(x + r * 0.8, y + lift + (-inner if side == 1 else inner))
        ctx.stroke()


def draw_mouth(ctx, x, y, w, emotion, talk, inner=(0.55, 0.12, 0.15)):
    ctx.set_line_cap(1)
    open_h = talk * w * 0.75
    if emotion == "laughing":
        open_h = max(open_h, w * 0.5)
    if emotion in ("surprised", "scared") and talk < 0.2:
        ellipse(ctx, x, y + w * 0.1, w * 0.22, w * 0.28)
        fill_stroke(ctx, inner, lw=3)
        return
    if open_h > 2.5:
        sad = emotion in ("sad", "scared")
        ctx.move_to(x - w / 2, y)
        if sad:
            ctx.curve_to(x - w / 4, y - open_h * 0.4, x + w / 4, y - open_h * 0.4, x + w / 2, y)
        else:
            ctx.curve_to(x - w / 4, y + w * 0.05, x + w / 4, y + w * 0.05, x + w / 2, y)
        ctx.curve_to(x + w / 3, y + open_h * 1.3, x - w / 3, y + open_h * 1.3, x - w / 2, y)
        ctx.close_path()
        fill_stroke(ctx, inner, lw=3)
        if open_h > w * 0.25 and not STYLE["mono"]:    # little tongue
            ellipse(ctx, x, y + open_h * 0.85, w * 0.18, open_h * 0.25)
            ctx.set_source_rgb(0.95, 0.45, 0.5)
            ctx.fill()
        return
    ctx.set_source_rgb(*line_col())
    ctx.set_line_width(3.4)
    if emotion in ("sad",):
        ctx.move_to(x - w / 2.5, y + w * 0.12)
        ctx.curve_to(x - w / 6, y - w * 0.12, x + w / 6, y - w * 0.12, x + w / 2.5, y + w * 0.12)
    elif emotion in ("angry", "thinking", "neutral"):
        ctx.move_to(x - w / 3, y + 2)
        ctx.line_to(x + w / 3, y + (-3 if emotion == "thinking" else 2))
    else:
        ctx.move_to(x - w / 2, y - w * 0.05)
        ctx.curve_to(x - w / 4, y + w * 0.3, x + w / 4, y + w * 0.3, x + w / 2, y - w * 0.05)
    ctx.stroke()


def face(ctx, eyes, eye_r, mouth, mouth_w, st, cheeks=None, cheek_col=(1, 0.6, 0.65)):
    emo = st.get("emotion", "happy")
    if st.get("action") == "sleep":
        emo = "sleep"
    for (x, y) in eyes:
        draw_eye(ctx, x, y, eye_r, emo, st.get("blink", False), st.get("look", 0.0))
    draw_brows(ctx, eyes, eye_r, emo)
    if cheeks and not STYLE["mono"]:
        for (x, y) in cheeks:
            ellipse(ctx, x, y, eye_r * 0.8, eye_r * 0.5)
            ctx.set_source_rgba(*cheek_col, 0.55)
            ctx.fill()
    draw_mouth(ctx, mouth[0], mouth[1], mouth_w, emo, st.get("talk", 0.0))


# --------------------------------------------------------------- motion
def body_motion(st):
    """Return (dy, squash, rot, arm) for the current action."""
    t = st.get("t", 0.0)
    a = st.get("action", "idle")
    at = st.get("action_t", 0.0)
    talk = st.get("talk", 0.0)
    dy = math.sin(t * 2.2) * 2.0 - talk * 3
    squash = 1.0 + math.sin(t * 2.2) * 0.012
    rot = 0.0
    arm = 0.0
    if a == "walk":
        ph = t * 9
        dy = -abs(math.sin(ph)) * 10
        rot = math.sin(ph) * 0.04
    elif a == "jump":
        p = (at % 1.1) / 1.1
        if p < 0.15:
            squash = 1 - 0.12 * (p / 0.15)
        elif p < 0.85:
            q = (p - 0.15) / 0.7
            dy = -math.sin(q * math.pi) * 70
            squash = 1.06
        else:
            squash = 1 - 0.1 * math.sin((p - 0.85) / 0.15 * math.pi)
        arm = 1.0
    elif a == "wave":
        arm = 0.7 + 0.3 * math.sin(at * 10)
    elif a == "dance":
        dy = -abs(math.sin(t * 6)) * 14
        rot = math.sin(t * 6) * 0.12
        arm = 0.5 + 0.5 * math.sin(t * 12)
    elif a == "shake":
        rot = math.sin(t * 40) * 0.03
        squash = 0.97
    elif a == "nod":
        rot = math.sin(at * 8) * 0.05
    elif a == "point":
        arm = 0.85
    elif a == "sleep":
        dy = math.sin(t * 1.2) * 3
        rot = 0.08
    if st.get("emotion") == "laughing":
        dy += -abs(math.sin(t * 14)) * 5
    return dy, squash, rot, arm


# =============================================================== GOLU
def draw_golu(ctx, st):
    """Golu - a cheerful baby elephant with a red cap. Curious & brave."""
    blue, dblue = rgb("#8CC8EC"), rgb("#5FA6D6")
    dy, sq, rot, arm = body_motion(st)
    ctx.save()
    ctx.translate(0, dy)
    ctx.rotate(rot)
    ctx.scale(1 / sq ** 0.5, sq)
    walk = st.get("action") == "walk"
    leg = math.sin(st.get("t", 0) * 9) * 8 if walk else 0
    # back legs
    for lx, off in ((-40, -leg), (20, leg)):
        rrect(ctx, lx + off * 0.3, -55, 34, 55, 14)
        fill_stroke(ctx, dblue)
    # tail
    ctx.move_to(-70, -85)
    ctx.curve_to(-95, -80, -95, -60, -88, -55)
    ctx.set_source_rgb(*line_col()); ctx.set_line_width(4); ctx.stroke()
    # body
    ellipse(ctx, -5, -88, 72, 60)
    fill_stroke(ctx, blue)
    ellipse(ctx, 10, -80, 40, 35)          # belly
    ctx.set_source_rgb(*rgb("#B5DDF5")); ctx.fill()
    # front legs
    for lx, off in ((-25, leg), (35, -leg)):
        rrect(ctx, lx + off * 0.3, -50, 34, 50, 14)
        fill_stroke(ctx, blue)
        ellipse(ctx, lx + 17 + off * 0.3, -4, 13, 5)
        ctx.set_source_rgb(*rgb("#E8F4FB")); ctx.fill()
    # back ear
    ellipse(ctx, -30, -178, 44, 52, -0.2)
    fill_stroke(ctx, dblue)
    ellipse(ctx, -30, -178, 28, 36, -0.2)
    ctx.set_source_rgb(*rgb("#F4A7B9")); ctx.fill()
    # far ear peeking behind head
    ellipse(ctx, 58, -200, 22, 28, 0.5)
    fill_stroke(ctx, dblue)
    # head
    ellipse(ctx, 18, -178, 58, 54)
    fill_stroke(ctx, blue)
    # trunk (raises when arm > 0)
    ctx.save()
    ctx.translate(62, -162)
    ctx.rotate(-arm * 1.1)
    ctx.move_to(-6, -14)
    ctx.curve_to(24, -10, 34, 20, 30, 44)
    ctx.curve_to(28, 54, 44, 58, 48, 48)
    ctx.curve_to(52, 62, 22, 70, 14, 50)
    ctx.curve_to(10, 30, 4, 14, -10, 14)
    ctx.close_path()
    fill_stroke(ctx, blue)
    ctx.restore()
    face(ctx, eyes=[(22, -192), (52, -194)], eye_r=11,
         mouth=(40, -150), mouth_w=24, st=st, cheeks=[(8, -160), (66, -166)])
    # red cap (signature)
    ctx.move_to(-28, -212)
    ctx.curve_to(-20, -262, 62, -262, 70, -214)
    ctx.close_path()
    fill_stroke(ctx, rgb("#E8443A"))
    ctx.move_to(50, -218)
    ctx.curve_to(80, -226, 104, -216, 106, -206)
    ctx.curve_to(90, -204, 70, -206, 52, -208)
    ctx.close_path()
    fill_stroke(ctx, rgb("#C9302C"))
    ellipse(ctx, 20, -252, 8, 7)
    fill_stroke(ctx, rgb("#FFD23F"), lw=2.5)
    ctx.restore()


# ============================================================= MISHTI
def draw_mishti(ctx, st):
    """Mishti - a clever little bunny in a purple dress with a yellow bow."""
    white, pink = rgb("#FFF6F8"), rgb("#F7A8C0")
    purple = rgb("#9B6BD3")
    dy, sq, rot, arm = body_motion(st)
    t = st.get("t", 0)
    ctx.save()
    ctx.translate(0, dy)
    ctx.rotate(rot)
    ctx.scale(1 / sq ** 0.5, sq)
    walk = st.get("action") == "walk"
    leg = math.sin(t * 9) * 7 if walk else 0
    # feet
    for fx, off in ((-18, leg), (16, -leg)):
        ellipse(ctx, fx + off, -9, 18, 10)
        fill_stroke(ctx, white)
    # back arm
    ctx.save(); ctx.translate(-26, -88); ctx.rotate(0.3)
    ellipse(ctx, 0, 22, 9, 22); fill_stroke(ctx, white); ctx.restore()
    # dress / body
    ctx.move_to(-22, -110)
    ctx.curve_to(-40, -70, -50, -30, -46, -18)
    ctx.curve_to(-20, -10, 20, -10, 46, -18)
    ctx.curve_to(50, -30, 40, -70, 22, -110)
    ctx.close_path()
    fill_stroke(ctx, purple)
    for i in range(3):     # dots on dress
        ellipse(ctx, -18 + i * 18, -45 + (i % 2) * 14, 4, 4)
        ctx.set_source_rgb(1, 0.9, 0.5); ctx.fill()
    # tail
    ellipse(ctx, -46, -48, 12, 12)
    fill_stroke(ctx, white)
    # ears (wiggle)
    wig = math.sin(t * 3) * 0.06
    for ex, rr in ((-14, -0.18 + wig), (16, 0.15 - wig)):
        ctx.save(); ctx.translate(ex, -175); ctx.rotate(rr)
        ellipse(ctx, 0, -52, 15, 52); fill_stroke(ctx, white)
        ellipse(ctx, 0, -50, 8, 40); ctx.set_source_rgb(*pink); ctx.fill()
        ctx.restore()
    # head
    ellipse(ctx, 2, -152, 46, 42)
    fill_stroke(ctx, white)
    # bow
    ctx.save(); ctx.translate(22, -196)
    for s in (-1, 1):
        ctx.move_to(0, 0); ctx.line_to(s * 20, -12); ctx.line_to(s * 20, 12); ctx.close_path()
        fill_stroke(ctx, rgb("#FFC93C"), lw=3)
    ellipse(ctx, 0, 0, 6, 6); fill_stroke(ctx, rgb("#FFB000"), lw=2.5)
    ctx.restore()
    face(ctx, eyes=[(-6, -158), (22, -158)], eye_r=10,
         mouth=(10, -128), mouth_w=18, st=st, cheeks=[(-18, -138), (36, -138)])
    # nose + whiskers
    ellipse(ctx, 10, -140, 5, 4); ctx.set_source_rgb(*pink); ctx.fill()
    ctx.set_source_rgb(*line_col()); ctx.set_line_width(1.6)
    for s in (-1, 1):
        ctx.move_to(10 + s * 10, -138); ctx.line_to(10 + s * 30, -142); ctx.stroke()
        ctx.move_to(10 + s * 10, -135); ctx.line_to(10 + s * 30, -132); ctx.stroke()
    # front arm (waves)
    ctx.save(); ctx.translate(24, -98); ctx.rotate(-0.2 - arm * 2.4)
    ellipse(ctx, 0, 22, 9, 22); fill_stroke(ctx, white); ctx.restore()
    ctx.restore()


# =============================================================== TOTO
def draw_toto(ctx, st):
    """Toto - a funny, chatty green parrot. Repeats words twice!"""
    green, dgreen = rgb("#4CC36B"), rgb("#2E9E4F")
    yellow, red, blue = rgb("#FFE066"), rgb("#F25C3B"), rgb("#3D8BFD")
    dy, sq, rot, arm = body_motion(st)
    t = st.get("t", 0)
    talk = st.get("talk", 0)
    hop = -abs(math.sin(t * 5)) * 6 if talk > 0.1 else 0
    ctx.save()
    ctx.translate(0, dy + hop)
    ctx.rotate(rot)
    ctx.scale(1 / sq ** 0.5, sq)
    # legs
    ctx.set_source_rgb(*rgb("#E89B3C")); ctx.set_line_width(5); ctx.set_line_cap(1)
    for lx in (-10, 10):
        ctx.move_to(lx, -30); ctx.line_to(lx, -4); ctx.stroke()
        ctx.move_to(lx - 8, -2); ctx.line_to(lx + 10, -2); ctx.stroke()
    # tail feathers
    for i, c in enumerate((blue, red, dgreen)):
        ctx.save(); ctx.translate(-28, -50); ctx.rotate(0.5 + i * 0.25)
        ellipse(ctx, -34, 0, 38, 9); fill_stroke(ctx, c, lw=3); ctx.restore()
    # body
    ctx.move_to(0, -150)
    ctx.curve_to(52, -150, 52, -40, 0, -30)
    ctx.curve_to(-52, -40, -44, -150, 0, -150)
    ctx.close_path()
    fill_stroke(ctx, green)
    ellipse(ctx, 10, -72, 24, 36)
    ctx.set_source_rgb(*yellow); ctx.fill()
    # wing (flaps with arm / talk)
    flap = arm * 1.2 + (math.sin(t * 20) * 0.3 if talk > 0.4 else 0)
    ctx.save(); ctx.translate(-14, -110); ctx.rotate(-0.2 - flap)
    ctx.move_to(0, 0); ctx.curve_to(-30, 20, -26, 70, 4, 74)
    ctx.curve_to(16, 50, 14, 20, 0, 0); ctx.close_path()
    fill_stroke(ctx, dgreen)
    ellipse(ctx, -2, 62, 10, 12); ctx.set_source_rgb(*blue); ctx.fill()
    ctx.restore()
    # head tuft
    for i in range(3):
        ctx.save(); ctx.translate(-4 + i * 7, -176); ctx.rotate(-0.5 + i * 0.35)
        ellipse(ctx, 0, -14, 6, 16); fill_stroke(ctx, red, lw=2.5); ctx.restore()
    # head
    ellipse(ctx, 6, -150, 38, 34)
    fill_stroke(ctx, green)
    face(ctx, eyes=[(0, -160), (26, -162)], eye_r=10,
         mouth=(36, -132), mouth_w=0.01, st={**st, "talk": 0}, cheeks=[(-10, -140)])
    # beak (opens with talk)
    op = talk * 16
    ctx.move_to(34, -150); ctx.curve_to(66, -150, 72, -132, 58, -120 - op * 0.2)
    ctx.curve_to(52, -130, 44, -136, 34, -136); ctx.close_path()
    fill_stroke(ctx, red, lw=3)
    ctx.move_to(36, -134 + op * 0.3); ctx.curve_to(50, -132 + op, 56, -126 + op, 50, -120 + op)
    ctx.curve_to(44, -124 + op, 38, -128 + op, 36, -134 + op * 0.3); ctx.close_path()
    fill_stroke(ctx, rgb("#C9412B"), lw=3)
    ctx.restore()


# =============================================================== DADI
def draw_dadi(ctx, st):
    """Dadi Kachhua - wise grandma turtle with glasses, shawl & a stick."""
    skin, dskin = rgb("#9BD18B"), rgb("#6FB25E")
    shell, shell2 = rgb("#B7773A"), rgb("#8A5427")
    dy, sq, rot, arm = body_motion(st)
    dy *= 0.6
    ctx.save()
    ctx.translate(0, dy)
    ctx.rotate(rot * 0.6)
    ctx.scale(1 / sq ** 0.5, sq)
    walk = st.get("action") == "walk"
    leg = math.sin(st.get("t", 0) * 6) * 6 if walk else 0
    # stick
    ctx.save(); ctx.translate(48, -90); ctx.rotate(0.08 - arm * 0.6)
    rrect(ctx, -5, -30, 10, 120, 5); fill_stroke(ctx, rgb("#A0522D"), lw=3)
    ctx.move_to(-5, -30); ctx.curve_to(-5, -55, 25, -55, 24, -32)
    ctx.set_source_rgb(*line_col()); ctx.set_line_width(12); ctx.stroke()
    ctx.move_to(-5, -30); ctx.curve_to(-5, -55, 25, -55, 24, -32)
    ctx.set_source_rgb(*rgb("#A0522D")); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
    # legs
    for lx, off in ((-30, leg), (10, -leg)):
        rrect(ctx, lx + off, -40, 30, 40, 12); fill_stroke(ctx, dskin)
    # shell (back)
    ctx.move_to(-70, -40)
    ctx.curve_to(-90, -110, -40, -165, 0, -150)
    ctx.curve_to(10, -110, 6, -60, -10, -40)
    ctx.close_path()
    fill_stroke(ctx, shell)
    for (sx, sy) in ((-45, -110), (-55, -70), (-25, -75)):
        ellipse(ctx, sx, sy, 13, 15); fill_stroke(ctx, shell2, lw=2.5)
    # body front (plastron)
    ellipse(ctx, 6, -86, 36, 50); fill_stroke(ctx, rgb("#F3E3A3"))
    # shawl
    ctx.move_to(-28, -130); ctx.curve_to(0, -100, 30, -100, 42, -130)
    ctx.line_to(36, -110); ctx.curve_to(20, -84, -10, -84, -30, -110); ctx.close_path()
    fill_stroke(ctx, rgb("#F08A24"), lw=3)
    # arm
    ctx.save(); ctx.translate(30, -110); ctx.rotate(-0.6 - arm * 0.6)
    ellipse(ctx, 0, 20, 10, 24); fill_stroke(ctx, skin); ctx.restore()
    # head
    ellipse(ctx, 18, -168, 40, 36); fill_stroke(ctx, skin)
    face(ctx, eyes=[(10, -176), (38, -176)], eye_r=9,
         mouth=(28, -148), mouth_w=20, st=st, cheeks=[(0, -158), (52, -158)])
    # glasses
    ctx.set_source_rgb(*rgb("#5B3A1A")); ctx.set_line_width(3)
    for gx in (10, 38):
        ellipse(ctx, gx, -175, 14, 13); ctx.stroke()
    ctx.move_to(24, -176); ctx.line_to(24, -176); ctx.stroke()
    # little wrinkles = wise
    ctx.set_line_width(2)
    ctx.move_to(14, -200); ctx.curve_to(20, -203, 28, -203, 34, -200); ctx.stroke()
    ctx.restore()


CAST_ANIMALS = {
    "golu": {"draw": draw_golu, "height": 265, "scale": 1.0},
    "mishti": {"draw": draw_mishti, "height": 245, "scale": 1.0},
    "toto": {"draw": draw_toto, "height": 200, "scale": 1.0},
    "dadi": {"draw": draw_dadi, "height": 215, "scale": 1.05},
}

from .humans import CAST_HUMANS   # noqa: E402
from .lineart import CAST_LINE     # noqa: E402
CAST = dict(CAST_LINE)              # line-art stick figures are the default


def set_style(style):
    """'lineart' (black & white stick figures), 'color' (colour kids) or 'animals'."""
    CAST.clear()
    CAST.update({"lineart": CAST_LINE, "color": CAST_HUMANS, "animals": CAST_ANIMALS}.get(style, CAST_LINE))
    STYLE["mono"] = style == "lineart"
    STYLE["name"] = style


def draw_character(ctx, name, x, y, scale, facing, st):
    c = CAST[name]
    ctx.save()
    ctx.translate(x, y)
    # soft shadow (a simple ground line in line-art style)
    if STYLE["mono"]:
        ctx.move_to(-45 * scale, 2); ctx.line_to(45 * scale, 2)
        ctx.set_source_rgba(*ink_col(), 0.5); ctx.set_line_width(2); ctx.stroke()
    else:
        ellipse(ctx, 0, 0, 55 * scale, 10 * scale)
        ctx.set_source_rgba(0, 0, 0, 0.18)
        ctx.fill()
    s = scale * c["scale"]
    ctx.scale(s * facing, s)
    ctx.set_line_join(1)
    c["draw"](ctx, st)
    ctx.restore()
