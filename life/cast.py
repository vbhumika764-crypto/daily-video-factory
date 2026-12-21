"""
The cast: simple stick figures, but every character has its OWN colour
(and one small silhouette detail), so viewers recognise them instantly.

Feet are at (0, 0); y goes up as negative. facing = +1 (right) or -1 (left).
"""
import math

from .draw import hexrgb, tint, wobble_circle, stroke_on, fill_now, INK, draw_icon

CAST = {
    # name: colour, detail, role (used by the script writer)
    "leo":  {"color": "#2E6BE6", "detail": "tuft",     "role": "the main character - 'you', a normal young adult trying to improve"},
    "mia":  {"color": "#E8484F", "detail": "ponytail", "role": "Leo's friend - disciplined, calm, quietly successful"},
    "max":  {"color": "#16A35A", "detail": "cap",      "role": "Leo's buddy - fun, distracted, always on his phone, procrastinates"},
    "sage": {"color": "#8045D0", "detail": "glasses",  "role": "a wise older mentor with glasses and a beard - gives the big insight"},
    "rex":  {"color": "#EE8A1C", "detail": "tie",      "role": "the boss / the 'busy successful' person - stressed, workaholic"},
    "ivy":  {"color": "#E0479E", "detail": "bun",      "role": "Leo's sister - creative, honest, asks simple questions"},
    "kai":  {"color": "#0EA5A4", "detail": "curly",    "role": "Leo's curly-haired friend - a fellow overthinker and introvert, funny, honest about his own struggles"},
    "sam":  {"color": "#22252A", "detail": "classic",  "role": "a classic plain black stick figure with big expressive eyes - dramatic, funny reactions (panic, cringe, shock, overthinking spirals)"},
    "crowd": {"color": "#9AA0A6", "detail": None,      "role": "everyone else / society / other people"},
}

POSES = ["stand", "walk", "run", "think", "sad", "happy", "point", "shrug", "wave", "phone",
         "desk", "sleep", "tired", "celebrate", "facepalm", "sit", "read", "lift", "talk", "scared"]

HEAD_R = 46
LEG = 118
TORSO = 108
UPPER = 54
LOWER = 52


def _seg(ctx, x, y, a, l):
    """angle 0 = straight down, positive = forward (towards facing)."""
    return x + math.sin(a) * l, y + math.cos(a) * l


def _limb(ctx, x, y, a1, a2, l1, l2):
    ex, ey = _seg(ctx, x, y, a1, l1)
    hx, hy = _seg(ctx, ex, ey, a1 + a2, l2)
    ctx.move_to(x, y)
    ctx.line_to(ex, ey)
    ctx.line_to(hx, hy)
    return hx, hy


