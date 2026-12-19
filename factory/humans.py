"""
The human cast of "Golu & Friends" (ChuChu-TV-like cute kids, big heads).
Drawn with code so every episode looks identical. Feet at (0, 0), facing right.
"""
import math

from .characters import OUT, rgb, fill_stroke, ellipse, rrect, face, body_motion

SKIN = rgb("#E8A87C")
SKIN_D = rgb("#C98A60")
HAIR = rgb("#2B1B14")


def _limb(ctx, x0, y0, length, angle, width, col, hand=None):
    ctx.save()
    ctx.translate(x0, y0)
    ctx.rotate(angle)
    rrect(ctx, -width / 2, -width / 2, width, length + width / 2, width / 2)
    fill_stroke(ctx, col, lw=3.2)
    if hand is not None:
        ellipse(ctx, 0, length, width * 0.62, width * 0.62)
        fill_stroke(ctx, hand, lw=3)
    ctx.restore()


def _shoe(ctx, x, col):
    ctx.move_to(x - 13, -2)
    ctx.curve_to(x - 14, -16, x + 6, -18, x + 16, -10)
    ctx.curve_to(x + 24, -6, x + 22, 2, x + 14, 2)
    ctx.line_to(x - 12, 2)
    ctx.close_path()
    fill_stroke(ctx, col, lw=3)


