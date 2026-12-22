"""
Extra doodle icons for history / ancient-human / everyday-science explainers.
They are added to the normal icon set when the 'life' package loads.
Drawn in the same hand-made style, inside a box of roughly -110..110.
"""
import math

from .draw import ICONS, ACCENT, wobble_circle


def _spear(c):
    c.move_to(-95, 95); c.line_to(60, -60)
    c.move_to(60, -60); c.line_to(48, -100); c.line_to(100, -48); c.close_path()
    c.move_to(30, -40); c.line_to(45, -25)


def _spear_acc(c):
    c.move_to(60, -60); c.line_to(48, -100); c.line_to(100, -48); c.close_path()


def _cave(c):
    c.move_to(-110, 85); c.curve_to(-110, -60, -40, -100, 0, -100); c.curve_to(50, -100, 110, -60, 110, 85)
    c.close_path()
    c.move_to(-50, 85); c.curve_to(-50, 0, -20, -30, 0, -30); c.curve_to(25, -30, 50, 0, 50, 85)


def _cave_acc(c):
    c.move_to(-50, 85); c.curve_to(-50, 0, -20, -30, 0, -30); c.curve_to(25, -30, 50, 0, 50, 85); c.close_path()


def _mammoth(c):
    c.move_to(-90, 20); c.curve_to(-95, -60, -20, -75, 30, -60); c.curve_to(70, -70, 100, -40, 95, 0)
    c.curve_to(95, 30, 85, 60, 78, 80)                     # trunk
    c.move_to(-90, 20); c.line_to(-85, 80); c.move_to(-55, 25); c.line_to(-55, 80)
    c.move_to(15, 25); c.line_to(15, 80); c.move_to(45, 20); c.line_to(45, 80)
    c.move_to(-90, 20); c.curve_to(-40, 35, 20, 35, 60, 15)
    c.move_to(70, 20); c.curve_to(40, 55, 10, 50, 0, 35)   # tusk
    wobble_circle(c, 70, -25, 5, seed=4)


def _bone(c):
    c.move_to(-60, -15); c.line_to(60, -15); c.move_to(-60, 15); c.line_to(60, 15)
    for sx in (-1, 1):
        wobble_circle(c, sx * 75, -22, 20, seed=2)
        wobble_circle(c, sx * 75, 22, 20, seed=5)


def _tree(c):
    c.move_to(-15, 95); c.line_to(-12, 10); c.move_to(15, 95); c.line_to(12, 10)
    c.move_to(-12, 10); c.curve_to(-110, 20, -100, -80, -40, -70); c.curve_to(-40, -120, 40, -120, 45, -70)
    c.curve_to(110, -80, 110, 20, 12, 10)


def _tree_acc(c):
    c.move_to(-12, 10); c.curve_to(-110, 20, -100, -80, -40, -70); c.curve_to(-40, -120, 40, -120, 45, -70)
    c.curve_to(110, -80, 110, 20, 12, 10); c.close_path()


def _axe(c):
    c.move_to(-10, -95); c.curve_to(60, -80, 75, 0, 40, 80); c.curve_to(-40, 90, -80, 10, -60, -50)
    c.curve_to(-50, -80, -30, -95, -10, -95); c.close_path()
    c.move_to(-25, -40); c.line_to(0, -20); c.move_to(10, 0); c.line_to(30, 20); c.move_to(-30, 20); c.line_to(-10, 40)


def _axe_acc(c):
    c.move_to(-10, -95); c.curve_to(60, -80, 75, 0, 40, 80); c.curve_to(-40, 90, -80, 10, -60, -50)
    c.curve_to(-50, -80, -30, -95, -10, -95); c.close_path()


def _hut(c):
    c.move_to(-100, 85); c.line_to(0, -95); c.line_to(100, 85); c.close_path()
    c.move_to(-25, 85); c.line_to(0, 30); c.line_to(25, 85)
    c.move_to(-20, -60); c.line_to(-45, -110); c.move_to(20, -60); c.line_to(45, -110)


def _hut_acc(c):
    c.move_to(-100, 85); c.line_to(0, -95); c.line_to(100, 85); c.close_path()