def pose_angles(pose, t):
    """Returns dict of joint angles + body offsets for a pose at time t."""
    s = math.sin
    P = dict(lean=0.0, lift=0.0, head_drop=0.0, head_tilt=0.0,
             fa=(0.3, 0.12), ba=(-0.3, -0.1), fl=(0.1, 0.0), bl=(-0.1, 0.0), mood="neutral",
             eyes="open", bob=1.0)
    if pose == "walk" or pose == "run":
        sp = 7.5 if pose == "walk" else 12
        k = 0.45 if pose == "walk" else 0.75
        w = s(t * sp)
        P.update(fl=(w * k, max(0, -w) * 0.6), bl=(-w * k, max(0, w) * 0.6),
                 fa=(-w * k * 0.8, 0.5 if pose == "run" else 0.2), ba=(w * k * 0.8, 0.5 if pose == "run" else 0.2),
                 lift=abs(s(t * sp)) * (6 if pose == "walk" else 12), lean=0.06 if pose == "walk" else 0.18,
                 mood="neutral" if pose == "walk" else "open", bob=0)
    elif pose == "think":
        P.update(fa=(0.75, 2.45), ba=(-0.15, 0.9), head_tilt=0.12 + 0.03 * s(t * 1.3), mood="flat")
    elif pose == "sad":
        P.update(fa=(0.04, 0.0), ba=(-0.04, 0.0), lean=0.12, head_drop=14, head_tilt=0.22, mood="sad",
                 fl=(0.06, 0), bl=(-0.06, 0))
    elif pose == "happy":
        P.update(fa=(2.5, 0.3), ba=(-2.5, -0.3), lift=abs(s(t * 5)) * 10, mood="smile", bob=0)
    elif pose == "celebrate":
        j = abs(s(t * 6))
        P.update(fa=(2.7 + 0.15 * s(t * 12), 0.2), ba=(-2.7, -0.2), lift=j * 34,
                 fl=(0.6 * j, -1.2 * j), bl=(0.35 * j, -1.0 * j), mood="open", bob=0)
    elif pose == "point":
        P.update(fa=(1.55 + 0.04 * s(t * 3), -0.05), mood="smile")
    elif pose == "talk":
        P.update(fa=(0.9 + 0.25 * s(t * 4), -0.6 + 0.2 * s(t * 5)), mood="talk")
    elif pose == "shrug":
        P.update(fa=(1.3, -2.1), ba=(-1.3, 2.1), head_tilt=0.15, mood="flat", lift=2 * s(t * 2))
    elif pose == "wave":
        P.update(fa=(2.6, 0.5 + 0.45 * s(t * 9)), mood="smile")
    elif pose == "phone":
        P.update(fa=(0.55, 1.75), ba=(-0.1, 1.7), head_drop=10, head_tilt=0.35, mood="flat", eyes="down")
    elif pose == "read":
        P.update(fa=(0.6, 1.6), ba=(0.5, 1.7), head_drop=6, head_tilt=0.25, mood="flat", eyes="down")
    elif pose == "tired":
        P.update(fa=(0.02, 0.0), ba=(-0.02, 0.0), lean=0.22, head_drop=20, head_tilt=0.3,
                 mood="sad", eyes="half", fl=(0.12, 0), bl=(-0.12, 0))
    elif pose == "facepalm":
        P.update(fa=(0.95, 2.3), lean=0.08, head_drop=6, head_tilt=0.25, mood="sad", eyes="closed")
    elif pose == "scared":
        P.update(fa=(1.0, -2.0), ba=(-1.0, 2.0), lean=-0.12, mood="o", lift=3 * abs(s(t * 25)))
    elif pose == "lift":
        u = (s(t * 3) + 1) / 2
        P.update(fa=(2.0 + u * 0.9, 0.2), ba=(-(2.0 + u * 0.9), -0.2), mood="flat",
                 fl=(0.25, 0), bl=(-0.25, 0))
    elif pose == "desk" or pose == "sit":
        P.update(fl=(1.55, -1.55), bl=(1.45, -1.45), fa=(1.2, 0.3 + 0.08 * s(t * 14)),
                 ba=(1.1, 0.35 + 0.08 * s(t * 13 + 1)), mood="flat", eyes="down" if pose == "desk" else "open")
    return P


# outfits that match each role (everyone else stays a plain stick figure)
OUTFIT = {"kai": "hoodie",      # the curly introvert friend - comfy hoodie
          "sam": "tee",         # the classic stickman - plain T-shirt
          "sage": "cardigan",   # the wise mentor - long open cardigan with buttons
          "rex": "suit"}        # the boss - office jacket, white shirt and tie


def _body_path(ctx, L, sleeve, extra):
    """Clothing silhouette in torso space (neck at 0,0, hip at 0,L)."""
    bot = L - 6 + extra
    ctx.new_path()
    ctx.move_to(-9, 4)
    ctx.curve_to(-4, 11, 4, 11, 9, 4)
    ctx.line_to(24, 9)
    ctx.line_to(30 + sleeve * 0.15, 28 + sleeve)
    ctx.line_to(20, 33 + sleeve)
    ctx.curve_to(20, 60, 21, bot - 24, 22, bot)
    ctx.curve_to(8, bot + 4, -8, bot + 4, -22, bot)
    ctx.curve_to(-21, bot - 24, -20, 60, -20, 33 + sleeve)
    ctx.line_to(-30 - sleeve * 0.15, 28 + sleeve)
    ctx.line_to(-24, 9)
    ctx.close_path()