def draw_human(ctx, st, p):
    dy, sq, rot, arm = body_motion(st)
    t = st.get("t", 0.0)
    walk = st.get("action") in ("walk", "dance")
    sw = math.sin(t * (9 if st.get("action") == "walk" else 6))
    k = p.get("k", 1.0)                       # body size (toddler smaller)
    hr = p.get("head", 54)                    # head radius
    leg_len = 62 * k
    hip = -leg_len
    torso_h = 78 * k
    sh_y = hip - torso_h + 12                 # shoulder height
    head_y = hip - torso_h - hr + 10
    ctx.save()
    ctx.translate(0, dy)
    ctx.rotate(rot)
    ctx.scale(1 / sq ** 0.5, sq)
    # ---- back arm
    back_a = 0.25 + (sw * 0.35 if walk else 0) + (0.3 if st.get("action") == "dance" else 0)
    _limb(ctx, -16 * k, sh_y, 52 * k, back_a, 17 * k, p["sleeve_b"], SKIN_D)
    # ---- legs
    for lx, ph in ((-12, 1), (10, -1)):
        a = (sw * 0.32 * ph) if walk else 0.0
        ctx.save(); ctx.translate(lx * k, hip); ctx.rotate(a)
        if p.get("long_dress"):
            rrect(ctx, -9 * k, 0, 18 * k, leg_len - 8, 8); fill_stroke(ctx, SKIN, lw=3)
        else:
            rrect(ctx, -10 * k, 0, 20 * k, leg_len - 8, 9)
            fill_stroke(ctx, SKIN, lw=3)
            rrect(ctx, -11 * k, -4, 22 * k, (p.get("shorts_len", 26)) * k, 6)
            fill_stroke(ctx, p["bottom"], lw=3)
        ctx.translate(0, leg_len)
        _shoe(ctx, 0, p["shoe"])
        ctx.restore()
    # ---- torso / dress
    tw = 66 * k
    if p.get("dress"):
        flare = 30 * k if not p.get("long_dress") else 22 * k
        bottom = hip + (14 if not p.get("long_dress") else leg_len - 6)
        ctx.move_to(-tw / 2 + 4, sh_y - 6)
        ctx.curve_to(-tw / 2 - 4, sh_y + 30, -tw / 2 - flare, bottom - 20, -tw / 2 - flare, bottom)
        ctx.curve_to(-tw / 4, bottom + 6, tw / 4, bottom + 6, tw / 2 + flare, bottom)
        ctx.curve_to(tw / 2 + flare, bottom - 20, tw / 2 + 4, sh_y + 30, tw / 2 - 4, sh_y - 6)
        ctx.close_path()
        fill_stroke(ctx, p["top"])
        if p.get("pattern") == "dots":
            for i in range(5):
                ellipse(ctx, -24 + i * 12, hip - 4 + (i % 2) * 12, 3.5, 3.5)
                ctx.set_source_rgb(1, 0.92, 0.5); ctx.fill()
        if p.get("pallu"):          # saree drape
            ctx.move_to(tw / 2 - 2, sh_y - 4)
            ctx.curve_to(0, sh_y + 30, -tw / 2, hip - 10, -tw / 2 - flare + 6, bottom - 4)
            ctx.line_to(-tw / 2 - flare + 26, bottom - 2)
            ctx.curve_to(-tw / 2 + 10, hip, 10, sh_y + 46, tw / 2 + 2, sh_y + 18)
            ctx.close_path()
            fill_stroke(ctx, p["pallu"], lw=3)
            ctx.move_to(-tw / 2 - flare + 6, bottom - 8)
            ctx.line_to(tw / 2 + flare - 2, bottom - 8)
            ctx.set_source_rgb(*rgb("#FFD23F")); ctx.set_line_width(5); ctx.stroke()
    else:
        rrect(ctx, -tw / 2, sh_y - 8, tw, torso_h + 4, 18 * k)
        fill_stroke(ctx, p["top"])
        if p.get("logo") == "star":
            for kk in range(10):
                r_ = 12 * k if kk % 2 == 0 else 5 * k
                a = -math.pi / 2 + kk * math.pi / 5
                (ctx.move_to if kk == 0 else ctx.line_to)(4 + math.cos(a) * r_, sh_y + 28 + math.sin(a) * r_)
            ctx.close_path(); fill_stroke(ctx, rgb("#FFFFFF"), lw=2)
        elif p.get("logo") == "stripe":
            ctx.rectangle(-tw / 2 + 2, sh_y + 22, tw - 4, 9 * k)
            ctx.set_source_rgb(*rgb("#FFFFFF")); ctx.fill()
    # ---- neck + head
    rrect(ctx, -8, sh_y - 18, 18, 18, 6); fill_stroke(ctx, SKIN, lw=3)
    hx = 6
    if p.get("hair_back"):
        p["hair_back"](ctx, hx, head_y, hr, t)
    ellipse(ctx, hx - hr * 0.86, head_y + 6, 11, 14)          # ear
    fill_stroke(ctx, SKIN, lw=3)
    ellipse(ctx, hx, head_y, hr, hr * 0.96)
    fill_stroke(ctx, SKIN)
    ex = hx + hr * 0.1
    face(ctx, eyes=[(ex - hr * 0.26, head_y + 2), (ex + hr * 0.36, head_y + 2)], eye_r=hr * 0.18,
         mouth=(ex + hr * 0.08, head_y + hr * 0.5), mouth_w=hr * 0.42, st=st,
         cheeks=[(ex - hr * 0.42, head_y + hr * 0.32), (ex + hr * 0.6, head_y + hr * 0.32)])
    ctx.move_to(ex + hr * 0.1, head_y + hr * 0.14)            # nose
    ctx.curve_to(ex + hr * 0.2, head_y + hr * 0.3, ex + hr * 0.12, head_y + hr * 0.32, ex + hr * 0.02, head_y + hr * 0.3)
    ctx.set_source_rgb(*SKIN_D); ctx.set_line_width(2.6); ctx.stroke()
    if p.get("hair_front"):
        p["hair_front"](ctx, hx, head_y, hr, t)
    if p.get("glasses"):
        ctx.set_source_rgb(*rgb("#5B3A1A")); ctx.set_line_width(3)
        for gx in (ex - hr * 0.26, ex + hr * 0.36):
            ellipse(ctx, gx, head_y + 2, hr * 0.24, hr * 0.22); ctx.stroke()
        ctx.move_to(ex - hr * 0.02, head_y + 1); ctx.line_to(ex + hr * 0.12, head_y + 1); ctx.stroke()
    # ---- front arm (waves / points / holds stick)
    fa = -0.15 - arm * 1.95 + (-sw * 0.35 if walk and arm < 0.1 else 0)
    if p.get("stick"):
        fa = -0.5 - arm * 1.6
    _limb(ctx, 20 * k, sh_y, 52 * k, fa, 17 * k, p["sleeve_f"], SKIN)
    if p.get("stick") and arm < 0.2:
        ctx.save(); ctx.translate(50, sh_y + 30)
        rrect(ctx, -5, 0, 10, -sh_y - 30, 5); fill_stroke(ctx, rgb("#A0522D"), lw=3)
        ctx.restore()
    ctx.restore()


