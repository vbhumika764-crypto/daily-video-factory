"""
Line-art stick-figure cast (hand-drawn look): big round heads, thin stick
limbs, sketchy hair, outline clothes. Black ink on white paper.
Feet at (0, 0), facing right.
"""
import math

from .characters import ellipse, face, body_motion, ink_col, paper_col

LW = 3.2


def ink(ctx, lw=LW):
    ctx.set_source_rgb(*ink_col())
    ctx.set_line_width(lw)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.stroke()


def paper_ink(ctx, lw=LW):
    ctx.set_source_rgb(*paper_col())
    ctx.fill_preserve()
    ink(ctx, lw)


def wobble_circle(ctx, x, y, r, seed=0, amt=0.03):
    """Slightly uneven circle = hand-drawn feel."""
    n = 40
    for i in range(n + 1):
        a = i / n * 2 * math.pi
        rr = r * (1 + amt * math.sin(a * 3 + seed) + amt * 0.5 * math.sin(a * 5 + seed * 2))
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr
        (ctx.move_to if i == 0 else ctx.line_to)(px, py)
    ctx.close_path()


def curls(ctx, cx, cy, rx, ry, n, size, seed=1, start=math.pi * 0.95, end=math.pi * 2.05):
    """Scribbly curly hair around the top of the head (like the reference style)."""
    for i in range(n):
        a = start + (end - start) * i / max(1, n - 1)
        x = cx + math.cos(a) * rx
        y = cy + math.sin(a) * ry
        r = size * (0.8 + 0.4 * abs(math.sin(i * 1.7 + seed)))
        ctx.new_sub_path()
        ctx.arc(x, y, r, a - 2.4, a + 2.4)
    ink(ctx, 2.6)


def limb(ctx, x0, y0, length, angle, bend=0.25, hand=True, hand_r=5.5):
    ex = x0 + math.sin(-angle) * length * 0.5 + math.cos(angle) * bend * 10
    ey = y0 + math.cos(angle) * length * 0.5
    hx = x0 + math.sin(-angle) * length
    hy = y0 + math.cos(angle) * length
    ctx.move_to(x0, y0)
    ctx.curve_to(ex, ey, ex, ey, hx, hy)
    ink(ctx)
    if hand:
        ellipse(ctx, hx, hy, hand_r, hand_r * 1.1)
        paper_ink(ctx, 2.6)