def _shirt(ctx, nx, ny, hip_y, col, lw, kind="tee"):
    """Draw the role outfit over the stick torso: light fill in the character's colour, thin outline."""
    L = math.hypot(nx, hip_y - ny)
    ang = math.atan2(-nx, hip_y - ny)              # rotate so the torso points straight down
    ow = max(3.0, lw * 0.55)
    fill = tint(col, 0.5)
    sleeve, extra = {"tee": (4, 0), "hoodie": (14, 4), "cardigan": (12, 16), "suit": (12, 4)}.get(kind, (4, 0))
    ctx.save()
    ctx.translate(nx, ny)
    ctx.rotate(ang)
    if kind == "hoodie":                               # hood resting behind the neck
        ctx.move_to(-20, 8); ctx.curve_to(-22, -8, 22, -8, 20, 8); ctx.close_path()
        fill_now(ctx, fill)
        ctx.move_to(-20, 8); ctx.curve_to(-22, -8, 22, -8, 20, 8)
        stroke_on(ctx, 1, col, ow)
    _body_path(ctx, L, sleeve, extra)
    fill_now(ctx, (1, 1, 1) if kind == "suit" else fill)
    if kind == "suit":                                 # jacket panels over a white shirt
        bot = L - 2 + extra
        for sd in (-1, 1):
            ctx.move_to(sd * 9, 4); ctx.line_to(sd * 24, 9); ctx.line_to(sd * (30 + sleeve * 0.15), 28 + sleeve)
            ctx.line_to(sd * 20, 33 + sleeve); ctx.curve_to(sd * 20, 60, sd * 21, bot - 24, sd * 22, bot - 4)
            ctx.line_to(sd * 4, bot); ctx.line_to(sd * 4, 46); ctx.line_to(sd * 9, 4); ctx.close_path()
            fill_now(ctx, col)
        for sd in (-1, 1):                             # lapels
            ctx.move_to(sd * 9, 4); ctx.line_to(sd * 15, 24); ctx.line_to(sd * 4, 46)
            stroke_on(ctx, 1, tint(col, 0.45), 3)
    _body_path(ctx, L, sleeve, extra)
    stroke_on(ctx, 1, col, ow)
    bot = L - 6 + extra
    if kind == "hoodie":                               # drawstrings + front pocket
        for sd in (-6, 6):
            ctx.move_to(sd, 9); ctx.line_to(sd, 30)
            stroke_on(ctx, 1, col, 2.5)
        ctx.move_to(-14, bot - 30); ctx.line_to(14, bot - 30); ctx.line_to(17, bot - 8)
        ctx.move_to(-14, bot - 30); ctx.line_to(-17, bot - 8)
        stroke_on(ctx, 1, col, 3)
    elif kind == "cardigan":                           # open front + buttons over an inner shirt
        ctx.move_to(-9, 6); ctx.line_to(-3, bot + 2); ctx.line_to(3, bot + 2); ctx.line_to(9, 6); ctx.close_path()
        fill_now(ctx, (1, 1, 1))
        ctx.move_to(-9, 6); ctx.line_to(-3, bot + 2)
        ctx.move_to(9, 6); ctx.line_to(3, bot + 2)
        stroke_on(ctx, 1, col, 3)
        for by in (30, 52, 74):
            ctx.arc(-10, by * (bot / 100.0), 3.2, 0, 2 * math.pi)
            fill_now(ctx, col)
    ctx.restore()