def _footprints(c):
    for (x, y, r) in ((-45, 55, 0.2), (30, 0, -0.2), (-30, -60, 0.2)):
        c.save(); c.translate(x, y); c.rotate(r); c.scale(1, 1.5)
        wobble_circle(c, 0, 0, 18, seed=3); c.restore()
        for i in range(4):
            wobble_circle(c, x - 14 + i * 9, y - 36, 4.5, seed=i)


def _berries(c):
    c.move_to(0, -95); c.curve_to(-5, -60, -30, -40, -40, -20)
    c.move_to(0, -95); c.curve_to(10, -60, 30, -40, 40, -10)
    c.move_to(0, -95); c.curve_to(30, -100, 60, -80, 70, -60); c.curve_to(40, -60, 20, -75, 0, -95)
    for (x, y) in ((-40, 0), (-60, 35), (-20, 40), (40, 15), (60, 50), (20, 55), (-40, 75), (0, 85)):
        wobble_circle(c, x, y, 20, seed=int(x + y))


def _berries_acc(c):
    for (x, y) in ((-40, 0), (-60, 35), (-20, 40), (40, 15), (60, 50), (20, 55), (-40, 75), (0, 85)):
        wobble_circle(c, x, y, 20, seed=int(x + y))


def _fish(c):
    c.move_to(-75, 0); c.curve_to(-40, -55, 40, -55, 65, 0); c.curve_to(40, 55, -40, 55, -75, 0)
    c.move_to(65, 0); c.line_to(105, -40); c.line_to(105, 40); c.close_path()
    wobble_circle(c, -40, -10, 6, seed=1)
    c.move_to(-15, -30); c.curve_to(-5, -10, -5, 10, -15, 30)


def _fish_acc(c):
    c.move_to(-75, 0); c.curve_to(-40, -55, 40, -55, 65, 0); c.curve_to(40, 55, -40, 55, -75, 0); c.close_path()


def _wheel(c):
    wobble_circle(c, 0, 0, 90, seed=6)
    wobble_circle(c, 0, 0, 16, seed=2)
    for i in range(6):
        a = i * math.pi / 3
        c.move_to(math.cos(a) * 16, math.sin(a) * 16); c.line_to(math.cos(a) * 88, math.sin(a) * 88)


def _torch(c):
    c.move_to(-12, 95); c.line_to(-20, -10); c.line_to(20, -10); c.line_to(12, 95); c.close_path()
    c.move_to(0, -10); c.curve_to(-60, -20, -40, -80, -15, -95); c.curve_to(-15, -70, 0, -70, 5, -85)
    c.curve_to(20, -110, 60, -60, 40, -30); c.curve_to(30, -15, 15, -10, 0, -10)


def _torch_acc(c):
    c.move_to(0, -10); c.curve_to(-60, -20, -40, -80, -15, -95); c.curve_to(-15, -70, 0, -70, 5, -85)
    c.curve_to(20, -110, 60, -60, 40, -30); c.curve_to(30, -15, 15, -10, 0, -10); c.close_path()


def _dna(c):
    for side in (0, math.pi):
        first = True
        for i in range(41):
            y = -95 + i * 190 / 40
            x = math.sin(y / 30 + side) * 45
            (c.move_to if first else c.line_to)(x, y)
            first = False
    for i in range(8):
        y = -85 + i * 24
        x = math.sin(y / 30) * 45
        c.move_to(x, y); c.line_to(-x, y)


def _globe(c):
    wobble_circle(c, 0, 0, 90, seed=8)
    c.move_to(-90, 0); c.line_to(90, 0)
    c.move_to(0, -90); c.curve_to(-55, -40, -55, 40, 0, 90)
    c.move_to(0, -90); c.curve_to(55, -40, 55, 40, 0, 90)
    c.move_to(-78, -45); c.curve_to(-30, -35, 30, -35, 78, -45)
    c.move_to(-78, 45); c.curve_to(-30, 35, 30, 35, 78, 45)


def _globe_acc(c):
    wobble_circle(c, 0, 0, 90, seed=8)


