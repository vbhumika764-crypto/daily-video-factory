"""
Backgrounds, weather and props - all drawn with code.
World is 1280 x 720 logical units; characters stand on GROUND_Y.
"""
import math
import random
from .characters import rgb, fill_stroke, ellipse, rrect, OUT

W, H = 1280, 720
GROUND_Y = 640
LOCATIONS = ["forest", "park", "home", "school", "river", "village", "beach",
             "garden", "mountain", "playground", "market", "bedroom",
             "village_square", "farm", "pond", "shop", "clinic"]
INDOOR = ("home", "bedroom", "school", "clinic")
TIMES = ["day", "evening", "night"]

SKY = {
    "day": ("#7FD3FF", "#D8F3FF"),
    "evening": ("#FF9A6B", "#FFE1A8"),
    "night": ("#14204A", "#3A4F8F"),
}


def tint(c, tod):
    r, g, b = c
    if tod == "evening":
        return (min(1, r * 1.02 + 0.04), g * 0.9, b * 0.82)
    if tod == "night":
        return (r * 0.42 + 0.02, g * 0.45 + 0.03, b * 0.6 + 0.1)
    return c


def T(h, tod):
    return tint(rgb(h), tod)


def sky(ctx, tod, top=0, bottom=460, weather="clear"):
    import cairocffi as cairo
    a, b = SKY[tod]
    if weather in ("rain", "snow") and tod != "night":
        a, b = "#8FA3B8", "#CBD6E2"
    g = cairo.LinearGradient(0, top, 0, bottom)
    g.add_color_stop_rgb(0, *rgb(a))
    g.add_color_stop_rgb(1, *rgb(b))
    ctx.rectangle(0, top, W, bottom - top + 300)
    ctx.set_source(g)
    ctx.fill()
    if tod == "night":
        ellipse(ctx, 1080, 110, 48, 48)
        ctx.set_source_rgb(*rgb("#FFF6C8")); ctx.fill()
        ellipse(ctx, 1100, 98, 44, 44)
        ctx.set_source_rgb(*rgb(SKY["night"][0])); ctx.fill()
    elif weather not in ("rain", "snow"):
        col = "#FFE34D" if tod == "day" else "#FF7043"
        y = 110 if tod == "day" else 330
        for r_, al in ((95, 0.15), (75, 0.25)):
            ellipse(ctx, 1080, y, r_, r_); ctx.set_source_rgba(*rgb(col), al); ctx.fill()
        ellipse(ctx, 1080, y, 55, 55); ctx.set_source_rgb(*rgb(col)); ctx.fill()


def hills(ctx, tod, rnd, y=430, col="#8FD16A", amp=50, n=3):
    pts = [(x, y - amp * (0.5 + 0.5 * math.sin(x / (180 + n * 40) + rnd.random() * 6)))
           for x in range(-20, W + 60, 40)]
    ctx.move_to(-20, H)
    for p in pts:
        ctx.line_to(*p)
    ctx.line_to(W + 60, H)
    ctx.close_path()
    ctx.set_source_rgb(*T(col, tod))
    ctx.fill()


def ground(ctx, tod, col="#7CCB5B", y=520):
    ctx.rectangle(0, y, W, H - y)
    ctx.set_source_rgb(*T(col, tod))
    ctx.fill()


def round_tree(ctx, x, y, s, tod, leaf="#3FA34D", fruit=None, rnd=None):
    rrect(ctx, x - 12 * s, y - 90 * s, 24 * s, 92 * s, 8 * s)
    fill_stroke(ctx, T("#8B5A2B", tod), lw=3)
    for dx, dy, r in ((0, -150, 62), (-48, -115, 45), (48, -115, 45), (0, -100, 50)):
        ellipse(ctx, x + dx * s, y + dy * s, r * s, r * s)
        fill_stroke(ctx, T(leaf, tod), lw=3)
    if fruit and rnd:
        for _ in range(6):
            fx = x + rnd.uniform(-70, 70) * s
            fy = y + rnd.uniform(-180, -95) * s
            ellipse(ctx, fx, fy, 8 * s, 9 * s)
            fill_stroke(ctx, T(fruit, tod), lw=2)


def pine(ctx, x, y, s, tod):
    rrect(ctx, x - 9 * s, y - 40 * s, 18 * s, 42 * s, 4)
    fill_stroke(ctx, T("#7A4B24", tod), lw=3)
    for i in range(3):
        w = (70 - i * 16) * s
        yy = y - (40 + i * 45) * s
        ctx.move_to(x - w, yy)
        ctx.line_to(x, yy - 80 * s)
        ctx.line_to(x + w, yy)
        ctx.close_path()
        fill_stroke(ctx, T("#2F8F4E", tod), lw=3)


def palm(ctx, x, y, s, tod):
    ctx.move_to(x, y)
    ctx.curve_to(x + 10 * s, y - 80 * s, x - 10 * s, y - 160 * s, x + 20 * s, y - 220 * s)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(22 * s); ctx.stroke()
    ctx.move_to(x, y)
    ctx.curve_to(x + 10 * s, y - 80 * s, x - 10 * s, y - 160 * s, x + 20 * s, y - 220 * s)
    ctx.set_source_rgb(*T("#A0703C", tod)); ctx.set_line_width(16 * s); ctx.stroke()
    for a in (-2.6, -2.0, -1.2, -0.5, 0.1):
        ctx.save(); ctx.translate(x + 20 * s, y - 220 * s); ctx.rotate(a)
        ellipse(ctx, 60 * s, 0, 62 * s, 14 * s); fill_stroke(ctx, T("#3DAA55", tod), lw=3)
        ctx.restore()


def bush(ctx, x, y, s, tod, flowers=True, rnd=None):
    for dx, r in ((-30, 28), (0, 36), (32, 28)):
        ellipse(ctx, x + dx * s, y - r * 0.7 * s, r * s, r * 0.85 * s)
        fill_stroke(ctx, T("#4DB85A", tod), lw=3)
    if flowers and rnd:
        for _ in range(4):
            flower(ctx, x + rnd.uniform(-45, 45) * s, y - rnd.uniform(15, 50) * s, 6 * s, tod,
                   rnd.choice(["#FF6B8B", "#FFD93D", "#FFFFFF", "#B47CFF"]))