def draw_person(ctx, name, x, y, scale=1.0, facing=1, pose="stand", t=0.0, appear=1.0, seed=0):
    """Draw a cast member. appear 0..1 pops them in."""
    info = CAST.get(name, CAST["crowd"])
    col = hexrgb(info["color"])
    if appear <= 0:
        return
    P = pose_angles(pose, t + seed * 0.7)
    pop = 1.0 if appear >= 1 else (1 + 2.70158 * (appear - 1) ** 3 + 1.70158 * (appear - 1) ** 2)
    bob = math.sin(t * 2.2 + seed) * 2.0 * P["bob"]

    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale * facing * pop, scale * pop)
    sitting = pose in ("desk", "sit")
    if pose == "sleep":
        _draw_sleeper(ctx, col, t)
        ctx.restore()
        return
    lw = STYLE["lw"]
    if sitting:                                   # chair
        ctx.move_to(-46, -72); ctx.line_to(30, -72)
        ctx.move_to(-40, -72); ctx.line_to(-40, 0); ctx.move_to(24, -72); ctx.line_to(24, 0)
        ctx.move_to(-46, -72); ctx.line_to(-52, -190)
        stroke_on(ctx, 1, INK, 5)
    if pose == "desk":
        ctx.move_to(70, -128); ctx.line_to(250, -128)
        ctx.move_to(96, -128); ctx.line_to(96, 0); ctx.move_to(228, -128); ctx.line_to(228, 0)
        stroke_on(ctx, 1, INK, 5.5)
        ctx.save(); ctx.translate(170, -170); ctx.scale(-1, 1)
        draw_icon(ctx, "laptop", 0, 0, 0.42, 1.0, 4.5)
        ctx.restore()
    hip_y = -LEG + (46 if sitting else 0) - P["lift"] + bob * 0.3
    # legs
    for (a1, a2) in (P["bl"], P["fl"]):
        hx, hy = _limb(ctx, 0, hip_y, a1, a2, LEG * 0.52, LEG * 0.5)
        ctx.line_to(hx + 14, hy)              # little foot
    stroke_on(ctx, 1, col, lw)
    # torso (leans forward)
    nx = math.sin(P["lean"]) * TORSO
    ny = hip_y - math.cos(P["lean"]) * TORSO + bob
    ctx.move_to(0, hip_y)
    ctx.line_to(nx, ny)
    stroke_on(ctx, 1, col, lw)
    sh_x, sh_y = nx * 0.92, ny + 14
    dressed = STYLE.get("outfit", True) and name in OUTFIT
    if dressed:                                   # arms first, then the outfit on top: arms come out of the sleeves
        _limb(ctx, sh_x, sh_y, P["ba"][0], P["ba"][1], UPPER, LOWER)
        stroke_on(ctx, 1, col, lw)
        ax, ay = _limb(ctx, sh_x, sh_y, P["fa"][0], P["fa"][1], UPPER, LOWER)
        stroke_on(ctx, 1, col, lw)
        _shirt(ctx, nx, ny, hip_y, col, lw, OUTFIT[name])
    if info["detail"] == "tie":
        tx, ty = nx * 0.95 + 2, ny + 6
        ctx.move_to(tx, ty); ctx.line_to(tx - 9, ty + 12); ctx.line_to(tx - 3, ty + 52)
        ctx.line_to(tx + 3, ty + 62); ctx.line_to(tx + 9, ty + 50); ctx.line_to(tx + 9, ty + 12); ctx.close_path()
        fill_now(ctx, (0.75, 0.12, 0.15) if dressed else col)
    # back arm (behind)
    if not dressed:
        _limb(ctx, sh_x, sh_y, P["ba"][0], P["ba"][1], UPPER, LOWER)
        stroke_on(ctx, 1, col, lw)
    # head
    hx = nx + math.sin(P["lean"]) * (HEAD_R + 6) + 4
    hy = ny - HEAD_R - 6 + P["head_drop"]
    _detail_back(ctx, info["detail"], hx, hy, col, t)
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(P["head_tilt"])
    wobble_circle(ctx, 0, 0, HEAD_R, seed=len(name))
    fill_now(ctx, (1, 1, 1) if info["detail"] == "classic" else tint(col, 0.86))
    wobble_circle(ctx, 0, 0, HEAD_R, seed=len(name))
    stroke_on(ctx, 1, col, lw)
    _face(ctx, P, t + seed)
    _detail_front(ctx, info["detail"], col, t)
    ctx.restore()
    # front arm
    if not dressed:
        ax, ay = _limb(ctx, sh_x, sh_y, P["fa"][0], P["fa"][1], UPPER, LOWER)
        stroke_on(ctx, 1, col, lw)
    if pose == "phone":
        ctx.save(); ctx.translate(ax + 6, ay - 18); ctx.rotate(-0.25)
        draw_icon(ctx, "phone", 0, 0, 0.2, 1.0, 4.0)
        ctx.restore()
    elif pose == "read":
        ctx.save(); ctx.translate(ax + 2, ay - 8)
        draw_icon(ctx, "book", 0, 0, 0.32, 1.0, 4.0)
        ctx.restore()
    elif pose == "lift":
        ctx.move_to(-UPPER - 40, ay); ctx.line_to(UPPER + 40, ay)
        stroke_on(ctx, 1, INK, 6)
        for sx_ in (-UPPER - 40, UPPER + 40):
            ctx.rectangle(sx_ - 8, ay - 26, 16, 52)
            fill_now(ctx, INK)
    ctx.restore()