def _wolf(c):
    c.move_to(-100, 10); c.curve_to(-80, -30, 0, -35, 40, -20)          # back
    c.line_to(55, -60); c.line_to(70, -30); c.line_to(80, -55); c.line_to(88, -20)   # ears
    c.line_to(110, -5); c.line_to(80, 10); c.curve_to(60, 20, 50, 25, 40, 25)        # snout
    c.move_to(-75, 15); c.line_to(-80, 80); c.move_to(-50, 20); c.line_to(-45, 80)
    c.move_to(10, 25); c.line_to(5, 80); c.move_to(35, 25); c.line_to(40, 80)
    c.move_to(-75, 25); c.curve_to(-30, 35, 10, 32, 40, 25)
    c.move_to(-100, 10); c.curve_to(-120, 0, -125, -30, -110, -45)       # tail
    wobble_circle(c, 70, -10, 4, seed=1)


def _pot(c):
    c.move_to(-45, -70); c.line_to(45, -70)
    c.move_to(-40, -70); c.curve_to(-40, -50, -90, -30, -85, 20); c.curve_to(-80, 80, 80, 80, 85, 20)
    c.curve_to(90, -30, 40, -50, 40, -70)
    c.move_to(-80, 0); c.line_to(80, 0); c.move_to(-60, 30); c.line_to(-40, 45); c.line_to(-20, 30)
    c.line_to(0, 45); c.line_to(20, 30); c.line_to(40, 45); c.line_to(60, 30)


def _pot_acc(c):
    c.move_to(-40, -70); c.curve_to(-40, -50, -90, -30, -85, 20); c.curve_to(-80, 80, 80, 80, 85, 20)
    c.curve_to(90, -30, 40, -50, 40, -70); c.close_path()


def _rain(c):
    c.move_to(-80, -10); c.curve_to(-120, -10, -110, -70, -70, -60); c.curve_to(-60, -110, 10, -110, 15, -70)
    c.curve_to(40, -100, 100, -80, 85, -35); c.curve_to(110, -20, 100, 0, 80, 0); c.line_to(-80, 0)
    for x in (-70, -35, 0, 35, 70):
        for y0 in (20, 60):
            c.move_to(x - (y0 - 20) * 0.1, y0); c.line_to(x - 8 - (y0 - 20) * 0.1, y0 + 22)


def _rain_acc(c):
    c.move_to(-80, -10); c.curve_to(-120, -10, -110, -70, -70, -60); c.curve_to(-60, -110, 10, -110, 15, -70)
    c.curve_to(40, -100, 100, -80, 85, -35); c.curve_to(110, -20, 100, 0, 80, 0); c.line_to(-80, 0); c.close_path()


def _snow(c):
    for k in range(3):
        a = k * math.pi / 3
        c.move_to(math.cos(a) * 95, math.sin(a) * 95); c.line_to(-math.cos(a) * 95, -math.sin(a) * 95)
    for k in range(6):
        a = k * math.pi / 3
        bx, by = math.cos(a) * 60, math.sin(a) * 60
        for d in (-0.6, 0.6):
            c.move_to(bx, by); c.line_to(bx + math.cos(a + d) * 25, by + math.sin(a + d) * 25)


NEW = {
    "spear": (_spear, _spear_acc, "#A8B0B8"), "cave": (_cave, _cave_acc, "#3A3A3A"),
    "mammoth": (_mammoth, None, None), "bone": (_bone, None, None), "tree": (_tree, _tree_acc, "#7CC27A"),
    "stone_axe": (_axe, _axe_acc, "#B9B2A6"), "hut": (_hut, _hut_acc, "#D9B27C"),
    "footprints": (_footprints, None, None), "berries": (_berries, _berries_acc, "#C2416B"),
    "fish": (_fish, _fish_acc, "#7FB8E0"), "wheel": (_wheel, None, None), "torch": (_torch, _torch_acc, "#F59E0B"),
    "dna": (_dna, None, None), "globe": (_globe, _globe_acc, "#9FD3F5"), "wolf": (_wolf, None, None),
    "clay_pot": (_pot, _pot_acc, "#D98C5F"), "rain": (_rain, _rain_acc, "#AFC4D6"), "snowflake": (_snow, None, None),
}

for _name, (_fn, _acc, _col) in NEW.items():
    ICONS.setdefault(_name, (_fn, _acc))
    if _col:
        ACCENT.setdefault(_name, _col)