def draw_stick(ctx, st, p):
    dy, sq, rot, arm = body_motion(st)
    t = st.get("t", 0.0)
    walking = st.get("action") in ("walk", "dance")
    sw = math.sin(t * (9 if st.get("action") == "walk" else 6))
    k = p.get("k", 1.0)
    hr = p.get("head", 44)
    leg = 92 * k
    hip = -leg
    torso = 82 * k
    neck = hip - torso
    hy = neck - hr + 6
    hx = 4
    ctx.save()
    ctx.translate(0, dy)
    ctx.rotate(rot)
    ctx.scale(1 / sq ** 0.5, sq)
    # legs
    for ph, off in ((1, -9), (-1, 9)):
        a = sw * 0.35 * ph if walking else 0.0
        fx = off * k * 1.3 + math.sin(a) * leg
        ctx.move_to(off * k * 0.6, hip)
        ctx.line_to(fx, -2)
        ink(ctx)
        # shoe
        ctx.move_to(fx - 4, -1)
        ctx.curve_to(fx - 4, -9, fx + 10, -9, fx + 15, -2)
        ctx.line_to(fx - 4, -1)
        paper_ink(ctx, 2.6)
    # back arm
    sh = 20 * k if ("shirt" in p or "dress" in p) else 4
    limb(ctx, -sh + 4, neck + 12, 84 * k, 0.16 + (sw * 0.3 if walking else 0), bend=-0.3)
    # clothes / torso
    if "dress" in p:
        bottom = hip + p["dress"] * k
        flare = p.get("flare", 26) * k
        ctx.move_to(-12 * k, neck + 6)
        ctx.line_to(-14 * k - flare, bottom)
        ctx.curve_to(-6, bottom + 4, 6, bottom + 4, 16 * k + flare, bottom)
        ctx.line_to(14 * k, neck + 6)
        ctx.close_path()
        paper_ink(ctx)
        if p.get("dots"):
            for i in range(6):
                ellipse(ctx, -14 + (i % 3) * 14 + (i // 3) * 6, hip - 18 + (i // 3) * 22, 2.4, 2.4)
                ctx.set_source_rgb(*ink_col()); ctx.fill()
        if p.get("saree"):
            ctx.move_to(14 * k, neck + 8)
            ctx.curve_to(0, neck + 50, -20, hip, -14 * k - flare + 6, bottom - 4)
            ink(ctx, 2.6)
            ctx.move_to(-10 * k - flare, bottom - 10)
            ctx.line_to(12 * k + flare, bottom - 10)
            ink(ctx, 2.2)
    elif p.get("shirt"):
        w = 22 * k * p.get("wide", 1.0)
        low = hip + 6 + p.get("long", 0) * k
        if p.get("belly"):
            ctx.move_to(-w * 0.7, neck + 6)
            ctx.line_to(-w - 12, neck + 26); ctx.line_to(-w - 2, neck + 34)
            ctx.curve_to(-w * 1.5, neck + 60, -w * 1.3, low, 0, low)
            ctx.curve_to(w * 1.3, low, w * 1.5, neck + 60, w + 2, neck + 34)
            ctx.line_to(w + 14, neck + 26); ctx.line_to(w * 0.7 + 2, neck + 6)
            ctx.close_path()
        else:
            ctx.move_to(-w, neck + 6)
            ctx.line_to(-w - 10, neck + 28)        # sleeve
            ctx.line_to(-w + 2, neck + 34)
            ctx.line_to(-w + 3 - p.get("long", 0) * 0.15, low)
            ctx.line_to(w - 1 + p.get("long", 0) * 0.15, low)
            ctx.line_to(w, neck + 34)
            ctx.line_to(w + 12, neck + 28)
            ctx.line_to(w + 2, neck + 6)
            ctx.close_path()
        paper_ink(ctx)
        if p.get("kurta"):
            ctx.move_to(2, neck + 6); ctx.line_to(2, neck + 34); ink(ctx, 2)
            for b in range(3):
                ellipse(ctx, 5, neck + 12 + b * 9, 1.8, 1.8); ctx.set_source_rgb(*ink_col()); ctx.fill()
        if p.get("coat"):
            ctx.move_to(-3, neck + 8); ctx.line_to(-10, low); ctx.move_to(7, neck + 8); ctx.line_to(14, low)
            ink(ctx, 2.4)
            ctx.move_to(-w + 6, neck + 50); ctx.line_to(-w + 16, neck + 50); ink(ctx, 2)   # pocket
            # stethoscope
            ctx.move_to(-8, neck + 6); ctx.curve_to(-14, neck + 40, 18, neck + 40, 12, neck + 6); ink(ctx, 2.2)
            ellipse(ctx, 3, neck + 36, 4, 4); paper_ink(ctx, 2)
        if p.get("bowtie"):
            for s_ in (-1, 1):
                ctx.move_to(2, neck + 8); ctx.line_to(2 + s_ * 10, neck + 3); ctx.line_to(2 + s_ * 10, neck + 13)
                ctx.close_path()
            paper_ink(ctx, 2.2)
        if p.get("star"):
            for kk in range(10):
                r_ = 9 if kk % 2 == 0 else 4
                a = -math.pi / 2 + kk * math.pi / 5
                (ctx.move_to if kk == 0 else ctx.line_to)(4 + math.cos(a) * r_, neck + 36 + math.sin(a) * r_)
            ctx.close_path(); ink(ctx, 2)
        if p.get("stripe"):
            ctx.move_to(-w + 3, neck + 30); ctx.line_to(w - 1, neck + 30); ink(ctx, 2)
        if p.get("shorts"):
            ctx.move_to(-w + 3, hip + 6)
            ctx.line_to(-w - 2, hip + 30 * k)
            ctx.line_to(-2, hip + 30 * k)
            ctx.line_to(1, hip + 18 * k)
            ctx.line_to(4, hip + 30 * k)
            ctx.line_to(w + 4, hip + 30 * k)
            ctx.line_to(w - 1, hip + 6)
            ctx.close_path()
            paper_ink(ctx)
    else:
        ctx.move_to(0, neck); ctx.line_to(0, hip); ink(ctx)
    # neck
    ctx.move_to(1, neck + 8); ctx.line_to(2, neck - 4); ink(ctx)
    # head
    if p.get("hair_back"):
        p["hair_back"](ctx, hx, hy, hr, t)
    wobble_circle(ctx, hx, hy, hr, seed=p.get("seed", 1))
    paper_ink(ctx)
    ex = hx + hr * 0.12
    face(ctx, eyes=[(ex - hr * 0.28, hy - 2), (ex + hr * 0.32, hy - 2)], eye_r=hr * 0.16,
         mouth=(ex + hr * 0.04, hy + hr * 0.42), mouth_w=hr * 0.5, st=st)
    ctx.move_to(ex + hr * 0.04, hy + hr * 0.08)          # nose
    ctx.curve_to(ex + hr * 0.14, hy + hr * 0.22, ex + hr * 0.04, hy + hr * 0.24, ex - hr * 0.02, hy + hr * 0.22)
    ink(ctx, 2.2)
    if p.get("hair_front"):
        p["hair_front"](ctx, hx, hy, hr, t)
    if p.get("face_extra"):
        p["face_extra"](ctx, ex, hy, hr, st)
    if p.get("glasses"):
        gs = p.get("glasses_size", 1.0)
        for gx in (ex - hr * 0.28, ex + hr * 0.32):
            if p.get("square_glasses"):
                ctx.rectangle(gx - hr * 0.25 * gs, hy - 2 - hr * 0.18 * gs, hr * 0.5 * gs, hr * 0.36 * gs)
            else:
                ellipse(ctx, gx, hy - 2, hr * 0.24 * gs, hr * 0.2 * gs)
            ink(ctx, 2.4)
        ctx.move_to(ex - hr * 0.04, hy - 3); ctx.line_to(ex + hr * 0.08, hy - 3); ink(ctx, 2.4)
    # front arm
    fa = -0.14 - arm * 1.95 + (-sw * 0.3 if walking and arm < 0.1 else 0)
    if p.get("stick"):
        fa = -0.4 - arm * 1.5
    limb(ctx, sh + 2, neck + 12, 84 * k, fa, bend=0.3)
    if p.get("stick") and arm < 0.2:
        sx = sh + 2 + math.sin(-fa) * 84 * k
        sy = neck + 12 + math.cos(fa) * 84 * k
        ctx.move_to(sx, sy - 14); ctx.line_to(sx + 4, 0); ink(ctx, 4)
        ctx.move_to(sx, sy - 14); ctx.curve_to(sx, sy - 30, sx - 18, sy - 30, sx - 18, sy - 18); ink(ctx, 4)
    ctx.restore()


# ------------------------------------------------------------------ hair
def golu_front(ctx, x, y, r, t):
    for i in range(6):                         # spiky fringe
        bx = x - r * 0.7 + i * r * 0.26
        ctx.move_to(bx, y - r * 0.62)
        ctx.line_to(bx + r * 0.08, y - r * 0.38)
    ink(ctx, 2.4)
    ctx.move_to(x - r * 1.0, y - r * 0.42)     # cap
    ctx.curve_to(x - r * 0.95, y - r * 1.4, x + r * 0.95, y - r * 1.4, x + r * 1.0, y - r * 0.5)
    ctx.close_path()
    paper_ink(ctx)
    ctx.move_to(x + r * 0.55, y - r * 0.58)
    ctx.curve_to(x + r * 1.2, y - r * 0.72, x + r * 1.6, y - r * 0.55, x + r * 1.65, y - r * 0.38)
    ctx.curve_to(x + r * 1.3, y - r * 0.34, x + r * 0.9, y - r * 0.38, x + r * 0.6, y - r * 0.42)
    ctx.close_path()
    paper_ink(ctx)
    ctx.move_to(x - r * 0.1, y - r * 1.15); ctx.curve_to(x - r * 0.05, y - r * 0.8, x + r * 0.05, y - r * 0.7, x + r * 0.1, y - r * 0.5)
    ink(ctx, 2)
    ellipse(ctx, x, y - r * 1.17, r * 0.1, r * 0.09); paper_ink(ctx, 2.4)


def mishti_back(ctx, x, y, r, t):
    sway = math.sin(t * 3) * 0.1
    for side, ang in ((-1, 0.4 + sway), (1, -0.4 + sway)):
        cx = x + side * r * 1.05
        cy = y - r * 0.1
        for j in range(4):                    # curly pigtails
            ctx.new_sub_path()
            ctx.arc(cx + math.sin(ang) * j * 10 * -side, cy + j * 11, 8 - j, 0, 2 * math.pi)
        ink(ctx, 2.4)


def mishti_front(ctx, x, y, r, t):
    curls(ctx, x, y - r * 0.05, r * 1.0, r * 0.98, 15, r * 0.17, seed=2)
    for side in (-1, 1):                       # bows
        bx, by = x + side * r * 0.95, y - r * 0.4
        for s_ in (-1, 1):
            ctx.move_to(bx, by); ctx.line_to(bx + s_ * 13, by - 8); ctx.line_to(bx + s_ * 13, by + 8)
            ctx.close_path()
        paper_ink(ctx, 2.4)
        ellipse(ctx, bx, by, 3.5, 3.5); paper_ink(ctx, 2.2)


def toto_front(ctx, x, y, r, t):
    b = math.sin(t * 6) * 0.15
    ctx.save(); ctx.translate(x, y - r); ctx.rotate(b)
    ctx.move_to(0, 2); ctx.curve_to(-6, -18, 16, -22, 12, -8)
    ink(ctx, 2.8)
    ctx.restore()
    for i in range(3):
        ctx.move_to(x - r * 0.4 + i * r * 0.3, y - r * 0.92)
        ctx.line_to(x - r * 0.35 + i * r * 0.3, y - r * 0.7)
    ink(ctx, 2.2)


def dadi_back(ctx, x, y, r, t):
    wobble_circle(ctx, x - r * 0.55, y - r * 0.9, r * 0.36, seed=5)
    paper_ink(ctx)
    ctx.new_sub_path(); ctx.arc(x - r * 0.55, y - r * 0.9, r * 0.18, 0, 5); ink(ctx, 2)


def dadi_front(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.98, y)
    ctx.curve_to(x - r * 0.9, y - r * 0.9, x - r * 0.2, y - r * 0.85, x + r * 0.05, y - r * 0.55)
    ctx.move_to(x + r * 0.05, y - r * 0.55)
    ctx.curve_to(x + r * 0.4, y - r * 0.85, x + r * 0.9, y - r * 0.7, x + r * 0.98, y - r * 0.15)
    ink(ctx, 2.4)
    ctx.move_to(x - r * 0.9, y - r * 0.25); ctx.curve_to(x - r * 0.6, y - r * 0.6, x - r * 0.3, y - r * 0.65, x - r * 0.05, y - r * 0.55)
    ink(ctx, 1.8)
    ellipse(ctx, x + r * 0.16, y - r * 0.3, 2.6, 2.6)      # bindi
    ctx.set_source_rgb(*ink_col()); ctx.fill()


# ------------------------------------------------------------- villagers
def mustache(ctx, ex, hy, hr, st, big=False):
    m = 1.5 if big else 1.0
    y = hy + hr * 0.33
    for s_ in (-1, 1):
        ctx.move_to(ex + hr * 0.04, y)
        ctx.curve_to(ex + s_ * hr * 0.2 * m, y - hr * 0.08, ex + s_ * hr * 0.38 * m, y + hr * 0.02,
                     ex + s_ * hr * 0.42 * m, y - (hr * 0.12 if big else 0))
    ink(ctx, 3.4 if big else 3.0)


def papa_front(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.95, y - r * 0.2)
    ctx.curve_to(x - r * 0.9, y - r * 1.15, x + r * 0.9, y - r * 1.15, x + r * 0.95, y - r * 0.3)
    ctx.curve_to(x + r * 0.5, y - r * 0.7, x - r * 0.3, y - r * 0.55, x - r * 0.95, y - r * 0.2)
    ctx.close_path(); paper_ink(ctx, 2.6)
    for i in range(4):
        ctx.move_to(x - r * 0.5 + i * r * 0.3, y - r * 0.95); ctx.line_to(x - r * 0.4 + i * r * 0.3, y - r * 0.7)
    ink(ctx, 1.8)


def mummy_back(ctx, x, y, r, t):
    sway = math.sin(t * 2) * 3
    for j in range(6):                          # long plait
        ctx.new_sub_path()
        ctx.arc(x - r * 0.9 + sway * j * 0.2, y + r * 0.2 + j * 13, 6.5 - j * 0.5, 0, 2 * math.pi)
    ink(ctx, 2.2)


def mummy_front(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.98, y + r * 0.1)
    ctx.curve_to(x - r * 0.95, y - r * 1.1, x - r * 0.1, y - r * 1.05, x + r * 0.08, y - r * 0.9)
    ctx.curve_to(x + r * 0.4, y - r * 1.05, x + r * 1.0, y - r * 0.9, x + r * 0.98, y - r * 0.05)
    ctx.curve_to(x + r * 0.6, y - r * 0.6, x + r * 0.2, y - r * 0.75, x + r * 0.08, y - r * 0.9)
    ctx.curve_to(x - r * 0.2, y - r * 0.7, x - r * 0.7, y - r * 0.5, x - r * 0.98, y + r * 0.1)
    ctx.close_path(); paper_ink(ctx, 2.6)
    ellipse(ctx, x + r * 0.15, y - r * 0.32, 2.8, 2.8); ctx.set_source_rgb(*ink_col()); ctx.fill()


def masterji_front(ctx, x, y, r, t):
    for s_ in (-1, 1):                          # side tufts, bald top
        for i in range(3):
            ctx.new_sub_path()
            ctx.arc(x + s_ * r * 0.95, y - r * 0.3 + i * 9, 5, 0, 2 * math.pi)
    ink(ctx, 2)
    ctx.move_to(x - r * 0.3, y - r * 0.85); ctx.curve_to(x - r * 0.1, y - r * 0.92, x + r * 0.1, y - r * 0.92, x + r * 0.25, y - r * 0.86)
    ink(ctx, 1.6)                                # shine line


def lala_front(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.9, y - r * 0.55)      # boat cap (topi)
    ctx.line_to(x - r * 0.75, y - r * 1.05)
    ctx.line_to(x + r * 0.8, y - r * 1.05)
    ctx.line_to(x + r * 0.92, y - r * 0.55)
    ctx.close_path(); paper_ink(ctx)
    ctx.move_to(x - r * 0.82, y - r * 0.7); ctx.line_to(x + r * 0.86, y - r * 0.7); ink(ctx, 2)


def kisan_front(ctx, x, y, r, t):
    for i in range(3):                          # turban wraps
        yy = y - r * 0.55 - i * r * 0.2
        ctx.move_to(x - r * (1.02 - i * 0.12), yy + r * 0.12)
        ctx.curve_to(x - r * 0.6, yy - r * 0.35, x + r * 0.6, yy - r * 0.35, x + r * (1.02 - i * 0.12), yy + r * 0.05)
    ctx.move_to(x - r * 1.0, y - r * 0.42)
    ctx.curve_to(x - r * 1.05, y - r * 1.45, x + r * 1.05, y - r * 1.45, x + r * 1.0, y - r * 0.5)
    ctx.close_path(); paper_ink(ctx)
    for i in range(3):
        yy = y - r * 0.6 - i * r * 0.22
        ctx.move_to(x - r * (0.98 - i * 0.14), yy + r * 0.1)
        ctx.curve_to(x - r * 0.5, yy - r * 0.28, x + r * 0.5, yy - r * 0.28, x + r * (0.98 - i * 0.14), yy)
    ink(ctx, 2)


def beard(ctx, ex, hy, hr, st):
    mustache(ctx, ex, hy, hr, st)
    for i in range(9):
        a = math.pi * (0.1 + 0.8 * i / 8)
        bx = ex - hr * 0.05 + math.cos(a) * hr * 0.62
        by = hy + hr * 0.28 + math.sin(a) * hr * 0.55
        ctx.new_sub_path(); ctx.arc(bx, by, 5, 0, 2 * math.pi)
    ink(ctx, 2)


def ponytail_back(ctx, x, y, r, t, high=False):
    sw = math.sin(t * (5 if high else 2.5)) * 0.12
    ctx.save()
    ctx.translate(x - r * 0.88, y - (r * 0.55 if high else 0.0))
    ctx.rotate(sw)
    ctx.move_to(4, -8)
    ctx.curve_to(-r * 0.6, -r * 0.35, -r * 0.95, r * 0.35, -r * 0.75, r * (0.95 if high else 1.2))
    ctx.curve_to(-r * 0.45, r * 0.55, -r * 0.2, r * 0.15, 6, 8)
    ctx.close_path()
    paper_ink(ctx, 2.6)
    ellipse(ctx, 0, 0, 5, 8); paper_ink(ctx, 2.2)              # hair band
    ctx.restore()


def straight_fringe(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.98, y)
    ctx.curve_to(x - r * 0.95, y - r * 1.1, x + r * 0.95, y - r * 1.1, x + r * 0.98, y - r * 0.15)
    ctx.line_to(x + r * 0.7, y - r * 0.45); ctx.line_to(x + r * 0.35, y - r * 0.38)
    ctx.line_to(x, y - r * 0.5); ctx.line_to(x - r * 0.4, y - r * 0.4); ctx.line_to(x - r * 0.8, y - r * 0.5)
    ctx.close_path(); paper_ink(ctx, 2.6)


def messy_hair(ctx, x, y, r, t):
    for i in range(9):
        a = math.pi * (1.05 + 0.9 * i / 8)
        bx, by = x + math.cos(a) * r, y + math.sin(a) * r
        ctx.move_to(bx, by)
        ctx.line_to(bx + math.cos(a + 0.4) * 14, by + math.sin(a + 0.4) * 14)
    ink(ctx, 2.6)


def bablu_front(ctx, x, y, r, t):
    ctx.move_to(x - r * 0.9, y - r * 0.45)
    ctx.curve_to(x - r * 0.6, y - r * 1.05, x + r * 0.7, y - r * 1.05, x + r * 0.92, y - r * 0.42)
    ctx.curve_to(x + r * 0.3, y - r * 0.68, x - r * 0.3, y - r * 0.62, x - r * 0.9, y - r * 0.45)
    ctx.close_path(); paper_ink(ctx, 2.6)


P = {
    "golu": {"shirt": True, "star": True, "shorts": True, "hair_front": golu_front, "head": 46, "seed": 1},
    "mishti": {"dress": 22, "flare": 26, "dots": True, "hair_back": mishti_back, "hair_front": mishti_front,
               "head": 44, "k": 0.96, "seed": 2},
    "toto": {"shirt": True, "stripe": True, "shorts": True, "hair_front": toto_front, "head": 42, "k": 0.6,
             "seed": 3},
    "dadi": {"dress": 88, "flare": 18, "saree": True, "hair_back": dadi_back, "hair_front": dadi_front,
             "glasses": True, "stick": True, "head": 44, "k": 1.02, "seed": 4},
    "papa": {"shirt": True, "kurta": True, "long": 34, "hair_front": papa_front, "face_extra": mustache,
             "head": 44, "k": 1.22, "seed": 6},
    "mummy": {"dress": 88, "flare": 20, "saree": True, "hair_back": mummy_back, "hair_front": mummy_front,
              "head": 43, "k": 1.12, "seed": 7},
    "masterji": {"shirt": True, "bowtie": True, "long": 10, "hair_front": masterji_front, "glasses": True,
                 "glasses_size": 1.15, "head": 46, "k": 1.18, "seed": 8},
    "lala": {"shirt": True, "belly": True, "kurta": True, "wide": 1.3, "long": 20, "hair_front": lala_front,
             "face_extra": lambda c, ex, hy, hr, st: mustache(c, ex, hy, hr, st, big=True), "head": 48,
             "k": 1.12, "seed": 9},
    "kisan": {"shirt": True, "kurta": True, "long": 30, "hair_front": kisan_front, "face_extra": beard,
              "head": 44, "k": 1.18, "seed": 10},
    "doctor": {"shirt": True, "coat": True, "long": 44,
               "hair_back": lambda c, x, y, r, t: ponytail_back(c, x, y, r, t),
               "hair_front": straight_fringe, "head": 43, "k": 1.12, "seed": 11},
    "chintu": {"shirt": True, "shorts": True, "hair_front": messy_hair, "glasses": True, "square_glasses": True,
               "glasses_size": 1.25, "head": 45, "k": 0.98, "seed": 12},
    "pinky": {"shirt": True, "stripe": True, "shorts": True,
              "hair_back": lambda c, x, y, r, t: ponytail_back(c, x, y, r, t, high=True),
              "hair_front": straight_fringe, "head": 44, "k": 0.96, "seed": 13},
    "bablu": {"shirt": True, "belly": True, "shorts": True, "wide": 1.2, "hair_front": bablu_front,
              "head": 50, "k": 0.95, "seed": 14},
}


def draw_moti(ctx, st):
    """Moti the dog: line-art pup with floppy ears and a wagging tail."""
    t = st.get("t", 0.0)
    a = st.get("action", "idle")
    talk = st.get("talk", 0.0)
    hop = -abs(math.sin(t * 8)) * 12 if (a in ("jump", "dance") or talk > 0.2) else 0
    walk = a == "walk"
    ctx.save(); ctx.translate(0, hop)
    for i, lx in enumerate((-30, -18, 20, 32)):        # legs
        sw = math.sin(t * 10 + i) * 6 if walk else 0
        ctx.move_to(lx, -40); ctx.line_to(lx + sw, -2); ink(ctx)
        ellipse(ctx, lx + sw + 3, -2, 6, 3.5); paper_ink(ctx, 2.2)
    wag = math.sin(t * (14 if talk > 0 or a != "idle" else 6)) * 0.5
    ctx.save(); ctx.translate(-42, -58); ctx.rotate(-0.8 + wag)   # tail
    ctx.move_to(0, 0); ctx.curve_to(-6, -14, -2, -26, 6, -32); ink(ctx, 3.4); ctx.restore()
    ellipse(ctx, 0, -55, 46, 22); paper_ink(ctx)                 # body
    ellipse(ctx, -12, -60, 12, 8); ink(ctx, 2)                   # spot
    ctx.save(); ctx.translate(48, -82)                            # head
    wobble_circle(ctx, 0, 0, 24, seed=3); paper_ink(ctx)
    ctx.move_to(-14, -16); ctx.curve_to(-30, -14, -32, 10, -20, 16); ctx.curve_to(-16, 6, -12, -6, -14, -16)
    paper_ink(ctx, 2.6)                                            # floppy ear
    ellipse(ctx, 24, 4, 7, 5.5); ctx.set_source_rgb(*ink_col()); ctx.fill()   # nose
    blink = st.get("blink", False)
    if blink:
        ctx.move_to(4, -6); ctx.line_to(12, -6); ink(ctx, 2.4)
    else:
        ellipse(ctx, 8, -6, 3.6, 4.2); ctx.set_source_rgb(*ink_col()); ctx.fill()
    op = 4 + talk * 12
    ctx.move_to(10, 12); ctx.curve_to(16, 12 + op, 26, 12 + op, 28, 10); ink(ctx, 2.4)
    if talk > 0.3 or st.get("emotion") in ("happy", "laughing"):
        ctx.move_to(18, 13 + op * 0.6); ctx.curve_to(18, 24 + op * 0.4, 26, 24 + op * 0.4, 25, 12 + op * 0.4)
        paper_ink(ctx, 2)                                          # tongue
    ctx.restore()
    ctx.restore()


def _mk(name):
    def draw(ctx, st):
        if name in ("dadi", "lala", "kisan", "masterji") and st.get("action") in ("jump",):
            st = dict(st, action="wave")
        draw_stick(ctx, st, P[name])
    return draw


CAST_LINE = {
    "golu": {"draw": _mk("golu"), "height": 280, "scale": 1.0},
    "mishti": {"draw": _mk("mishti"), "height": 270, "scale": 1.0},
    "toto": {"draw": _mk("toto"), "height": 190, "scale": 1.0},
    "dadi": {"draw": _mk("dadi"), "height": 290, "scale": 1.0},
    "papa": {"draw": _mk("papa"), "height": 330, "scale": 1.0},
    "mummy": {"draw": _mk("mummy"), "height": 310, "scale": 1.0},
    "masterji": {"draw": _mk("masterji"), "height": 325, "scale": 1.0},
    "lala": {"draw": _mk("lala"), "height": 315, "scale": 1.0},
    "kisan": {"draw": _mk("kisan"), "height": 335, "scale": 1.0},
    "doctor": {"draw": _mk("doctor"), "height": 310, "scale": 1.0},
    "chintu": {"draw": _mk("chintu"), "height": 280, "scale": 1.0},
    "pinky": {"draw": _mk("pinky"), "height": 280, "scale": 1.0},
    "bablu": {"draw": _mk("bablu"), "height": 280, "scale": 1.0},
    "moti": {"draw": draw_moti, "height": 125, "scale": 1.0},
}