def _face(ctx, P, t):
    blink = (t % 3.7) < 0.12
    eyes = "closed" if blink and P["eyes"] == "open" else P["eyes"]
    ex = 10
    ctx.set_source_rgb(*INK)
    for dx in (-8, 18):
        if eyes == "closed":
            ctx.move_to(ex + dx - 6, -6); ctx.curve_to(ex + dx - 2, -2, ex + dx + 2, -2, ex + dx + 6, -6)
            stroke_on(ctx, 1, INK, 3.5)
        elif eyes == "half":
            ctx.move_to(ex + dx - 6, -5); ctx.line_to(ex + dx + 6, -5)
            stroke_on(ctx, 1, INK, 3.5)
            ctx.arc(ex + dx, -3, 3.2, 0, math.pi); fill_now(ctx, INK)
        else:
            oy = 4 if eyes == "down" else 0
            ctx.arc(ex + dx, -6 + oy, 5.2, 0, 2 * math.pi)
            fill_now(ctx, INK)
    m = P["mood"]
    mx, my = ex + 6, 20
    if m == "smile":
        ctx.move_to(mx - 14, my - 4); ctx.curve_to(mx - 6, my + 8, mx + 8, my + 8, mx + 15, my - 4)
        stroke_on(ctx, 1, INK, 3.8)
    elif m == "sad":
        ctx.move_to(mx - 12, my + 6); ctx.curve_to(mx - 4, my - 4, mx + 6, my - 4, mx + 13, my + 6)
        stroke_on(ctx, 1, INK, 3.8)
    elif m == "open" or m == "o":
        ctx.save(); ctx.translate(mx, my + 2); ctx.scale(1.0, 1.25 if m == "o" else 0.8)
        ctx.arc(0, 0, 8, 0, 2 * math.pi); ctx.restore(); fill_now(ctx, INK)
    elif m == "talk":
        o = abs(math.sin(t * 11)) * 6 + 1.5
        ctx.save(); ctx.translate(mx, my + 1); ctx.scale(1.0, o / 8)
        ctx.arc(0, 0, 8, 0, 2 * math.pi); ctx.restore(); fill_now(ctx, INK)
    else:
        ctx.move_to(mx - 10, my); ctx.line_to(mx + 10, my)
        stroke_on(ctx, 1, INK, 3.8)


def _detail_back(ctx, d, hx, hy, col, t):
    if d == "longhair":
        sw = math.sin(t * 2.5) * 3
        for side in (-1, 1):
            ctx.move_to(hx + side * HEAD_R * 0.55, hy - HEAD_R * 0.75)
            ctx.curve_to(hx + side * HEAD_R * 1.25, hy - HEAD_R * 0.2, hx + side * HEAD_R * 1.15, hy + HEAD_R * 0.9 + sw,
                         hx + side * HEAD_R * 0.95, hy + HEAD_R * 1.35 + sw)
            stroke_on(ctx, 1, col, 10)
    elif d == "ponytail":
        sw = math.sin(t * 3) * 6
        ctx.move_to(hx - HEAD_R * 0.7, hy - HEAD_R * 0.5)
        ctx.curve_to(hx - HEAD_R * 1.5, hy - HEAD_R * 0.6 + sw, hx - HEAD_R * 1.6, hy + HEAD_R * 0.3 + sw,
                     hx - HEAD_R * 1.25, hy + HEAD_R * 0.8 + sw)
        stroke_on(ctx, 1, col, 11)
    elif d == "bun":
        wobble_circle(ctx, hx - 6, hy - HEAD_R - 14, 18, seed=3)
        fill_now(ctx, col)
    elif d == "pigtails":
        for side in (-1, 1):
            wobble_circle(ctx, hx + side * HEAD_R * 1.05, hy - HEAD_R * 0.35, 15, seed=5 + side)
            fill_now(ctx, col)


