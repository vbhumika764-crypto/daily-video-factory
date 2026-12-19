"""
Drawing basics: paper, pencil-ink strokes that "draw themselves on",
handwritten text and a library of doodle icons.
Everything is cairo vector, so it stays crisp at 1080p.
"""
import math
import random

INK = (0.16, 0.16, 0.18)
PAPER = (0.985, 0.978, 0.962)
GREY = (0.62, 0.64, 0.67)
HAND = "Patrick Hand"
HAND_BOLD = "Kalam"


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def tint(c, k=0.85):
    """Mix a colour with white (k = how much white)."""
    return tuple(v + (1 - v) * k for v in c)


def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def ease_back(p):
    p = max(0.0, min(1.0, p))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


# ------------------------------------------------------------------ paper
def paper(ctx, w, h, seed=0):
    ctx.set_source_rgb(*PAPER)
    ctx.paint()
    rnd = random.Random(seed)
    ctx.set_line_width(1)
    for _ in range(int(w * h / 9000)):                 # faint paper fibres
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        a = rnd.uniform(0, math.pi)
        l_ = rnd.uniform(4, 14)
        ctx.move_to(x, y)
        ctx.line_to(x + math.cos(a) * l_, y + math.sin(a) * l_)
        ctx.set_source_rgba(0.5, 0.45, 0.35, rnd.uniform(0.03, 0.07))
        ctx.stroke()


# ------------------------------------------------------------------ draw-on strokes
def _path_len(ctx):
    total, last, first = 0.0, None, None
    for kind, pts in ctx.copy_path_flat():
        if kind == 0:                      # MOVE_TO
            last = first = pts
        elif kind == 1 and last:           # LINE_TO
            total += math.hypot(pts[0] - last[0], pts[1] - last[1])
            last = pts
        elif kind == 3 and last and first:  # CLOSE_PATH
            total += math.hypot(first[0] - last[0], first[1] - last[1])
            last = first
    return max(total, 1.0)


def stroke_on(ctx, p, color=INK, lw=5.0, alpha=1.0):
    """Stroke the current path, showing only the first p (0..1) of its length."""
    if p <= 0:
        ctx.new_path()
        return
    ctx.set_line_width(lw)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_source_rgba(*color, alpha)
    if p < 1:
        L = _path_len(ctx)
        ctx.set_dash([L * p, L + 10])
    ctx.stroke()
    ctx.set_dash([])


def fill_now(ctx, color, alpha=1.0):
    ctx.set_source_rgba(*color, alpha)
    ctx.fill()


def wobble_circle(ctx, x, y, r, seed=0, amt=0.025):
    n = 48
    for i in range(n + 1):
        a = -math.pi / 2 + i / n * 2 * math.pi
        rr = r * (1 + amt * math.sin(a * 3 + seed) + amt * 0.6 * math.sin(a * 5 + seed * 2))
        (ctx.move_to if i == 0 else ctx.line_to)(x + math.cos(a) * rr, y + math.sin(a) * rr)
    ctx.close_path()


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


# ------------------------------------------------------------------ text
def _font(ctx, size, bold=True):
    ctx.select_font_face(HAND_BOLD if bold else HAND, 0, 0)
    ctx.set_font_size(size)


def parse_marked(text):
    """'You are *not* behind' -> [('You are ', False), ('not', True), (' behind', False)]"""
    parts, hot, cur = [], False, ""
    for ch in text:
        if ch == "*":
            if cur:
                parts.append((cur, hot))
            cur, hot = "", not hot
        else:
            cur += ch
    if cur:
        parts.append((cur, hot))
    return parts