def flower(ctx, x, y, r, tod, col):
    for i in range(5):
        a = i * 2 * math.pi / 5
        ellipse(ctx, x + math.cos(a) * r, y + math.sin(a) * r, r * 0.8, r * 0.8)
        ctx.set_source_rgb(*T(col, tod)); ctx.fill()
    ellipse(ctx, x, y, r * 0.6, r * 0.6); ctx.set_source_rgb(*T("#FFB300", tod)); ctx.fill()


def house(ctx, x, y, s, tod, wall="#FFD8A8", roof="#E15A4F", hut=False):
    w, h = 220 * s, 150 * s
    rrect(ctx, x - w / 2, y - h, w, h, 6)
    fill_stroke(ctx, T(wall, tod))
    if hut:
        ctx.move_to(x - w / 2 - 30 * s, y - h + 10)
        ctx.curve_to(x - w / 4, y - h - 110 * s, x + w / 4, y - h - 110 * s, x + w / 2 + 30 * s, y - h + 10)
        ctx.close_path()
        fill_stroke(ctx, T("#C9A04A", tod))
    else:
        ctx.move_to(x - w / 2 - 25 * s, y - h)
        ctx.line_to(x, y - h - 100 * s)
        ctx.line_to(x + w / 2 + 25 * s, y - h)
        ctx.close_path()
        fill_stroke(ctx, T(roof, tod))
    rrect(ctx, x - 25 * s, y - 85 * s, 50 * s, 85 * s, 6)
    fill_stroke(ctx, T("#8B5A2B", tod), lw=3)
    win = "#FFE98A" if tod == "night" else "#9EDCFF"
    for wx in (x - 75 * s, x + 45 * s):
        rrect(ctx, wx, y - 115 * s, 34 * s, 34 * s, 4)
        ctx.set_source_rgb(*rgb(win)) if tod == "night" else ctx.set_source_rgb(*T(win, tod))
        ctx.fill_preserve(); ctx.set_source_rgb(*OUT); ctx.set_line_width(3); ctx.stroke()


def fence(ctx, y, tod, x0=0, x1=W):
    for x in range(x0, x1, 46):
        ctx.move_to(x, y); ctx.line_to(x, y - 60); ctx.line_to(x + 14, y - 74)
        ctx.line_to(x + 28, y - 60); ctx.line_to(x + 28, y); ctx.close_path()
        fill_stroke(ctx, T("#FFF2DC", tod), lw=3)
    rrect(ctx, x0, y - 48, x1 - x0, 12, 3); fill_stroke(ctx, T("#FFF2DC", tod), lw=3)


def water(ctx, tod, y, col="#4FB3F0", y2=None):
    ctx.rectangle(0, y, W, (y2 or H) - y)
    ctx.set_source_rgb(*T(col, tod)); ctx.fill()


def room(ctx, tod, wall="#FFE7C2", floor="#D9A066", bed=False, board=False, clinic=False):
    ctx.rectangle(0, 0, W, 520); ctx.set_source_rgb(*rgb(wall) if tod != "night" else tint(rgb(wall), "evening")); ctx.fill()
    for x in range(0, W, 80):        # wallpaper stripes
        ctx.rectangle(x, 0, 30, 520); ctx.set_source_rgba(1, 1, 1, 0.18); ctx.fill()
    ctx.rectangle(0, 520, W, 200); ctx.set_source_rgb(*rgb(floor)); ctx.fill()
    for x in range(-200, W, 120):
        ctx.move_to(x, 720); ctx.line_to(x + 160, 520)
        ctx.set_source_rgba(0, 0, 0, 0.08); ctx.set_line_width(3); ctx.stroke()
    # window
    rrect(ctx, 840, 110, 260, 200, 10)
    ctx.set_source_rgb(*rgb(SKY[tod][0])); ctx.fill_preserve()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(970, 110); ctx.line_to(970, 310); ctx.move_to(840, 210); ctx.line_to(1100, 210); ctx.stroke()
    if tod == "night":
        ellipse(ctx, 1040, 160, 22, 22); ctx.set_source_rgb(*rgb("#FFF6C8")); ctx.fill()
    for cx in (800, 1110):           # curtains
        rrect(ctx, cx, 95, 50, 240, 20); fill_stroke(ctx, rgb("#FF8FAB"), lw=3)
    if clinic:
        rrect(ctx, 70, 400, 380, 70, 14); fill_stroke(ctx, rgb("#FFFFFF"))          # patient bed
        rrect(ctx, 80, 470, 16, 70, 4); fill_stroke(ctx, rgb("#9AA5B1"), lw=3)
        rrect(ctx, 424, 470, 16, 70, 4); fill_stroke(ctx, rgb("#9AA5B1"), lw=3)
        ellipse(ctx, 130, 396, 50, 20); fill_stroke(ctx, rgb("#FFFFFF"), lw=3)
        rrect(ctx, 560, 150, 170, 240, 8); fill_stroke(ctx, rgb("#FFFFFF"))         # medicine cabinet
        ctx.rectangle(630, 180, 30, 90); ctx.rectangle(600, 210, 90, 30)
        ctx.set_source_rgb(*rgb("#E8443A")); ctx.fill()
        ctx.move_to(560, 300); ctx.line_to(730, 300); ctx.set_source_rgb(*OUT); ctx.set_line_width(4); ctx.stroke()
        rrect(ctx, 200, 110, 150, 200, 6); fill_stroke(ctx, rgb("#FFFFFF"), lw=4)   # eye chart
        ctx.select_font_face("Poppins", 0, 1)
        ctx.set_source_rgb(*OUT)
        for k, (txt, sz) in enumerate((("E", 64), ("F P", 36), ("T O Z", 24), ("L P E D", 16))):
            ctx.set_font_size(sz)
            ext = ctx.text_extents(txt)
            ctx.move_to(275 - ext[2] / 2, 175 + k * 38)
            ctx.show_text(txt)
        return
    if board:
        rrect(ctx, 150, 90, 520, 260, 10); fill_stroke(ctx, rgb("#2F5D50"), lw=6)
        ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(4)
        ctx.move_to(200, 160); ctx.line_to(260, 160); ctx.move_to(230, 130); ctx.line_to(230, 190)
        ctx.move_to(320, 160); ctx.line_to(380, 160); ctx.move_to(320, 175); ctx.line_to(380, 175)
        ctx.stroke()
        ellipse(ctx, 520, 200, 50, 50); ctx.stroke()
        for i, c in enumerate(("#FF6B6B", "#FFD93D", "#6BCB77", "#4D96FF")):
            rrect(ctx, 100 + i * 70, 400, 60, 60, 8); fill_stroke(ctx, rgb(c), lw=3)
    elif bed:
        rrect(ctx, 80, 380, 420, 160, 20); fill_stroke(ctx, rgb("#8FB8FF"))
        rrect(ctx, 60, 300, 40, 240, 12); fill_stroke(ctx, rgb("#A0703C"))
        ellipse(ctx, 160, 390, 60, 28); fill_stroke(ctx, rgb("#FFFFFF"), lw=3)
        for i in range(5):
            ellipse(ctx, 220 + i * 55, 460, 8, 8); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    else:
        # sofa + frame + lamp
        rrect(ctx, 90, 380, 380, 150, 30); fill_stroke(ctx, rgb("#6EC6CA"))
        rrect(ctx, 120, 330, 320, 90, 30); fill_stroke(ctx, rgb("#5AB3B8"))
        rrect(ctx, 200, 130, 160, 120, 6); fill_stroke(ctx, rgb("#FFFFFF"), lw=5)
        ctx.move_to(215, 235); ctx.line_to(260, 180); ctx.line_to(290, 210); ctx.line_to(320, 160)
        ctx.line_to(345, 235); ctx.close_path(); ctx.set_source_rgb(*rgb("#8FD16A")); ctx.fill()
        rrect(ctx, 600, 360, 16, 170, 6); fill_stroke(ctx, rgb("#8B5A2B"), lw=3)
        ctx.move_to(560, 370); ctx.line_to(656, 370); ctx.line_to(630, 300); ctx.line_to(586, 300)
        ctx.close_path(); fill_stroke(ctx, rgb("#FFD166"), lw=3)