def _detail_front(ctx, d, col, t):
    r = HEAD_R
    if d == "tuft":
        ctx.move_to(-r * 0.3, -r * 0.95)
        ctx.curve_to(-r * 0.2, -r * 1.45, r * 0.3, -r * 1.5, r * 0.45, -r * 1.25)
        ctx.move_to(r * 0.0, -r * 0.98)
        ctx.curve_to(r * 0.1, -r * 1.3, r * 0.5, -r * 1.3, r * 0.7, -r * 1.05)
        stroke_on(ctx, 1, col, 7)
    elif d == "cap":
        ctx.move_to(-r * 0.95, -r * 0.25)
        ctx.curve_to(-r * 0.95, -r * 1.3, r * 0.95, -r * 1.3, r * 0.95, -r * 0.25)
        ctx.close_path()
        fill_now(ctx, col)
        ctx.move_to(r * 0.6, -r * 0.3); ctx.line_to(r * 1.55, -r * 0.18)
        stroke_on(ctx, 1, col, 10)
    elif d == "glasses":
        # minimal line-art: one beard line along the jaw, a simple moustache, round glasses
        ctx.move_to(-r * 0.72, r * 0.3)
        ctx.curve_to(-r * 0.55, r * 0.95, r * 0.75, r * 0.95, r * 0.85, r * 0.3)
        stroke_on(ctx, 1, col, 4.5)
        ctx.move_to(r * 0.05, r * 0.42)                  # moustache: one soft curve
        ctx.curve_to(r * 0.25, r * 0.28, r * 0.45, r * 0.28, r * 0.62, r * 0.42)
        stroke_on(ctx, 1, col, 5)
        for gx in (2, 28):
            ctx.arc(gx, -6, 13, 0, 2 * math.pi)
            stroke_on(ctx, 1, INK, 3.4)
    elif d == "classic":                              # big expressive eyes, classic stickman look
        for ex_ in (2, 30):
            ctx.save(); ctx.translate(ex_, -6); ctx.scale(1.0, 1.25)
            ctx.arc(0, 0, 11, 0, 2 * math.pi); ctx.restore()
            fill_now(ctx, (1, 1, 1))
            ctx.save(); ctx.translate(ex_, -6); ctx.scale(1.0, 1.25)
            ctx.arc(0, 0, 11, 0, 2 * math.pi); ctx.restore()
            stroke_on(ctx, 1, INK, 3.2)
            ctx.arc(ex_ + 3 + math.sin(t * 1.3) * 2, -4, 5, 0, 2 * math.pi)
            fill_now(ctx, INK)
        for ex_ in (2, 30):
            ctx.move_to(ex_ - 10, -26); ctx.line_to(ex_ + 9, -29 + (4 if ex_ == 2 else 0))
            stroke_on(ctx, 1, INK, 4)
    elif d == "spiky":
        ctx.move_to(-r * 0.8, -r * 0.6)
        for i, (px, py) in enumerate([(-0.6, -1.35), (-0.35, -0.95), (-0.05, -1.5), (0.2, -0.98), (0.5, -1.4), (0.75, -0.65)]):
            ctx.line_to(r * px, r * py)
        stroke_on(ctx, 1, col, 6)
    elif d == "beanie":
        ctx.move_to(-r * 0.98, -r * 0.35)
        ctx.curve_to(-r * 0.98, -r * 1.35, r * 0.98, -r * 1.35, r * 0.98, -r * 0.35)
        ctx.close_path(); fill_now(ctx, col)
        ctx.rectangle(-r * 1.02, -r * 0.48, r * 2.04, r * 0.22); fill_now(ctx, tint(col, 0.45))
        wobble_circle(ctx, 0, -r * 1.2, 9, seed=7); fill_now(ctx, col)
    elif d == "headphones":
        ctx.arc(0, -r * 0.05, r * 1.08, math.pi * 1.08, math.pi * 1.92)
        stroke_on(ctx, 1, col, 7)
        for side in (-1, 1):
            ctx.rectangle(side * r * 1.02 - 8, -r * 0.2, 16, 30); fill_now(ctx, col)
    elif d == "curly":
        # minimal curls: a few small open loops on top of the head, lines only
        for k, a0 in enumerate((1.2, 1.42, 1.62, 1.82)):
            a = math.pi * a0
            cx_, cy_ = math.cos(a) * r * 1.02, math.sin(a) * r * 1.02
            ctx.new_sub_path()
            ctx.arc(cx_, cy_, 8, a + 0.6, a + 0.6 + 1.5 * math.pi)
            stroke_on(ctx, 1, col, 4)
    elif d == "bow":
        bx, by = r * 0.55, -r * 0.85
        ctx.move_to(bx, by); ctx.line_to(bx - 16, by - 12); ctx.line_to(bx - 16, by + 12); ctx.close_path()
        ctx.move_to(bx, by); ctx.line_to(bx + 16, by - 12); ctx.line_to(bx + 16, by + 12); ctx.close_path()
        fill_now(ctx, col)
    elif d == "tie":
        ctx.move_to(-r * 0.75, -r * 0.7)
        for i in range(7):
            ctx.line_to(-r * 0.75 + i * r * 0.25, -r * (0.98 if i % 2 else 0.82))
        stroke_on(ctx, 1, col, 7)