def wrap(ctx, text, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if ctx.text_extents(t.replace("*", ""))[4] > max_w and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    # keep *marks* balanced per line
    out, open_ = [], False
    for ln in lines:
        s = ("*" if open_ else "") + ln
        if s.count("*") % 2 == 1:
            s += "*"
            open_ = True
        else:
            open_ = False
        out.append(s)
    return out


def hand_text(ctx, text, cx, cy, size, p=1.0, hot=(0.9, 0.3, 0.2), max_w=1500,
              color=INK, bold=True, align="center"):
    """Handwritten text written on letter by letter (p 0..1). *word* = highlighted."""
    _font(ctx, size, bold)
    lines = wrap(ctx, text, max_w)
    lh = size * 1.12
    total_chars = sum(len(l.replace("*", "")) for l in lines)
    show = int(round(total_chars * max(0.0, min(1.0, p))))
    y = cy - (len(lines) - 1) * lh / 2 + size * 0.35
    shown = 0
    for ln in lines:
        parts = parse_marked(ln)
        width = sum(ctx.text_extents(t)[4] for t, _ in parts)
        x = cx - width / 2 if align == "center" else cx
        for t, is_hot in parts:
            n = max(0, min(len(t), show - shown))
            seg = t[:n]
            adv = ctx.text_extents(t)[4]
            if seg:
                ctx.move_to(x, y)
                ctx.set_source_rgb(*(hot if is_hot else color))
                ctx.show_text(seg)
                if is_hot and n == len(t):                 # scribble underline
                    ux = x + 4
                    ctx.move_to(ux, y + size * 0.16)
                    ctx.curve_to(ux + adv * 0.3, y + size * 0.24, ux + adv * 0.7, y + size * 0.1,
                                 x + adv - 2, y + size * 0.2)
                    stroke_on(ctx, 1.0, hot, max(3, size * 0.06))
            shown += len(t)
            x += adv
        y += lh
    return len(lines) * lh


# ------------------------------------------------------------------ doodle icons
# Every icon draws in a box about 200x200 centred on (0,0).
# draw(ctx) builds the line path; accent(ctx) (optional) adds a colour fill.
def _phone(c):
    rrect(c, -48, -88, 96, 176, 16)
    c.move_to(-14, 70); c.line_to(14, 70)
    c.move_to(-36, -66); c.line_to(36, -66); c.line_to(36, 56); c.line_to(-36, 56); c.close_path()


def _phone_acc(c):
    c.rectangle(-36, -66, 72, 122)


def _laptop(c):
    rrect(c, -80, -70, 160, 105, 8)
    c.move_to(-108, 50); c.line_to(108, 50); c.line_to(92, 70); c.line_to(-92, 70); c.close_path()


def _laptop_acc(c):
    c.rectangle(-66, -58, 132, 80)


def _clock(c):
    wobble_circle(c, 0, 0, 82, seed=2)
    c.move_to(0, 0); c.line_to(0, -52)
    c.move_to(0, 0); c.line_to(38, 18)
    for i in range(12):
        a = i * math.pi / 6
        c.move_to(math.cos(a) * 70, math.sin(a) * 70); c.line_to(math.cos(a) * 78, math.sin(a) * 78)


def _alarm(c):
    _clock(c)
    c.move_to(-60, -62); c.curve_to(-90, -100, -40, -110, -30, -80)
    c.move_to(60, -62); c.curve_to(90, -100, 40, -110, 30, -80)
    c.move_to(-50, 66); c.line_to(-66, 90); c.move_to(50, 66); c.line_to(66, 90)


def _brain(c):
    c.move_to(0, -70)
    c.curve_to(-40, -95, -95, -60, -80, -20)
    c.curve_to(-110, 10, -80, 60, -40, 55)
    c.curve_to(-25, 85, 15, 80, 20, 55)
    c.curve_to(70, 75, 110, 20, 80, -10)
    c.curve_to(100, -60, 40, -95, 0, -70)
    c.move_to(0, -70); c.curve_to(-10, -30, 15, 0, 0, 55)
    c.move_to(-60, -30); c.curve_to(-40, -20, -40, 0, -55, 10)
    c.move_to(55, -35); c.curve_to(35, -20, 40, 5, 60, 15)


def _battery(c):
    rrect(c, -90, -45, 170, 90, 12)
    c.rectangle(80, -18, 16, 36)


def _battery_low_acc(c):
    c.rectangle(-78, -33, 36, 66)


def _battery_full_acc(c):
    c.rectangle(-78, -33, 146, 66)


def _calendar(c):
    rrect(c, -80, -70, 160, 150, 10)
    c.move_to(-80, -30); c.line_to(80, -30)
    c.move_to(-40, -88); c.line_to(-40, -55); c.move_to(40, -88); c.line_to(40, -55)
    for r in range(3):
        for k in range(4):
            x, y = -58 + k * 38, -8 + r * 30
            c.move_to(x, y); c.line_to(x + 16, y)


def _money(c):
    rrect(c, -100, -55, 200, 110, 10)
    wobble_circle(c, 0, 0, 32, seed=4)
    c.move_to(10, -16); c.curve_to(-14, -24, -18, 2, 0, 0); c.curve_to(18, 2, 14, 26, -12, 16)
    c.move_to(0, -26); c.line_to(0, 26)


def _money_acc(c):
    rrect(c, -100, -55, 200, 110, 10)


def _book(c):
    c.move_to(0, -60); c.curve_to(-40, -80, -80, -70, -100, -60); c.line_to(-100, 70)
    c.curve_to(-80, 60, -40, 50, 0, 70); c.curve_to(40, 50, 80, 60, 100, 70); c.line_to(100, -60)
    c.curve_to(80, -70, 40, -80, 0, -60); c.line_to(0, 70)
    for i in range(3):
        c.move_to(-80, -35 + i * 25); c.line_to(-20, -40 + i * 25)


def _bulb(c):
    c.move_to(-24, 40)
    c.curve_to(-30, 10, -70, -10, -62, -50)
    c.curve_to(-54, -100, 54, -100, 62, -50)
    c.curve_to(70, -10, 30, 10, 24, 40)
    c.close_path()
    c.move_to(-22, 54); c.line_to(22, 54); c.move_to(-16, 68); c.line_to(16, 68)
    c.move_to(-10, 40); c.line_to(-8, -10); c.line_to(8, -10); c.line_to(10, 40)
    for a in (-2.4, -1.9, -1.57, -1.2, -0.7):
        c.move_to(math.cos(a) * 92, -40 + math.sin(a) * 92); c.line_to(math.cos(a) * 112, -40 + math.sin(a) * 112)


def _bulb_acc(c):
    c.move_to(-24, 40); c.curve_to(-30, 10, -70, -10, -62, -50)
    c.curve_to(-54, -100, 54, -100, 62, -50); c.curve_to(70, -10, 30, 10, 24, 40); c.close_path()


def _mountain(c):
    c.move_to(-110, 80); c.line_to(-30, -40); c.line_to(0, -5); c.line_to(40, -70); c.line_to(110, 80); c.close_path()
    c.move_to(40, -70); c.line_to(40, -110); c.line_to(72, -98); c.line_to(40, -88)
    c.move_to(18, -36); c.line_to(32, -28); c.line_to(44, -40); c.line_to(58, -30)


def _flag_acc(c):
    c.move_to(40, -110); c.line_to(72, -98); c.line_to(40, -88); c.close_path()


def _heart(c):
    c.move_to(0, 70)
    c.curve_to(-120, -10, -70, -100, 0, -45)
    c.curve_to(70, -100, 120, -10, 0, 70)
    c.close_path()


def _trophy(c):
    c.move_to(-50, -70); c.line_to(50, -70); c.curve_to(50, 10, 20, 20, 0, 22)
    c.curve_to(-20, 20, -50, 10, -50, -70)
    c.move_to(-50, -50); c.curve_to(-90, -50, -80, 0, -40, 0)
    c.move_to(50, -50); c.curve_to(90, -50, 80, 0, 40, 0)
    c.move_to(0, 22); c.line_to(0, 50)
    c.rectangle(-36, 50, 72, 24)


def _trophy_acc(c):
    c.move_to(-50, -70); c.line_to(50, -70); c.curve_to(50, 10, 20, 20, 0, 22)
    c.curve_to(-20, 20, -50, 10, -50, -70); c.close_path()


def _coffee(c):
    c.move_to(-60, -30); c.line_to(-50, 70); c.line_to(40, 70); c.line_to(50, -30); c.close_path()
    c.move_to(48, -10); c.curve_to(95, -10, 95, 45, 44, 42)
    for k in (-25, 0, 25):
        c.move_to(k, -45); c.curve_to(k - 12, -60, k + 12, -72, k, -90)


def _bed(c):
    c.move_to(-110, 60); c.line_to(-110, -30); c.move_to(-110, 20); c.line_to(110, 20); c.line_to(110, 60)
    c.move_to(-110, 40); c.line_to(110, 40)
    rrect(c, -100, -8, 50, 26, 10)
    c.move_to(-40, 20); c.curve_to(-30, -20, 90, -20, 105, 20)


def _dumbbell(c):
    c.move_to(-60, 0); c.line_to(60, 0)
    rrect(c, -95, -40, 22, 80, 6); rrect(c, -72, -30, 14, 60, 4)
    rrect(c, 73, -40, 22, 80, 6); rrect(c, 58, -30, 14, 60, 4)


def _chart_up(c):
    c.move_to(-100, -90); c.line_to(-100, 80); c.line_to(110, 80)
    c.move_to(-80, 50); c.line_to(-30, 10); c.line_to(10, 30); c.line_to(80, -60)
    c.move_to(55, -62); c.line_to(82, -63); c.line_to(80, -36)


def _chart_down(c):
    c.move_to(-100, -90); c.line_to(-100, 80); c.line_to(110, 80)
    c.move_to(-80, -60); c.line_to(-30, -20); c.line_to(10, -40); c.line_to(80, 50)
    c.move_to(55, 52); c.line_to(82, 53); c.line_to(80, 26)


def _chain(c):
    for i in range(3):
        x = -70 + i * 60
        rrect(c, x - 36, -22, 72, 44, 22)


def _hourglass(c):
    c.move_to(-55, -85); c.line_to(55, -85); c.move_to(-55, 85); c.line_to(55, 85)
    c.move_to(-45, -85); c.curve_to(-45, -20, -8, -10, -8, 0); c.curve_to(-8, 10, -45, 20, -45, 85)
    c.move_to(45, -85); c.curve_to(45, -20, 8, -10, 8, 0); c.curve_to(8, 10, 45, 20, 45, 85)


def _hourglass_acc(c):
    c.move_to(-40, 85); c.curve_to(-30, 50, 30, 50, 40, 85); c.close_path()
    c.move_to(-30, -40); c.line_to(30, -40); c.line_to(0, -8); c.close_path()


def _target(c):
    for r in (85, 58, 30):
        wobble_circle(c, 0, 0, r, seed=r)
    c.move_to(0, 0); c.line_to(90, -90); c.move_to(70, -92); c.line_to(90, -90); c.line_to(92, -70)


def _target_acc(c):
    wobble_circle(c, 0, 0, 30, seed=30)


def _question(c):
    c.move_to(-40, -40); c.curve_to(-40, -100, 50, -100, 45, -45)
    c.curve_to(40, -10, 0, -10, 0, 25)
    wobble_circle(c, 0, 60, 7, seed=1)


def _cloud(c):
    c.move_to(-80, 20); c.curve_to(-120, 20, -110, -40, -70, -30); c.curve_to(-60, -80, 10, -80, 15, -40)
    c.curve_to(40, -70, 100, -50, 85, -5); c.curve_to(110, 10, 100, 30, 80, 30); c.line_to(-80, 30)
    for x in (-50, -10, 30, 70):
        c.move_to(x, 50); c.line_to(x - 10, 80)


def _sun(c):
    wobble_circle(c, 0, 0, 45, seed=3)
    for i in range(10):
        a = i * math.pi / 5
        c.move_to(math.cos(a) * 62, math.sin(a) * 62); c.line_to(math.cos(a) * 88, math.sin(a) * 88)


def _sun_acc(c):
    wobble_circle(c, 0, 0, 45, seed=3)


def _house(c):
    c.move_to(-90, -10); c.line_to(0, -90); c.line_to(90, -10)
    c.move_to(-70, -26); c.line_to(-70, 80); c.line_to(70, 80); c.line_to(70, -26)
    c.rectangle(-20, 20, 40, 60)
    c.rectangle(25, -20, 30, 28)


def _door(c):
    c.move_to(-60, 90); c.line_to(-60, -90); c.line_to(60, -90); c.line_to(60, 90)
    c.move_to(-60, -90); c.line_to(20, -70); c.line_to(20, 105); c.line_to(-60, 90)
    wobble_circle(c, 5, 10, 6, seed=1)


def _notebook(c):
    rrect(c, -70, -90, 140, 180, 8)
    for i in range(5):
        c.move_to(-45, -50 + i * 30); c.line_to(50, -50 + i * 30)
    for i in range(5):
        wobble_circle(c, -70, -70 + i * 36, 7, seed=i)


def _plant(c):
    c.move_to(-50, 20); c.line_to(-38, 90); c.line_to(38, 90); c.line_to(50, 20); c.close_path()
    c.move_to(0, 20); c.curve_to(-5, -20, 5, -50, 0, -80)
    c.move_to(0, -20); c.curve_to(-60, -30, -70, -80, -50, -90); c.curve_to(-20, -80, -5, -50, 0, -20)
    c.move_to(0, -45); c.curve_to(50, -55, 70, -100, 50, -110); c.curve_to(20, -100, 2, -70, 0, -45)


def _plant_acc(c):
    c.move_to(0, -20); c.curve_to(-60, -30, -70, -80, -50, -90); c.curve_to(-20, -80, -5, -50, 0, -20)
    c.move_to(0, -45); c.curve_to(50, -55, 70, -100, 50, -110); c.curve_to(20, -100, 2, -70, 0, -45)


def _scale(c):
    c.move_to(0, -90); c.line_to(0, 80); c.move_to(-50, 80); c.line_to(50, 80)
    c.move_to(-90, -60); c.line_to(90, -60)
    c.move_to(-90, -60); c.line_to(-110, 10); c.line_to(-70, 10); c.close_path()
    c.move_to(90, -60); c.line_to(70, 10); c.line_to(110, 10); c.close_path()


def _stairs(c):
    c.move_to(-100, 90)
    for i in range(5):
        c.line_to(-100 + i * 40, 90 - (i + 1) * 36)
        c.line_to(-60 + i * 40, 90 - (i + 1) * 36)
    c.line_to(100, 90); c.close_path()


def _key(c):
    wobble_circle(c, -60, 0, 32, seed=2)
    c.move_to(-28, 0); c.line_to(100, 0); c.move_to(70, 0); c.line_to(70, 28); c.move_to(90, 0); c.line_to(90, 22)


def _lock(c):
    rrect(c, -60, -10, 120, 100, 12)
    c.move_to(-38, -10); c.line_to(-38, -45); c.curve_to(-38, -100, 38, -100, 38, -45); c.line_to(38, -10)
    wobble_circle(c, 0, 30, 10, seed=1); c.move_to(0, 40); c.line_to(0, 62)


def _gift(c):
    c.rectangle(-75, -20, 150, 100); c.rectangle(-85, -50, 170, 30)
    c.move_to(0, -50); c.line_to(0, 80)
    c.move_to(0, -50); c.curve_to(-60, -100, -70, -40, 0, -50); c.curve_to(60, -100, 70, -40, 0, -50)


def _gift_acc(c):
    c.rectangle(-75, -20, 150, 100)


def _compass(c):
    wobble_circle(c, 0, 0, 85, seed=5)
    c.move_to(0, -60); c.line_to(18, 0); c.line_to(0, 60); c.line_to(-18, 0); c.close_path()
    c.move_to(-18, 0); c.line_to(18, 0)


def _compass_acc(c):
    c.move_to(0, -60); c.line_to(18, 0); c.line_to(-18, 0); c.close_path()


def _signpost(c):
    c.move_to(0, 95); c.line_to(0, -90)
    c.move_to(0, -70); c.line_to(80, -70); c.line_to(100, -52); c.line_to(80, -34); c.line_to(0, -34)
    c.move_to(0, -20); c.line_to(-80, -20); c.line_to(-100, -2); c.line_to(-80, 16); c.line_to(0, 16)


def _social(c):
    rrect(c, -48, -88, 96, 176, 16)
    _heart_small(c, -10, -10)
    c.move_to(-28, 40); c.line_to(28, 40)


def _heart_small(c, x, y, s=0.32):
    c.move_to(x, y + 70 * s)
    c.curve_to(x - 120 * s, y - 10 * s, x - 70 * s, y - 100 * s, x, y - 45 * s)
    c.curve_to(x + 70 * s, y - 100 * s, x + 120 * s, y - 10 * s, x, y + 70 * s)
    c.close_path()


def _tv(c):
    rrect(c, -100, -70, 200, 130, 12)
    c.move_to(-40, -100); c.line_to(0, -70); c.line_to(40, -100)
    c.move_to(-60, 60); c.line_to(-70, 85); c.move_to(60, 60); c.line_to(70, 85)


def _zzz(c):
    for i, (x, y, s) in enumerate(((-50, 40, 30), (0, -10, 40), (55, -70, 50))):
        c.move_to(x - s / 2, y - s / 2); c.line_to(x + s / 2, y - s / 2); c.line_to(x - s / 2, y + s / 2)
        c.line_to(x + s / 2, y + s / 2)


def _check(c):
    wobble_circle(c, 0, 0, 80, seed=1)
    c.move_to(-40, 0); c.line_to(-10, 32); c.line_to(45, -35)


def _cross(c):
    wobble_circle(c, 0, 0, 80, seed=2)
    c.move_to(-35, -35); c.line_to(35, 35); c.move_to(35, -35); c.line_to(-35, 35)


def _seed(c):
    c.move_to(-100, 60); c.curve_to(-40, 40, 40, 40, 100, 60)
    c.move_to(0, 50); c.curve_to(-6, 20, 6, 0, 0, -20)
    c.move_to(0, 5); c.curve_to(-30, -5, -40, -30, -30, -40); c.curve_to(-10, -35, 0, -15, 0, 5)


def _people(c):
    for x in (-60, 0, 60):
        wobble_circle(c, x, -40, 22, seed=x)
        c.move_to(x, -18); c.line_to(x, 40); c.move_to(x - 25, 0); c.line_to(x + 25, 0)
        c.move_to(x, 40); c.line_to(x - 16, 80); c.move_to(x, 40); c.line_to(x + 16, 80)


def _mirror(c):
    c.save(); c.scale(0.75, 1.0); wobble_circle(c, 0, -10, 90, seed=6); c.restore()
    c.move_to(0, 80); c.line_to(0, 110); c.move_to(-35, 110); c.line_to(35, 110)
    c.move_to(-30, -60); c.line_to(-10, -80); c.move_to(-35, -35); c.line_to(5, -75)


def _fire(c):
    c.move_to(0, 85); c.curve_to(-90, 80, -70, -10, -30, -40); c.curve_to(-35, -5, -15, 0, -10, -20)
    c.curve_to(-20, -60, 10, -90, 20, -100); c.curve_to(15, -50, 80, -40, 60, 30); c.curve_to(55, 70, 30, 85, 0, 85)


def _fire_acc(c):
    _fire(c)


def _shield(c):
    c.move_to(0, -90); c.curve_to(40, -70, 70, -70, 85, -70); c.curve_to(85, 20, 50, 70, 0, 95)
    c.curve_to(-50, 70, -85, 20, -85, -70); c.curve_to(-70, -70, -40, -70, 0, -90); c.close_path()
    c.move_to(-35, 0); c.line_to(-8, 28); c.line_to(40, -30)


ICONS = {
    "phone": (_phone, _phone_acc), "laptop": (_laptop, _laptop_acc), "clock": (_clock, None),
    "alarm": (_alarm, None), "brain": (_brain, None), "battery_low": (_battery, _battery_low_acc),
    "battery_full": (_battery, _battery_full_acc), "calendar": (_calendar, None), "money": (_money, _money_acc),
    "book": (_book, None), "bulb": (_bulb, _bulb_acc), "mountain": (_mountain, _flag_acc),
    "heart": (_heart, _heart), "trophy": (_trophy, _trophy_acc), "coffee": (_coffee, None), "bed": (_bed, None),
    "dumbbell": (_dumbbell, None), "chart_up": (_chart_up, None), "chart_down": (_chart_down, None),
    "chain": (_chain, None), "hourglass": (_hourglass, _hourglass_acc), "target": (_target, _target_acc),
    "question": (_question, None), "cloud": (_cloud, None), "sun": (_sun, _sun_acc), "house": (_house, None),
    "door": (_door, None), "notebook": (_notebook, None), "plant": (_plant, _plant_acc), "scale": (_scale, None),
    "stairs": (_stairs, None), "key": (_key, None), "lock": (_lock, None), "gift": (_gift, _gift_acc),
    "compass": (_compass, _compass_acc), "signpost": (_signpost, None), "social": (_social, _phone_acc),
    "tv": (_tv, None), "zzz": (_zzz, None), "check": (_check, None), "cross": (_cross, None),
    "seed": (_seed, None), "people": (_people, None), "mirror": (_mirror, None), "fire": (_fire, _fire_acc),
    "shield": (_shield, None),
}

# accent colours per icon (soft)
ACCENT = {
    "phone": "#BFD7FF", "social": "#BFD7FF", "laptop": "#CFE3FF", "battery_low": "#FF6B6B",
    "battery_full": "#4CC38A", "money": "#BEEBC9", "bulb": "#FFE58A", "mountain": "#FF6B6B",
    "heart": "#FF7A7A", "trophy": "#FFD45C", "hourglass": "#F3C77A", "target": "#FF6B6B",
    "sun": "#FFD45C", "plant": "#7FD89A", "gift": "#FFC2D1", "compass": "#FF6B6B", "fire": "#FFB25C",
}


def draw_icon(ctx, name, x, y, scale, p=1.0, lw=5.5, color=INK):
    """Draw a doodle icon centred at x,y; p = draw-on progress (0..1)."""
    fn, acc = ICONS.get(name, ICONS["question"])
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    if acc and p >= 0.6:
        acc(ctx)
        fill_now(ctx, hexrgb(ACCENT.get(name, "#DDDDDD")), min(1.0, (p - 0.6) / 0.4) * 0.9)
    ctx.new_path()
    fn(ctx)
    stroke_on(ctx, min(1.0, p), color, lw / scale)
    ctx.restore()