# ------------------------------------------------------------- hair styles
def golu_hair_front(ctx, x, y, r, t):
    # spiky fringe
    ctx.move_to(x - r * 0.95, y - r * 0.05)
    for i in range(7):
        xx = x - r * 0.95 + i * r * 0.3
        ctx.line_to(xx + r * 0.15, y - r * 0.42 + (i % 2) * r * 0.1)
        ctx.line_to(xx + r * 0.3, y - r * 0.22)
    ctx.line_to(x + r * 0.95, y - r * 0.3)
    ctx.curve_to(x + r * 0.9, y - r * 1.1, x - r, y - r * 1.15, x - r * 0.95, y - r * 0.05)
    ctx.close_path()
    fill_stroke(ctx, HAIR, lw=3)
    # red cap (signature)
    ctx.move_to(x - r * 0.95, y - r * 0.45)
    ctx.curve_to(x - r * 0.9, y - r * 1.35, x + r * 0.95, y - r * 1.35, x + r * 1.0, y - r * 0.5)
    ctx.close_path()
    fill_stroke(ctx, rgb("#E8443A"))
    ctx.move_to(x + r * 0.6, y - r * 0.58)
    ctx.curve_to(x + r * 1.2, y - r * 0.7, x + r * 1.55, y - r * 0.55, x + r * 1.6, y - r * 0.4)
    ctx.curve_to(x + r * 1.3, y - r * 0.36, x + r * 0.9, y - r * 0.4, x + r * 0.62, y - r * 0.42)
    ctx.close_path()
    fill_stroke(ctx, rgb("#C9302C"))
    ellipse(ctx, x, y - r * 1.12, r * 0.13, r * 0.11)
    fill_stroke(ctx, rgb("#FFD23F"), lw=2.5)


def mishti_hair_back(ctx, x, y, r, t):
    ellipse(ctx, x - r * 0.05, y - r * 0.05, r * 1.06, r * 1.04)
    fill_stroke(ctx, HAIR)
    sway = math.sin(t * 3) * 0.08
    for side, ang in ((-1, 0.35 + sway), (1, -0.35 + sway)):
        ctx.save(); ctx.translate(x + side * r * 0.95, y - r * 0.1); ctx.rotate(ang)
        ellipse(ctx, 0, r * 0.55, r * 0.26, r * 0.55); fill_stroke(ctx, HAIR)
        ctx.restore()


def mishti_hair_front(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.98, y + r * 0.1)
    ctx.curve_to(x - r * 1.0, y - r * 1.2, x + r * 1.05, y - r * 1.2, x + r * 0.98, y - r * 0.05)
    ctx.curve_to(x + r * 0.6, y - r * 0.5, x + r * 0.1, y - r * 0.45, x - r * 0.2, y - r * 0.62)
    ctx.curve_to(x - r * 0.5, y - r * 0.4, x - r * 0.8, y - r * 0.3, x - r * 0.98, y + r * 0.1)
    ctx.close_path()
    fill_stroke(ctx, HAIR, lw=3)
    for side in (-1, 1):                     # yellow bows
        ctx.save(); ctx.translate(x + side * r * 0.92, y - r * 0.55)
        for s_ in (-1, 1):
            ctx.move_to(0, 0); ctx.line_to(s_ * r * 0.34, -r * 0.2); ctx.line_to(s_ * r * 0.34, r * 0.2)
            ctx.close_path(); fill_stroke(ctx, rgb("#FFC93C"), lw=2.6)
        ellipse(ctx, 0, 0, r * 0.1, r * 0.1); fill_stroke(ctx, rgb("#FFB000"), lw=2.2)
        ctx.restore()


def toto_hair_front(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.8, y - r * 0.5)
    ctx.curve_to(x - r * 0.5, y - r * 1.05, x + r * 0.6, y - r * 1.05, x + r * 0.85, y - r * 0.45)
    ctx.curve_to(x + r * 0.3, y - r * 0.7, x - r * 0.3, y - r * 0.7, x - r * 0.8, y - r * 0.5)
    ctx.close_path()
    fill_stroke(ctx, HAIR, lw=3)
    # curly tuft that bounces
    b = math.sin(t * 6) * 0.15
    ctx.save(); ctx.translate(x + r * 0.05, y - r * 0.95); ctx.rotate(b)
    ctx.move_to(0, 0); ctx.curve_to(-r * 0.1, -r * 0.45, r * 0.4, -r * 0.5, r * 0.3, -r * 0.2)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(9); ctx.stroke()
    ctx.move_to(0, 0); ctx.curve_to(-r * 0.1, -r * 0.45, r * 0.4, -r * 0.5, r * 0.3, -r * 0.2)
    ctx.set_source_rgb(*HAIR); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()