def draw_background(ctx, location, tod, seed, weather="clear"):
    rnd = random.Random(seed)
    L = location if location in LOCATIONS else "park"
    if L in INDOOR:
        room(ctx, tod, wall={"home": "#FFE7C2", "bedroom": "#E6DAFF", "school": "#FFF3C4", "clinic": "#E3F4FF"}[L],
             floor={"home": "#D9A066", "bedroom": "#C99A6E", "school": "#C8B08A", "clinic": "#B9C7D3"}[L],
             bed=(L == "bedroom"), board=(L == "school"), clinic=(L == "clinic"))
        return
    sky(ctx, tod, weather=weather)
    if L == "mountain":
        for i, (mx, mh, c) in enumerate(((200, 300, "#8E9BB5"), (620, 380, "#7A88A6"), (1020, 280, "#93A1BC"))):
            ctx.move_to(mx - 360, 520); ctx.line_to(mx, 520 - mh); ctx.line_to(mx + 360, 520); ctx.close_path()
            fill_stroke(ctx, T(c, tod), lw=3)
            ctx.move_to(mx - 70, 520 - mh + 70); ctx.line_to(mx, 520 - mh); ctx.line_to(mx + 70, 520 - mh + 70)
            ctx.line_to(mx + 25, 520 - mh + 55); ctx.line_to(mx, 520 - mh + 75); ctx.line_to(mx - 30, 520 - mh + 55)
            ctx.close_path(); ctx.set_source_rgb(*T("#FFFFFF", tod)); ctx.fill()
        ground(ctx, tod, "#86C96A", 500)
        for x in (90, 260, 1000, 1180):
            pine(ctx, x, 560 + rnd.uniform(-10, 10), 1.0, tod)
    elif L == "beach":
        water(ctx, tod, 400, "#3FA9E8", 500)
        ctx.rectangle(0, 400, W, 6); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.fill()
        ground(ctx, tod, "#F7DC9B", 500)
        ctx.move_to(0, 500)
        for x in range(0, W + 40, 40):
            ctx.line_to(x, 500 + 8 * math.sin(x / 30))
        ctx.line_to(W, 520); ctx.line_to(0, 520); ctx.close_path()
        ctx.set_source_rgb(*T("#FFFFFF", tod)); ctx.fill()
        palm(ctx, 110, 600, 1.1, tod); palm(ctx, 1170, 620, 1.0, tod)
        for _ in range(5):
            x = rnd.uniform(250, 1050)
            ellipse(ctx, x, rnd.uniform(560, 700), 10, 5); ctx.set_source_rgb(*T("#FF9AA2", tod)); ctx.fill()
    elif L == "river":
        hills(ctx, tod, rnd, 420, "#9BDA7A", 50)
        ground(ctx, tod, "#7CCB5B", 470)
        water(ctx, tod, 500, "#56B8F0", 570)
        ctx.rectangle(0, 500, W, 5); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.fill()
        ground(ctx, tod, "#8AD267", 570)
        for x in (100, 1180):
            round_tree(ctx, x, 480, 0.9, tod, rnd=rnd)
        for x in (300, 900):
            # lily pads
            ellipse(ctx, x, 535, 26, 9); ctx.set_source_rgb(*T("#3E9E4A", tod)); ctx.fill()
    elif L == "village_square":
        hills(ctx, tod, rnd, 430, "#A6DE86", 55)
        ground(ctx, tod, "#D9C08A", 500)
        house(ctx, 760, 500, 0.55, tod, wall="#F2C38B", hut=True)
        house(ctx, 1200, 500, 0.6, tod, wall="#EFC9A0", hut=True)
        # big banyan tree with platform (chabutra)
        ellipse(ctx, 360, 545, 230, 34); fill_stroke(ctx, T("#E8D9B5", tod))
        ctx.rectangle(130, 545, 460, 40); fill_stroke(ctx, T("#E8D9B5", tod))
        ellipse(ctx, 360, 545, 230, 34); fill_stroke(ctx, T("#F3E7C8", tod))
        rrect(ctx, 315, 300, 90, 250, 20); fill_stroke(ctx, T("#8B5A2B", tod))
        for dx in (-150, -95, 95, 150, -40, 45):
            ctx.move_to(360 + dx, 250); ctx.curve_to(360 + dx * 1.05, 360, 360 + dx, 430, 360 + dx * 0.95, 520)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(3); ctx.stroke()
        for dx, dy, r in ((-200, -10, 85), (-90, -60, 110), (40, -75, 115), (170, -20, 95), (-20, 20, 95),
                          (240, 40, 70), (-250, 50, 70)):
            ellipse(ctx, 360 + dx, 230 + dy, r, r * 0.8); fill_stroke(ctx, T("#3FA34D", tod), lw=3)
        # village well
        rrect(ctx, 930, 470, 150, 90, 6); fill_stroke(ctx, T("#C8925A", tod))
        for bx in range(940, 1080, 34):
            ctx.move_to(bx, 470); ctx.line_to(bx, 560); ctx.set_source_rgb(*OUT); ctx.set_line_width(2); ctx.stroke()
        ellipse(ctx, 1005, 470, 75, 16); fill_stroke(ctx, T("#5E6B78", tod))
        for px in (945, 1065):
            rrect(ctx, px - 6, 360, 12, 115, 4); fill_stroke(ctx, T("#8B5A2B", tod), lw=3)
        rrect(ctx, 930, 352, 150, 14, 4); fill_stroke(ctx, T("#8B5A2B", tod), lw=3)
        ctx.move_to(1005, 366); ctx.line_to(1005, 420); ctx.set_source_rgb(*OUT); ctx.set_line_width(2); ctx.stroke()
        rrect(ctx, 990, 420, 30, 26, 4); fill_stroke(ctx, T("#9AA5B1", tod), lw=3)
    elif L == "farm":
        hills(ctx, tod, rnd, 420, "#A6DE86", 50)
        ground(ctx, tod, "#B98E58", 470)
        house(ctx, 170, 470, 0.6, tod, wall="#F2C38B", hut=True)
        for k in range(9):                    # crop rows
            y = 490 + k * 26
            ctx.move_to(0, y); ctx.curve_to(400, y - 8, 900, y + 8, W, y)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(2.2); ctx.stroke()
            for x in range(30 + (k % 2) * 40, W, 80):
                for d in (-7, 0, 7):
                    ctx.move_to(x, y - 2); ctx.line_to(x + d, y - 16 - abs(d))
                ctx.set_source_rgb(*T("#3E9E4A", tod)); ctx.set_line_width(2.5); ctx.stroke()
        # scarecrow
        ctx.move_to(1080, 560); ctx.line_to(1080, 330); ctx.move_to(1010, 400); ctx.line_to(1150, 400)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(8); ctx.stroke()
        ctx.move_to(1040, 395); ctx.line_to(1120, 395); ctx.line_to(1110, 470); ctx.line_to(1050, 470); ctx.close_path()
        fill_stroke(ctx, T("#E8443A", tod), lw=3)
        ellipse(ctx, 1080, 320, 30, 28); fill_stroke(ctx, T("#F3D9A4", tod), lw=3)
        ctx.move_to(1040, 300); ctx.line_to(1120, 300); ctx.line_to(1080, 262); ctx.close_path()
        fill_stroke(ctx, T("#C9A04A", tod), lw=3)
        fence(ctx, 470, tod, 520, 900)
    elif L == "pond":
        hills(ctx, tod, rnd, 430, "#A6DE86", 55)
        ground(ctx, tod, "#7CCB5B", 480)
        ellipse(ctx, 640, 545, 470, 52); fill_stroke(ctx, T("#56B8F0", tod), lw=3)
        for x, y in ((420, 540), (760, 555), (900, 535)):
            ctx.move_to(x, y); ctx.arc(x, y, 20, 0.3, 2 * math.pi - 0.3); ctx.close_path()
            fill_stroke(ctx, T("#3E9E4A", tod), lw=2.5)
        flower(ctx, 760, 548, 6, tod, "#FF8FAB")
        for x in (190, 215, 240, 1060, 1085):        # reeds
            ctx.move_to(x, 560); ctx.curve_to(x - 4, 520, x + 2, 500, x, 470)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(3); ctx.stroke()
            ellipse(ctx, x, 470, 5, 14); fill_stroke(ctx, T("#8B5A2B", tod), lw=2)
        round_tree(ctx, 1170, 500, 1.0, tod, rnd=rnd)
        for x in (560, 640):                      # ducks
            ellipse(ctx, x, 530, 22, 12); fill_stroke(ctx, T("#FFFFFF", tod), lw=3)
            ellipse(ctx, x + 16, 514, 9, 9); fill_stroke(ctx, T("#FFFFFF", tod), lw=3)
            ctx.move_to(x + 24, 514); ctx.line_to(x + 34, 517); ctx.line_to(x + 24, 520)
            fill_stroke(ctx, T("#FFB020", tod), lw=2)
    elif L == "shop":
        ground(ctx, tod, "#D9C08A", 520)
        rrect(ctx, 240, 150, 800, 400, 8); fill_stroke(ctx, T("#F2C38B", tod))
        for i in range(10):                        # striped awning
            ctx.rectangle(220 + i * 84, 200, 84, 70)
            ctx.set_source_rgb(*T("#E8443A" if i % 2 else "#FFFFFF", tod)); ctx.fill()
        ctx.rectangle(220, 200, 840, 70); ctx.set_source_rgb(*OUT); ctx.set_line_width(3); ctx.stroke()
        for i in range(10):
            ctx.arc(262 + i * 84, 270, 42, 0, math.pi)
            ctx.set_source_rgb(*T("#E8443A" if i % 2 else "#FFFFFF", tod)); ctx.fill_preserve()
            ctx.set_source_rgb(*OUT); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx, 420, 120, 440, 64, 10); fill_stroke(ctx, T("#FFD23F", tod))
        ctx.select_font_face("Poppins", 0, 1); ctx.set_font_size(38); ctx.set_source_rgb(*OUT)
        ext = ctx.text_extents("LALA STORE")
        ctx.move_to(640 - ext[2] / 2, 166); ctx.show_text("LALA STORE")
        for row in range(2):                       # shelves with boxes
            y = 330 + row * 70
            ctx.rectangle(300, y + 50, 680, 8); fill_stroke(ctx, T("#8B5A2B", tod), lw=2)
            for k in range(9):
                rrect(ctx, 310 + k * 74, y + 10, 50, 40, 4)
                fill_stroke(ctx, T(rnd.choice(["#4D96FF", "#FF8C42", "#6BCB77", "#B47CFF"]), tod), lw=2.5)
        rrect(ctx, 260, 470, 760, 80, 6); fill_stroke(ctx, T("#C8925A", tod))     # counter
        for k in range(6):                         # jars
            x = 330 + k * 110
            rrect(ctx, x, 420, 56, 52, 10); fill_stroke(ctx, T("#E3F4FF", tod), lw=3)
            rrect(ctx, x + 6, 410, 44, 14, 4); fill_stroke(ctx, T("#E8443A", tod), lw=2.5)
            for b in range(4):
                ellipse(ctx, x + 14 + (b % 2) * 26, 440 + (b // 2) * 16, 7, 7)
                ctx.set_source_rgb(*T(["#FFB020", "#FF5E5E", "#8BD650"][k % 3], tod)); ctx.fill()
    else:
        hills(ctx, tod, rnd, 430, "#A6DE86", 60)
        hills(ctx, tod, rnd, 480, "#8FD16A", 40)
        ground(ctx, tod, {"forest": "#6CC04A", "market": "#E2C58F", "playground": "#86D06A"}.get(L, "#7CCB5B"), 520)
        if L == "forest":
            for i in range(7):
                x = 40 + i * 200 + rnd.uniform(-40, 40)
                (pine if i % 2 else round_tree)(ctx, x, 530 + rnd.uniform(-10, 8), rnd.uniform(0.9, 1.2), tod)
            for x in (220, 640, 1060):
                bush(ctx, x, 560, 0.9, tod, rnd=rnd)
            for _ in range(6):   # mushrooms
                x = rnd.uniform(50, 1230)
                y = rnd.uniform(600, 700)
                rrect(ctx, x - 5, y - 16, 10, 16, 3); fill_stroke(ctx, T("#FFF3E0", tod), lw=2)
                ctx.move_to(x - 16, y - 14); ctx.curve_to(x - 14, y - 34, x + 14, y - 34, x + 16, y - 14)
                ctx.close_path(); fill_stroke(ctx, T("#E8443A", tod), lw=2)
        elif L == "village":
            house(ctx, 230, 535, 0.9, tod, wall="#F2C38B", hut=True)
            house(ctx, 1020, 535, 0.85, tod, wall="#EFC9A0", hut=True)
            round_tree(ctx, 620, 530, 1.1, tod, fruit="#FFB020", rnd=rnd)
            ctx.move_to(520, H); ctx.curve_to(560, 600, 700, 560, 760, 520)
            ctx.line_to(820, 520); ctx.curve_to(780, 580, 760, 650, 760, H); ctx.close_path()
            ctx.set_source_rgb(*T("#D9B77A", tod)); ctx.fill()
        elif L == "market":
            for i, (c1, c2) in enumerate((("#FF6B6B", "#FFFFFF"), ("#4D96FF", "#FFFFFF"), ("#FFD93D", "#FF8C42"))):
                x = 80 + i * 420
                rrect(ctx, x, 380, 300, 150, 6); fill_stroke(ctx, T("#C8925A", tod))
                for k in range(6):
                    ctx.rectangle(x - 10 + k * 53, 330, 53, 50)
                    ctx.set_source_rgb(*T(c1 if k % 2 else c2, tod)); ctx.fill()
                ctx.rectangle(x - 10, 330, 320, 50); ctx.set_source_rgb(*OUT); ctx.set_line_width(3); ctx.stroke()
                for k in range(7):
                    ellipse(ctx, x + 30 + k * 40, 425, 15, 15)
                    fill_stroke(ctx, T(rnd.choice(["#FF5E5E", "#FFB020", "#8BD650", "#B25FFF"]), tod), lw=2)
        elif L == "playground":
            fence(ctx, 530, tod)
            # slide
            ctx.move_to(780, 540); ctx.line_to(800, 330); ctx.line_to(830, 330); ctx.line_to(810, 540)
            ctx.close_path(); fill_stroke(ctx, T("#4D96FF", tod), lw=3)
            ctx.move_to(830, 330); ctx.curve_to(900, 340, 960, 500, 1060, 530)
            ctx.line_to(1060, 545); ctx.curve_to(950, 520, 890, 360, 830, 350); ctx.close_path()
            fill_stroke(ctx, T("#FF6B6B", tod), lw=3)
            # swing
            ctx.set_source_rgb(*OUT); ctx.set_line_width(8)
            ctx.move_to(150, 540); ctx.line_to(220, 340); ctx.line_to(440, 340); ctx.line_to(510, 540); ctx.stroke()
            ctx.set_line_width(3)
            ctx.move_to(300, 340); ctx.line_to(300, 470); ctx.move_to(360, 340); ctx.line_to(360, 470); ctx.stroke()
            rrect(ctx, 285, 468, 90, 12, 4); fill_stroke(ctx, T("#FFD93D", tod), lw=3)
        elif L == "garden":
            fence(ctx, 530, tod)
            for x in range(40, W, 110):
                flower(ctx, x + rnd.uniform(-20, 20), 590 + rnd.uniform(-20, 40), 9, tod,
                       rnd.choice(["#FF6B8B", "#FFD93D", "#B47CFF", "#FF8C42"]))
            round_tree(ctx, 1120, 535, 1.0, tod, fruit="#FF5252", rnd=rnd)
        else:  # park
            round_tree(ctx, 120, 540, 1.15, tod, rnd=rnd)
            round_tree(ctx, 1150, 540, 1.0, tod, fruit="#FFB020", rnd=rnd)
            bush(ctx, 420, 540, 0.9, tod, rnd=rnd)
            bush(ctx, 860, 545, 0.8, tod, rnd=rnd)
            # bench
            rrect(ctx, 560, 470, 180, 16, 4); fill_stroke(ctx, T("#C8925A", tod), lw=3)
            rrect(ctx, 560, 500, 180, 14, 4); fill_stroke(ctx, T("#C8925A", tod), lw=3)
            for bx in (575, 715):
                rrect(ctx, bx, 500, 10, 40, 3); fill_stroke(ctx, T("#6B4423", tod), lw=2)
    # grass tufts in front
    if L not in ("beach",):
        ctx.set_line_width(3); ctx.set_line_cap(1)
        ctx.set_source_rgb(*T("#4FA83A", tod))
        for _ in range(40):
            x = rnd.uniform(0, W); y = rnd.uniform(560, 715)
            for d in (-6, 0, 6):
                ctx.move_to(x, y); ctx.line_to(x + d, y - 12 - abs(d)); ctx.stroke()


# --------------------------------------------------------- animated layer
def draw_ambient(ctx, location, tod, weather, t, seed):
    rnd = random.Random(seed + 7)
    indoor = location in INDOOR
    from .characters import STYLE
    if STYLE["mono"]:
        _ambient_line(ctx, indoor, weather, t, rnd, tod)
        return
    if not indoor:
        if tod == "night":
            for i in range(45):
                x = rnd.uniform(0, W); y = rnd.uniform(0, 330)
                a = 0.5 + 0.5 * math.sin(t * rnd.uniform(1.5, 4) + i)
                ellipse(ctx, x, y, 2.2, 2.2); ctx.set_source_rgba(1, 1, 0.85, a); ctx.fill()
            if location in ("forest", "garden", "park", "village", "river"):
                for i in range(14):
                    x = (rnd.uniform(0, W) + math.sin(t * 0.7 + i) * 40) % W
                    y = rnd.uniform(420, 640) + math.cos(t * 0.9 + i * 2) * 25
                    a = 0.4 + 0.6 * abs(math.sin(t * 2 + i))
                    ellipse(ctx, x, y, 9, 9); ctx.set_source_rgba(1, 1, 0.4, a * 0.3); ctx.fill()
                    ellipse(ctx, x, y, 3.5, 3.5); ctx.set_source_rgba(1, 1, 0.6, a); ctx.fill()
        else:
            for i in range(4):
                x = (rnd.uniform(0, W) + t * rnd.uniform(8, 18)) % (W + 300) - 150
                y = rnd.uniform(50, 230)
                s = rnd.uniform(0.7, 1.2)
                col = (1, 1, 1) if tod == "day" else (1, 0.85, 0.8)
                for dx, dy, r in ((0, 0, 40), (-40, 10, 30), (40, 10, 32), (15, -18, 30)):
                    ellipse(ctx, x + dx * s, y + dy * s, r * s, r * 0.85 * s)
                    ctx.set_source_rgb(*col); ctx.fill()
            if location in ("garden", "park", "forest"):
                for i in range(3):
                    x = (rnd.uniform(0, W) + t * 30 + math.sin(t + i) * 50) % W
                    y = 450 + math.sin(t * 1.3 + i * 2) * 60
                    f = abs(math.sin(t * 14 + i))
                    for s_ in (-1, 1):
                        ellipse(ctx, x + s_ * 7 * f, y, 7 * f + 1, 9)
                        ctx.set_source_rgb(*rgb(["#FF7AA2", "#FFC93C", "#9B6BFF"][i])); ctx.fill()
            # birds
            for i in range(2):
                x = (t * 60 + i * 400 + rnd.uniform(0, 300)) % (W + 200) - 100
                y = 150 + i * 40 + math.sin(t * 2 + i) * 10
                fl = math.sin(t * 10 + i) * 8
                ctx.move_to(x - 14, y - fl); ctx.curve_to(x - 7, y - 6, x - 3, y - 2, x, y)
                ctx.curve_to(x + 3, y - 2, x + 7, y - 6, x + 14, y - fl)
                ctx.set_source_rgb(*OUT); ctx.set_line_width(2.5); ctx.stroke()
        if location in ("river", "beach"):
            y0 = 520 if location == "river" else 430
            for i in range(10):
                x = (i * 140 + t * 25 + rnd.uniform(0, 100)) % W
                ctx.move_to(x, y0 + (i % 3) * 18); ctx.line_to(x + 30, y0 + (i % 3) * 18)
                ctx.set_source_rgba(1, 1, 1, 0.6); ctx.set_line_width(3); ctx.stroke()
    if weather == "rain":
        ctx.set_source_rgba(0.85, 0.92, 1, 0.65); ctx.set_line_width(2.5)
        for i in range(90):
            x = (rnd.uniform(0, W) + t * 120) % W
            y = (rnd.uniform(0, H) + t * 700 + i * 13) % H
            ctx.move_to(x, y); ctx.line_to(x - 6, y + 22); ctx.stroke()
    elif weather == "snow":
        for i in range(70):
            x = (rnd.uniform(0, W) + math.sin(t + i) * 20) % W
            y = (rnd.uniform(0, H) + t * 60) % H
            ellipse(ctx, x, y, 3.5, 3.5); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    elif weather == "wind":
        ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(3)
        for i in range(6):
            x = (t * 400 + i * 260) % (W + 300) - 150
            y = 200 + i * 60
            ctx.move_to(x, y); ctx.curve_to(x + 40, y - 10, x + 80, y + 10, x + 120, y); ctx.stroke()


# ------------------------------------------------------------------ props
PROPS = ["ball", "kite", "balloon", "mango", "apple", "book", "umbrella", "cake",
         "gift", "flower", "star", "treasure", "diya", "lunchbox", "toothbrush", "map"]
FLOATING = {"kite", "balloon", "star"}


def draw_prop(ctx, name, x, y, t, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if name == "ball":
        ctx.translate(0, -abs(math.sin(t * 3)) * 25)
        ellipse(ctx, 0, -22, 22, 22); fill_stroke(ctx, rgb("#FF5A5A"))
        ctx.move_to(-22, -22); ctx.curve_to(-8, -10, 8, -10, 22, -22)
        ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(5); ctx.stroke()
    elif name == "kite":
        ctx.translate(math.sin(t) * 25, math.cos(t * 1.3) * 12)
        ctx.move_to(0, -60); ctx.line_to(40, 0); ctx.line_to(0, 60); ctx.line_to(-40, 0); ctx.close_path()
        fill_stroke(ctx, rgb("#FFC93C"))
        ctx.move_to(0, -60); ctx.line_to(0, 60); ctx.move_to(-40, 0); ctx.line_to(40, 0)
        ctx.set_source_rgb(*rgb("#E8443A")); ctx.set_line_width(4); ctx.stroke()
        ctx.move_to(0, 60)
        for k in range(1, 6):
            ctx.line_to(math.sin(t * 3 + k) * 14, 60 + k * 22)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(2.5); ctx.stroke()
    elif name == "balloon":
        ctx.translate(math.sin(t * 1.4) * 8, math.sin(t * 2) * 6)
        for i, c in enumerate(("#FF6B8B", "#4D96FF", "#FFD93D")):
            bx = (i - 1) * 40
            ctx.move_to(bx, 0); ctx.curve_to(bx + 10, 40, bx - 10, 70, 0, 110)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(2); ctx.stroke()
            ellipse(ctx, bx, -30, 28, 34); fill_stroke(ctx, rgb(c), lw=3)
    elif name in ("mango", "apple"):
        ellipse(ctx, 0, -20, 20 if name == "apple" else 16, 20)
        fill_stroke(ctx, rgb("#FF4D4D" if name == "apple" else "#FFB020"))
        ellipse(ctx, 10, -44, 10, 5, -0.5); fill_stroke(ctx, rgb("#4CAF50"), lw=2)
    elif name == "book":
        rrect(ctx, -34, -50, 68, 50, 4); fill_stroke(ctx, rgb("#4D96FF"))
        ctx.rectangle(-28, -44, 56, 6); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    elif name == "umbrella":
        ctx.move_to(-70, -120); ctx.curve_to(-60, -200, 60, -200, 70, -120); ctx.close_path()
        fill_stroke(ctx, rgb("#FF5A8A"))
        ctx.move_to(0, -170); ctx.line_to(0, -20); ctx.curve_to(0, -5, 18, -5, 18, -20)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(5); ctx.stroke()
    elif name == "cake":
        rrect(ctx, -50, -60, 100, 60, 8); fill_stroke(ctx, rgb("#FFB3C7"))
        rrect(ctx, -50, -66, 100, 18, 8); fill_stroke(ctx, rgb("#FFFFFF"), lw=3)
        for k in (-25, 0, 25):
            rrect(ctx, k - 4, -95, 8, 28, 3); fill_stroke(ctx, rgb("#7FD3FF"), lw=2)
            ellipse(ctx, k, -103 + math.sin(t * 12 + k) * 1.5, 5, 8); ctx.set_source_rgb(*rgb("#FFB000")); ctx.fill()
    elif name == "gift":
        rrect(ctx, -40, -70, 80, 70, 6); fill_stroke(ctx, rgb("#9B6BD3"))
        ctx.rectangle(-8, -70, 16, 70); ctx.set_source_rgb(*rgb("#FFD93D")); ctx.fill()
        for s_ in (-1, 1):
            ellipse(ctx, s_ * 16, -80, 16, 10, s_ * 0.4); fill_stroke(ctx, rgb("#FFD93D"), lw=3)
    elif name == "flower":
        ctx.move_to(0, 0); ctx.line_to(0, -60); ctx.set_source_rgb(*rgb("#3E9E4A")); ctx.set_line_width(5); ctx.stroke()
        flower(ctx, 0, -70, 14, "day", "#FF6B8B")
    elif name == "star":
        ctx.rotate(math.sin(t * 2) * 0.2)
        sc = 1 + 0.08 * math.sin(t * 5)
        ctx.scale(sc, sc)
        for k in range(10):
            r_ = 40 if k % 2 == 0 else 17
            a = -math.pi / 2 + k * math.pi / 5
            (ctx.move_to if k == 0 else ctx.line_to)(math.cos(a) * r_, math.sin(a) * r_)
        ctx.close_path(); fill_stroke(ctx, rgb("#FFE34D"))
    elif name == "treasure":
        rrect(ctx, -55, -60, 110, 60, 6); fill_stroke(ctx, rgb("#A0522D"))
        ctx.move_to(-55, -60); ctx.curve_to(-50, -100, 50, -100, 55, -60); ctx.close_path()
        fill_stroke(ctx, rgb("#B8673A"))
        rrect(ctx, -10, -70, 20, 24, 3); fill_stroke(ctx, rgb("#FFD23F"), lw=3)
        for k in range(5):
            ellipse(ctx, -40 + k * 20, -98 - abs(math.sin(t * 3 + k)) * 6, 4, 4)
            ctx.set_source_rgba(1, 0.95, 0.4, 0.8); ctx.fill()
    elif name == "diya":
        ctx.move_to(-30, -20); ctx.curve_to(-25, 0, 25, 0, 30, -20); ctx.close_path()
        fill_stroke(ctx, rgb("#D2691E"))
        fl = 1 + 0.15 * math.sin(t * 15)
        ellipse(ctx, 0, -34 * fl, 7, 14 * fl); ctx.set_source_rgb(*rgb("#FFB000")); ctx.fill()
        ellipse(ctx, 0, -30, 3.5, 7); ctx.set_source_rgb(1, 1, 0.8); ctx.fill()
    elif name == "lunchbox":
        rrect(ctx, -40, -44, 80, 44, 8); fill_stroke(ctx, rgb("#FF8C42"))
        rrect(ctx, -14, -56, 28, 14, 6); ctx.set_source_rgb(*OUT); ctx.set_line_width(4); ctx.stroke()
    elif name == "toothbrush":
        ctx.rotate(-0.4)
        rrect(ctx, -6, -90, 12, 90, 5); fill_stroke(ctx, rgb("#4D96FF"), lw=3)
        rrect(ctx, -8, -110, 16, 24, 4); fill_stroke(ctx, rgb("#FFFFFF"), lw=3)
    elif name == "map":
        ctx.move_to(-50, -70); ctx.line_to(50, -66); ctx.line_to(46, 0); ctx.line_to(-46, -4); ctx.close_path()
        fill_stroke(ctx, rgb("#F5DEB3"))
        ctx.set_source_rgb(*rgb("#E8443A")); ctx.set_line_width(4)
        ctx.move_to(14, -44); ctx.line_to(30, -28); ctx.move_to(30, -44); ctx.line_to(14, -28); ctx.stroke()
        ctx.set_dash([6, 6]); ctx.move_to(-38, -14); ctx.curve_to(-20, -50, 0, -10, 18, -36)
        ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])
    ctx.restore()


def to_lineart(surf, night=False):
    """Turn a coloured background into black-ink line art on white paper (in place)."""
    import cv2
    import numpy as np
    surf.flush()
    w, h, stride = surf.get_width(), surf.get_height(), surf.get_stride()
    buf = np.ndarray((h, stride // 4, 4), np.uint8, surf.get_data())[:, :w]
    gray = cv2.cvtColor(np.ascontiguousarray(buf[:, :, :3]), cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    edges = cv2.Canny(gray, 25, 70)
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8))
    edges = cv2.GaussianBlur(edges, (3, 3), 0)
    a = (edges.astype(np.float32) / 255.0)[..., None]
    paper = np.array([245, 250, 251], np.float32)          # BGR of the paper colour
    ink_c = np.array([30, 26, 26], np.float32)
    if night:                                               # chalk-on-blackboard look for night scenes
        paper = np.array([58, 34, 27], np.float32)
        ink_c = np.array([235, 228, 220], np.float32)
    out = paper * (1 - a) + ink_c * a
    buf[:, :, :3] = out.astype(np.uint8)
    surf.mark_dirty()


def _ambient_line(ctx, indoor, weather, t, rnd, tod="day"):
    """Line-art version: drifting outline clouds, birds, rain strokes (stars + moon at night)."""
    ink = (0.12, 0.12, 0.14)
    if tod == "night":
        ink = (0.92, 0.9, 0.86)
        if not indoor:
            for i in range(40):
                x, y = rnd.uniform(0, W), rnd.uniform(0, 330)
                a = 0.4 + 0.6 * abs(math.sin(t * rnd.uniform(1.5, 3.5) + i))
                ctx.set_source_rgba(*ink, a); ctx.set_line_width(1.6)
                ctx.move_to(x - 4, y); ctx.line_to(x + 4, y); ctx.move_to(x, y - 4); ctx.line_to(x, y + 4); ctx.stroke()
            ctx.new_sub_path(); ctx.arc(1080, 110, 46, 0.6, 5.7)
            ctx.arc_negative(1098, 100, 40, 5.4, 0.9); ctx.close_path()
            ctx.set_source_rgb(*ink); ctx.set_line_width(2.6); ctx.stroke()
        if weather == "rain":
            ctx.set_source_rgba(*ink, 0.5); ctx.set_line_width(1.8)
            for i in range(70):
                x = (rnd.uniform(0, W) + t * 120) % W
                y = (rnd.uniform(0, H) + t * 700 + i * 13) % H
                ctx.move_to(x, y); ctx.line_to(x - 5, y + 18); ctx.stroke()
        return
    if not indoor:
        for i in range(3):
            x = (rnd.uniform(0, W) + t * rnd.uniform(8, 16)) % (W + 300) - 150
            y = rnd.uniform(60, 200)
            s = rnd.uniform(0.7, 1.1)
            ctx.new_path()
            for dx, dy, r in ((0, 0, 34), (-36, 10, 24), (36, 10, 26), (12, -16, 24)):
                ctx.new_sub_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
            ctx.set_source_rgb(*ink); ctx.set_line_width(4.8); ctx.stroke_preserve()
            ctx.set_source_rgb(0.985, 0.98, 0.96); ctx.fill()
        for i in range(2):
            x = (t * 60 + i * 400 + rnd.uniform(0, 300)) % (W + 200) - 100
            y = 150 + i * 40 + math.sin(t * 2 + i) * 10
            fl = math.sin(t * 10 + i) * 8
            ctx.move_to(x - 14, y - fl); ctx.curve_to(x - 7, y - 6, x - 3, y - 2, x, y)
            ctx.curve_to(x + 3, y - 2, x + 7, y - 6, x + 14, y - fl)
            ctx.set_source_rgb(*ink); ctx.set_line_width(2.2); ctx.stroke()
    if weather == "rain":
        ctx.set_source_rgba(*ink, 0.5); ctx.set_line_width(1.8)
        for i in range(70):
            x = (rnd.uniform(0, W) + t * 120) % W
            y = (rnd.uniform(0, H) + t * 700 + i * 13) % H
            ctx.move_to(x, y); ctx.line_to(x - 5, y + 18); ctx.stroke()