def draw_tie_body(ctx, x, y, scale, facing):
    pass


def _draw_sleeper(ctx, col, t):
    draw_icon(ctx, "bed", 0, -40, 1.1, 1.0, 5.5)
    br = math.sin(t * 1.6) * 2
    ctx.move_to(-60, -46 + br); ctx.line_to(70, -46 + br)
    stroke_on(ctx, 1, col, 8)
    wobble_circle(ctx, -78, -62, HEAD_R * 0.62, seed=2)
    fill_now(ctx, tint(col, 0.86))
    wobble_circle(ctx, -78, -62, HEAD_R * 0.62, seed=2)
    stroke_on(ctx, 1, col, 7)
    for dx in (-86, -70):
        ctx.move_to(dx - 4, -64); ctx.line_to(dx + 4, -64)
        stroke_on(ctx, 1, INK, 3)
    k = (t * 0.6) % 1
    ctx.save(); ctx.translate(-30 + k * 30, -150 - k * 40)
    draw_icon(ctx, "zzz", 0, 0, 0.35 + k * 0.2, 1.0, 4.0)
    ctx.restore()


# ------------------------------------------------------------------ a fresh look for every video
STYLE = {"lw": 8.0}
_BASE = {k: dict(v) for k, v in CAST.items()}
PALETTE = ["#2E6BE6", "#E8484F", "#16A35A", "#8045D0", "#EE8A1C", "#E0479E", "#0EA5A4", "#D9A21B",
           "#4F46E5", "#DC2626", "#0891B2", "#65A30D", "#C2410C", "#9333EA", "#DB2777", "#1D4ED8",
           "#B45309", "#047857", "#BE185D", "#7C3AED"]
LOOKS = {
    "max": ["cap", "beanie", "headphones", "spiky"],
    "mia": ["ponytail", "longhair", "bun", "pigtails", "bow"],
    "ivy": ["bun", "longhair", "pigtails", "bow", "ponytail"],
    "sage": ["glasses"],          # the mentor always keeps glasses + beard
    "rex": ["tie"],               # the boss always keeps his tie
    "kai": ["curly"],             # Kai always has curly hair
}
FIXED = {"leo": ("#2E6BE6", "tuft"),      # Leo is the channel's face - always the same blue look
         "sam": ("#22252A", "classic")}   # the classic black stickman never changes


def restyle(seed):
    """Give the cast a new look (colours, hair/hats, line weight, head size) for one video - except Leo,
    who always looks the same so viewers recognise the channel (like big animated channels do).
    Names and roles stay the same, so stories still make sense; the same seed gives the same look."""
    import random
    global HEAD_R
    rnd = random.Random(seed)
    names = ["mia", "max", "sage", "rex", "ivy", "kai"]
    cols = rnd.sample([c for c in PALETTE if c != "#2E6BE6"], len(names))
    used = set()
    for name, col in zip(names, cols):
        opts = [d for d in LOOKS[name] if d not in used] or LOOKS[name]
        d = rnd.choice(opts)
        used.add(d)
        CAST[name] = dict(_BASE[name], color=col, detail=d)
    for name, (c, d) in FIXED.items():
        CAST[name] = dict(_BASE[name], color=c, detail=d)
    STYLE["lw"] = rnd.choice([6.5, 7.5, 8.0, 9.0])
    HEAD_R = rnd.choice([42, 46, 50])
    return {n: (CAST[n]["color"], CAST[n]["detail"]) for n in ["leo"] + names}