def dadi_hair_back(ctx, x, y, r, t):
    ellipse(ctx, x - r * 0.55, y - r * 0.85, r * 0.42, r * 0.38)     # bun
    fill_stroke(ctx, rgb("#E6E6EA"))
    ellipse(ctx, x - r * 0.02, y - r * 0.08, r * 1.04, r * 1.0)
    fill_stroke(ctx, rgb("#E6E6EA"))


def dadi_hair_front(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.98, y + r * 0.05)
    ctx.curve_to(x - r * 0.95, y - r * 1.1, x + r * 1.0, y - r * 1.1, x + r * 0.98, y - r * 0.1)
    ctx.curve_to(x + r * 0.5, y - r * 0.55, x - r * 0.4, y - r * 0.6, x - r * 0.98, y + r * 0.05)
    ctx.close_path()
    fill_stroke(ctx, rgb("#E6E6EA"), lw=3)
    ctx.move_to(x + r * 0.05, y - r * 0.92); ctx.curve_to(x, y - r * 0.6, x - r * 0.1, y - r * 0.55, x - r * 0.2, y - r * 0.5)
    ctx.set_source_rgb(*rgb("#B8B8C0")); ctx.set_line_width(2.5); ctx.stroke()
    # bindi
    ellipse(ctx, x + r * 0.15, y - r * 0.33, r * 0.06, r * 0.06)
    ctx.set_source_rgb(*rgb("#D7263D")); ctx.fill()


P_GOLU = {"top": rgb("#FFC93C"), "sleeve_f": rgb("#FFC93C"), "sleeve_b": rgb("#E8AE22"), "bottom": rgb("#3D6FD6"),
          "shoe": rgb("#E8443A"), "logo": "star", "hair_front": golu_hair_front, "head": 56}
P_MISHTI = {"top": rgb("#9B6BD3"), "sleeve_f": rgb("#9B6BD3"), "sleeve_b": rgb("#7E52B8"), "bottom": rgb("#9B6BD3"),
            "shoe": rgb("#FF7AA2"), "dress": True, "pattern": "dots", "hair_back": mishti_hair_back,
            "hair_front": mishti_hair_front, "head": 54}
P_TOTO = {"top": rgb("#4CC36B"), "sleeve_f": rgb("#4CC36B"), "sleeve_b": rgb("#36A355"), "bottom": rgb("#FF8C42"),
          "shoe": rgb("#3D8BFD"), "logo": "stripe", "hair_front": toto_hair_front, "head": 52, "k": 0.72,
          "shorts_len": 30}
P_DADI = {"top": rgb("#F08A24"), "sleeve_f": rgb("#F08A24"), "sleeve_b": rgb("#D06F12"), "bottom": rgb("#F08A24"),
          "shoe": rgb("#8B5A2B"), "dress": True, "long_dress": True, "pallu": rgb("#D7263D"),
          "hair_back": dadi_hair_back, "hair_front": dadi_hair_front, "glasses": True, "stick": True,
          "head": 52, "k": 1.08}


def draw_golu_h(ctx, st):
    draw_human(ctx, st, P_GOLU)


def draw_mishti_h(ctx, st):
    draw_human(ctx, st, P_MISHTI)


def draw_toto_h(ctx, st):
    draw_human(ctx, st, P_TOTO)


def draw_dadi_h(ctx, st):
    st = dict(st)
    if st.get("action") in ("jump", "dance"):
        st["action"] = "wave"           # Dadi waves instead of jumping :)
    draw_human(ctx, st, P_DADI)


CAST_HUMANS = {
    "golu": {"draw": draw_golu_h, "height": 270, "scale": 1.0},
    "mishti": {"draw": draw_mishti_h, "height": 265, "scale": 1.0},
    "toto": {"draw": draw_toto_h, "height": 200, "scale": 1.0},
    "dadi": {"draw": draw_dadi_h, "height": 280, "scale": 1.0},
}
