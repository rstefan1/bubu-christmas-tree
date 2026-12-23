"""The fourth tree: painted wooden toys, a train, a wheel with seats and a see-saw."""
import cv2
import numpy as np

from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from ornaments import GOLD, GOLD_TONES, loop, outline, rect, shaded
from rooms import WOOD, box, plank, window

PINE = ('#5a3417', '#95602f', '#c98f50', '#e9bd7c', '#fbe3b0')
RED = ('#4c0d12', '#94201f', '#cb3a30', '#ec6e55', '#ffb79c')
BLUE = ('#11263f', '#1f4a74', '#3a7ba9', '#76b0cc', '#c4e2ea')
GREEN = ('#16301f', '#2c5b38', '#4f8c50', '#8bbb74', '#d2e8ad')
YELLOW = ('#6a3d08', '#b87616', '#e9ad35', '#fbd571', '#fff3bd')
CREAM = ('#7d6a56', '#bba98c', '#e9dbbd', '#fdf6e2')
DARK = ('#120c0d', '#2a2024', '#4a3b40', '#7c6a6c')


def grainy(sheet, points, light, tones, seed, edge=2.2):
    """A piece of painted wood: the grain shows a little through the paint."""
    points = np.asarray(points, np.float64)
    veins = noise(sheet.alpha.shape[0], sheet.alpha.shape[1], 10, seed + 5, 9, 3) * .06
    shaded(sheet, sheet.mask(points), light + veins, tones, seed, .05, .03)
    outline(sheet, points, tones[0], edge)


def ball(sheet, x, y, r, tones, seed=1):
    gx, gy = sheet.grid()
    d = np.hypot(gx - x, gy - y) / r
    shaded(sheet, smooth(1.03, .97, d), .74 - .34 * ((gx - x) + 1.2 * (gy - y)) / r * .8, tones, seed, .03)
    sheet.poly(oval(x - r * .32, y - r * .38, r * .18, r * .14, 12), hexa('#ffffff'))


def flower(sheet, x, y, r, ink, heart='#f2c04a', petals=6):
    for k in range(petals):
        a = k * 2 * np.pi / petals
        sheet.poly(oval(x + np.cos(a) * r * .60, y + np.sin(a) * r * .60, r * .36, r * .36, 18), hexa(ink))
    sheet.poly(oval(x, y, r * .30, r * .30, 16), hexa(heart))


def hanger(sheet, cx, w, low):
    loop(sheet, cx, w * .085, w * .065, w * .022)
    sheet.line([(cx, w * .145), (cx, low)], hexa(GOLD['mid']), w * .020)


def horse(width=270, seed=111):
    w = width
    sheet = Sheet(w * 1.16, w * 1.14)
    cx = w * .56
    x, y = sheet.grid()
    hanger(sheet, cx, w, w * .40)
    lit = .74 - .5 * (y / w - .6) - .25 * (x - cx) / w
    rock = np.linspace(np.pi * .14, np.pi * .86, 50)
    outer = np.stack([cx + np.cos(rock) * w * .60, w * .46 + np.sin(rock) * w * .60], 1)
    inner = np.stack([cx + np.cos(rock[::-1]) * w * .60, w * .405 + np.sin(rock[::-1]) * w * .585], 1)
    grainy(sheet, np.vstack([outer, inner]), .6 - .2 * (x - cx) / w, BLUE, seed)
    for side, dx in ((-1, -.27), (1, .20)):
        for off, k in ((.045, 0), (-.035, 1)):
            foot = dx + side * .10 + off
            leg = np.array([(dx + off - .05, .62), (dx + off + .055, .62), (foot + .035, .985), (foot - .045, .985)]) * w + (cx, 0)
            grainy(sheet, leg, .40 + .26 * k, PINE, seed + 2 + k)
    tail = curve(np.array([(-.36, .52), (-.50, .50), (-.55, .64), (-.50, .80), (-.46, .68), (-.42, .62), (-.34, .60), (-.36, .52)]) * w + (cx, 0), 50)
    grainy(sheet, tail, .60 + .14 * np.cos(x / w * 60), RED, seed + 5)
    body = curve(np.array([(-.38, .54), (-.24, .44), (.0, .47), (.16, .45), (.20, .30), (.26, .20), (.34, .17), (.42, .25), (.55, .36), (.545, .43), (.47, .45), (.37, .40), (.345, .54), (.31, .68), (.12, .72), (-.18, .72), (-.36, .68), (-.38, .54)]) * w + (cx, 0), 160)
    grainy(sheet, body, lit, PINE, seed + 6)
    for k in range(6):
        t = k / 5
        px, py = cx + w * (.30 - .16 * t), w * (.17 + .28 * t)
        lock = curve(np.array([(0, 0), (-.07, .01), (-.115, .075), (-.05, .085), (.02, .05), (0, 0)]) * w + (px, py), 24)
        grainy(sheet, lock, .66 - .06 * k % 3 * .5, RED, seed + 8 + k, 1.4)
    grainy(sheet, np.array([(.255, .19), (.27, .10), (.325, .17)]) * w + (cx, 0), .6, PINE, seed + 9)
    saddle = curve(np.array([(-.17, .435), (0, .465), (.11, .445), (.12, .56), (.06, .62), (-.13, .62), (-.18, .54), (-.17, .435)]) * w + (cx, 0), 60)
    grainy(sheet, saddle, .70 - 1.0 * (y / w - .5), RED, seed + 10)
    flower(sheet, cx - w * .03, w * .545, w * .045, '#fff2d6')
    ball(sheet, cx + w * .40, w * .275, w * .018, DARK)
    sheet.line(curve(np.array([(.47, .335), (.42, .37), (.40, .27), (.355, .20)]) * w + (cx, 0), 20), hexa(BLUE[1]), w * .016)
    return sheet.picture(), (cx, w * .02)


def drum(width=230, seed=112):
    w = width
    sheet = Sheet(w * 1.12, w * 1.10)
    cx, top, low = w * .56, w * .34, w * .92
    x, y = sheet.grid()
    hanger(sheet, cx, w, w * .30)
    t = np.linspace(0, np.pi, 40)

    def drumring(py, high, tones, k):
        a = np.stack([cx + np.cos(t) * w * .48, py + np.sin(t) * w * .10], 1)
        grainy(sheet, np.vstack([a, a[::-1] + (0, high)]), .62 - .55 * (x - cx) / w, tones, seed + k)
    side = np.vstack([np.stack([cx + np.cos(t) * w * .46, top + np.sin(t) * w * .10], 1), np.stack([cx + np.cos(t[::-1]) * w * .46, low + np.sin(t[::-1]) * w * .10], 1)])
    grainy(sheet, side, .64 - .6 * (x - cx) / w, RED, seed)
    points = [(cx + np.cos(a) * w * .47, (top + .06 * w if k % 2 else low) + np.sin(a) * w * .10) for k, a in enumerate(np.linspace(np.pi * .97, np.pi * .03, 12))]
    for a, b in zip(points, points[1:]):
        sheet.line([a, b], hexa('#6b4a24'), w * .026), sheet.line([a, b], hexa('#f6e6bf'), w * .017)
    for k, p in enumerate(points[1:-1:2]):
        flower(sheet, p[0], w * .74, w * .030, '#fbd571', '#cb3a30', 5)
    drumring(low - w * .01, w * .075, BLUE, 1), drumring(top - w * .02, w * .085, BLUE, 2)
    skin = oval(cx, top - w * .02, w * .48, w * .10)
    grainy(sheet, skin, .82 - .4 * (x - cx) / w, CREAM, seed + 3)
    sheet.line(np.vstack([skin, skin[:1]]), hexa(BLUE[2]), w * .018)
    for side_, py in ((-1, .295), (1, .325)):
        stick = np.array([(cx - side_ * w * .26, w * (py + .035)), (cx + side_ * w * .20, w * (py - .045))])
        sheet.line(stick, hexa(PINE[0]), w * .034), sheet.line(stick, hexa(PINE[3]), w * .022)
        ball(sheet, *stick[1], w * .032, YELLOW)
    return sheet.picture(), (cx, w * .02)


def spinner(width=220, seed=113):
    """A spinning top."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.36)
    cx = w * .56
    x, y = sheet.grid()
    hanger(sheet, cx, w, w * .24)
    lit = .72 - .62 * (x - cx) / w

    def slice_(a, b, y0, y1, tones, k):
        t = np.linspace(0, np.pi, 40)
        shape = np.vstack([np.stack([cx + np.cos(t) * w * a, w * y0 + np.sin(t) * w * a * .20], 1), np.stack([cx + np.cos(t[::-1]) * w * b, w * y1 + np.sin(t[::-1]) * w * b * .20], 1)])
        grainy(sheet, shape, lit, tones, seed + k)
    slice_(.05, .02, 1.12, 1.27, DARK, 1)
    for k, (a, b, y0, y1, tones) in enumerate(((.24, .05, .98, 1.13, YELLOW), (.38, .24, .84, .98, GREEN), (.47, .38, .70, .84, RED), (.49, .47, .60, .70, CREAM), (.43, .49, .52, .60, BLUE))):
        slice_(a, b, y0, y1, tones, k + 2)
    grainy(sheet, oval(cx, w * .52, w * .43, w * .086), .78 - .4 * (x - cx) / w, YELLOW, seed + 8)
    grainy(sheet, oval(cx, w * .515, w * .30, w * .058), .74 - .4 * (x - cx) / w, RED, seed + 9)
    grainy(sheet, rect(cx - w * .035, w * .25, cx + w * .035, w * .51), lit, PINE, seed + 10)
    ball(sheet, cx, w * .25, w * .058, RED)
    for k, a in enumerate(np.linspace(np.pi * .90, np.pi * .10, 7)):
        px, py = cx + np.cos(a) * w * .475, w * .655 + np.sin(a) * w * .096
        flower(sheet, px, py, w * .030, '#cb3a30' if k % 2 else '#1f4a74', petals=5)
    return sheet.picture(), (cx, w * .02)


def cube(width=210, seed=114):
    """A cube with a star, a tree and a house painted on it."""
    w = width
    sheet = Sheet(w * 1.16, w * 1.30)
    cx, top = w * .52, w * .34
    x, y = sheet.grid()
    hanger(sheet, cx + w * .05, w, w * .30)
    front = rect(cx - w * .46, top + w * .06, cx + w * .36, w * 1.22)
    lid = np.array([(cx - w * .46, top + w * .06), (cx - w * .30, top - w * .08), (cx + w * .52, top - w * .08), (cx + w * .36, top + w * .06)])
    side = np.array([(cx + w * .36, top + w * .06), (cx + w * .52, top - w * .08), (cx + w * .52, w * 1.06), (cx + w * .36, w * 1.22)])
    grainy(sheet, front, .68 - .3 * (x - cx) / w - .2 * (y / w - .8), YELLOW, seed)
    grainy(sheet, lid, .80, RED, seed + 1)
    grainy(sheet, side, .34, BLUE, seed + 2)
    a, b = front[0] + w * .055, front[2] - w * .055
    grainy(sheet, rect(*a, *b), .74 - .3 * (x - cx) / w, CREAM, seed + 3)
    mx, my, r = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, w * .30
    for k, (low, half) in enumerate(((.86, .72), (.42, .56), (.0, .40))):
        tree = np.array([(0, low - .95), (half, low), (-half, low)]) * r * .92 + (mx, my + r * .02)
        grainy(sheet, tree, .62 - .3 * (x - mx) / r, GREEN, seed + 4 + k, 1.8)
    grainy(sheet, rect(mx - r * .10, my + r * .80, mx + r * .10, my + r * 1.02), .5, PINE, seed + 8, 1.6)
    turns = np.arange(10) * np.pi / 5 - np.pi / 2
    star = np.stack([mx + np.cos(turns) * np.where(np.arange(10) % 2, .10, .24) * r, my - r * .90 + np.sin(turns) * np.where(np.arange(10) % 2, .10, .24) * r], 1)
    sheet.poly(star, hexa('#cb3a30'), False)
    for k in range(6):
        ball(sheet, mx + r * (.30 * (k % 3) - .30) * (.6 + .3 * (k // 3)), my + r * (.18 + .46 * (k // 3)), r * .070, (RED, YELLOW)[k % 2])
    return sheet.picture(), (cx + w * .05, w * .02)


def soldier(width=176, seed=115):
    w = width
    sheet = Sheet(w * 1.14, w * 1.98)
    cx = w * .57
    x, y = sheet.grid()
    hanger(sheet, cx, w, w * .22)
    lit = .72 - .62 * (x - cx) / w

    def part(x0, y0, x1, y1, tones, k, bend=.0):
        shape = np.array([(x0 + bend, y0), (x1 - bend, y0), (x1, y1), (x0, y1)]) * w + (cx, 0)
        grainy(sheet, shape, lit, tones, seed + k)
    part(-.24, 1.40, -.02, 1.78, BLUE, 1), part(.02, 1.40, .24, 1.78, BLUE, 2)
    part(-.28, 1.76, -.01, 1.88, DARK, 3, .03), part(.01, 1.76, .28, 1.88, DARK, 4, .03)
    for side in (-1, 1):
        arm = curve(np.array([(side * .26, .92), (side * .40, .98), (side * .43, 1.26), (side * .37, 1.42), (side * .29, 1.40), (side * .27, 1.10), (side * .26, .92)]) * w + (cx, 0), 50)
        grainy(sheet, arm, lit, RED, seed + 5)
        ball(sheet, cx + side * w * .345, w * 1.43, w * .058, ('#8a5232', '#d49c6b', '#efc598', '#fbe3c0'))
        ball(sheet, cx + side * w * .30, w * .93, w * .085, YELLOW)
    part(-.28, .88, .28, 1.44, RED, 6, .03)
    sheet.line([(cx - w * .25, w * .92), (cx + w * .22, w * 1.32)], hexa('#fdf6e2'), w * .055), sheet.line([(cx + w * .25, w * .92), (cx - w * .22, w * 1.32)], hexa('#fdf6e2'), w * .055)
    part(-.285, 1.28, .285, 1.38, CREAM, 7)
    grainy(sheet, rect(cx - w * .06, w * 1.27, cx + w * .06, w * 1.39), .8, YELLOW, seed + 8)
    part(-.20, .58, .20, .90, ('#8a5232', '#d49c6b', '#efc598', '#fbe3c0'), 9)
    for side in (-1, 1):
        ball(sheet, cx + side * w * .085, w * .69, w * .026, DARK)
        sheet.lay(hexa('#e06a48'), smooth(1, 0, np.hypot(x - cx - side * w * .13, y - w * .775) / (w * .06)) * .6)
    ball(sheet, cx, w * .755, w * .026, ('#8a5232', '#d49c6b', '#efc598', '#fbe3c0'))
    sheet.line(curve(np.array([(-.12, .815), (-.04, .800), (0, .815), (.04, .800), (.12, .815)]) * w + (cx, 0), 20), hexa('#3a2016'), w * .030)
    part(-.25, .23, .25, .60, DARK, 10, -.03)
    part(-.255, .545, .255, .60, YELLOW, 11)
    ball(sheet, cx, w * .41, w * .060, YELLOW)
    sheet.line(curve(np.array([(-.19, .50), (0, .56), (.19, .50)]) * w + (cx, 0), 20), hexa('#e9ad35'), w * .018)
    return sheet.picture(), (cx, w * .02)


def wheel(radius=172, seed=116):
    """The wheel that carries the seats: a large wooden gear."""
    r = radius
    sheet = Sheet(r * 2.3, r * 2.3)
    c = r * 1.15
    x, y = sheet.grid()
    d, turn = np.hypot(x - c, y - c) / r, np.arctan2(y - c, x - c)
    teeth = .925 + .075 * smooth(-.25, .25, np.cos(turn * 20))
    rim = smooth(teeth + .006, teeth - .006, d) * smooth(.715, .728, d)
    grain_ = noise(*x.shape, 12, seed, 8, 3) * .05
    shaded(sheet, rim, .62 - .28 * ((x - c) + (y - c)) / r + .12 * smooth(.80, .86, d) + grain_, YELLOW, seed, .05)
    for k in range(4):
        a = k * np.pi / 2
        u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        spoke = np.array([c, c]) + np.array([u * .16 + v * .085, u * .76 + v * .055, u * .76 - v * .055, u * .16 - v * .085]) * r
        grainy(sheet, spoke, .62 - .2 * np.sin(a), RED, seed + k)
        flower(sheet, *(np.array([c, c]) + u * r * .46), r * .055, '#fff2d6', petals=5)
    for k in range(20):
        a = k * np.pi / 10 + np.pi / 20
        sheet.poly(oval(c + np.cos(a) * r * .79, c + np.sin(a) * r * .79, r * .022, r * .022, 12), hexa('#cb3a30'))
    ball(sheet, c, c, r * .19, BLUE), ball(sheet, c, c, r * .085, YELLOW)
    return sheet.picture(), (c, c)


def seat(width=176, seed=117):
    """A small swing of the wheel; it is anchored in the middle of its board."""
    w = width
    sheet = Sheet(w * 1.10, w * .52)
    cx = w * .55
    x, y = sheet.grid()
    grainy(sheet, rect(cx - w * .50, w * .06, cx + w * .50, w * .19), .74 - 2.0 * (y / w - .10), GREEN, seed)
    front = np.vstack([[(cx - w * .46, w * .19), (cx + w * .46, w * .19)], np.stack([cx + w * np.linspace(.42, -.42, 40), w * (.34 + .035 * np.cos(np.linspace(0, 6 * np.pi, 40)))], 1)])
    grainy(sheet, front, .62 - .4 * (x - cx) / w, RED, seed + 1)
    for k in (-1, 0, 1):
        flower(sheet, cx + k * w * .27, w * .265, w * .038, '#fff2d6', petals=5)
    return sheet.picture(), (cx, w * .065)


def wagons(width=560, seed=118):
    """An engine that pulls a flat wagon; it goes to the right. Anchored above the middle of the wagon's floor."""
    w = width
    sheet = Sheet(w * 1.04, w * .47)
    x, y = sheet.grid()
    floor, axle, r = w * .235, w * .375, w * .062

    def turning(px, size=r, tones=RED):
        d = np.hypot(x - px, y - axle - (r - size)) / size
        shaded(sheet, smooth(1.02, .98, d), .52 - .3 * ((x - px) + (y - axle)) / size + .24 * smooth(.76, .72, d), tones, seed, .05)
        turn = np.arctan2(y - axle - (r - size), x - px)
        sheet.lay(hexa('#fff2d6'), smooth(.20, .14, np.abs(((turn / (np.pi / 3)) % 1) - .5)) * smooth(.66, .62, d) * smooth(.18, .22, d) * .9)
        ball(sheet, px, axle + r - size, size * .24, YELLOW)
    # The wagon.
    grainy(sheet, rect(w * .02, floor, w * .52, floor + w * .055), .70 - 3 * (y - floor - w * .02) / w, GREEN, seed + 1)
    grainy(sheet, rect(w * .05, floor + w * .055, w * .49, floor + w * .10), .46, BLUE, seed + 2)
    for k in range(5):
        flower(sheet, w * (.09 + .09 * k), floor + w * .078, w * .013, '#fff2d6', petals=5)
    sheet.line([(w * .50, floor + w * .085), (w * .60, floor + w * .085)], hexa('#2a2024'), w * .016)
    # The engine.
    grainy(sheet, rect(w * .585, floor + w * .040, w * .985, floor + w * .10), .5, DARK, seed + 3)
    boiler = np.vstack([[(w * .73, w * .155)], np.array([(w * .90, w * .155)]), oval(w * .90, w * .218, w * .050, w * .063, 20, -np.pi / 2, np.pi / 2), [(w * .73, w * .281)]])
    grainy(sheet, boiler, .82 - 3.6 * (y / w - .17), BLUE, seed + 4)
    for px in (.775, .855):
        grainy(sheet, rect(w * px, w * .152, w * (px + .016), w * .284), .74 - 3 * (y / w - .19), YELLOW, seed + 5, 1.4)
    grainy(sheet, np.array([(.835, .155), (.825, .065), (.905, .065), (.895, .155)]) * w, .66 - 4 * (x / w - .86), RED, seed + 6)
    grainy(sheet, rect(w * .815, w * .045, w * .915, w * .072), .74, YELLOW, seed + 7)
    grainy(sheet, rect(w * .60, w * .075, w * .735, w * .285), .70 - 1.6 * (x / w - .66), RED, seed + 8)
    grainy(sheet, rect(w * .628, w * .110, w * .708, w * .180), .85, YELLOW, seed + 9)
    grainy(sheet, np.array([(.575, .080), (.60, .040), (.74, .040), (.765, .080)]) * w, .76 - 4 * (y / w - .06), GREEN, seed + 10)
    ball(sheet, w * .955, w * .205, w * .020, YELLOW)
    grainy(sheet, np.array([(.955, .30), (.985, .30), (1.025, .425), (.945, .425)]) * w, .56, YELLOW, seed + 11)
    for px in (.13, .41):
        turning(w * px)
    turning(w * .675, r, YELLOW), turning(w * .80, r * .82), turning(w * .90, r * .82)
    return sheet.picture(), (w * .27, floor)


def beam(width=440, seed=119):
    """The board of the see-saw; anchored above its middle."""
    w = width
    sheet = Sheet(w * 1.06, w * .20)
    cx = w * .53
    x, y = sheet.grid()
    grainy(sheet, rect(cx - w * .50, w * .05, cx + w * .50, w * .115), .76 - 4 * (y / w - .07), YELLOW, seed, 3)
    for k in range(-4, 5):
        grainy(sheet, np.array([(0, -.022), (.028, 0), (0, .022), (-.028, 0)]) * w + (cx + k * w * .105, w * .083), .6, RED if k % 2 else BLUE, seed + k + 9, 1.4)
    return sheet.picture(), (cx, w * .05)


def pivot(width=150, seed=120):
    w = width
    sheet = Sheet(w * 1.08, w * .80)
    cx = w * .54
    x, y = sheet.grid()
    grainy(sheet, np.array([(-.10, .04), (.10, .04), (.48, .76), (-.48, .76)]) * w + (cx, 0), .66 - .6 * (x - cx) / w, RED, seed)
    flower(sheet, cx, w * .50, w * .12, '#fff2d6')
    return sheet.picture(), (cx, w * .04)


def bear(height=150, seed=121):
    """A wooden bear, the friend on the other end of the see-saw. Anchored under its feet."""
    h = height
    sheet = Sheet(h * .86, h * 1.05)
    cx = h * .43
    x, y = sheet.grid()
    fur = ('#2f1a0d', '#5f3a1e', '#91602f', '#bf8d50', '#e8c088')

    def blob(px, py, rx, ry, tones, k):
        gx, gy = (x - cx - px * h) / (rx * h), (y - py * h) / (ry * h)
        shaded(sheet, smooth(1.03, .97, np.hypot(gx, gy)), .70 - .26 * (gx + 1.2 * gy) * .8, tones, seed + k, .06)
        outline(sheet, oval(cx + px * h, py * h, rx * h, ry * h), tones[0], h * .010)
    for side in (-1, 1):
        blob(side * .19, .115, .085, .085, fur, 1), blob(side * .19, .125, .045, .045, PINE, 2)
        blob(side * .20, .93, .125, .085, fur, 3)
    blob(0, .70, .28, .27, fur, 4), blob(0, .74, .17, .18, PINE, 5)
    for side in (-1, 1):
        blob(side * .29, .62, .075, .15, fur, 6)
    blob(0, .28, .26, .24, fur, 7), blob(0, .35, .125, .095, PINE, 8)
    for side in (-1, 1):
        ball(sheet, cx + side * h * .10, h * .245, h * .026, DARK)
    ball(sheet, cx, h * .315, h * .034, DARK)
    sheet.line(curve(np.array([(-.05, .385), (0, .405), (.05, .385)]) * h + (cx, 0), 14), hexa('#2f1a0d'), h * .014)
    for side in (-1, 1):
        wing = curve(np.array([(0, 0), (.09, -.055), (.14, -.02), (.13, .055), (.05, .035), (0, 0)]) * h * (side, 1) + (cx, h * .50), 30)
        grainy(sheet, wing, .66, RED, seed + 9, 1.6)
    ball(sheet, cx, h * .50, h * .032, YELLOW)
    return sheet.picture(), (cx, h * 1.0)


def crate(width=230, seed=122):
    """A toy chest: the first step from the floor."""
    w = width
    sheet = Sheet(w * 1.10, w * .92)
    cx, lid, low = w * .55, w * .10, w * .88
    x, y = sheet.grid()
    for k in range(4):
        a = lid + w * .09 + (low - lid - w * .09) * k / 4
        grainy(sheet, rect(cx - w * .47, a, cx + w * .47, a + (low - lid - w * .09) / 4), .62 - .4 * (x - cx) / w - .05 * (k % 2), PINE, seed + k)
    for side in (-1, 1):
        grainy(sheet, rect(cx + side * w * .42 - w * .055, lid + w * .09, cx + side * w * .42 + w * .055, low), .56 - .2 * side, BLUE, seed + 5)
    grainy(sheet, rect(cx - w * .51, lid, cx + w * .51, lid + w * .11), .76 - 2 * (y / w - .13), BLUE, seed + 6)
    flower(sheet, cx, w * .54, w * .12, '#cb3a30', petals=8)
    for side in (-1, 1):
        flower(sheet, cx + side * w * .22, w * .54, w * .055, '#1f4a74')
    return sheet.picture(), (cx, lid)


def blocks(width=200, seed=123):
    """Three cubes, one on two."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.02)
    x, y = sheet.grid()
    for k, (px, py, tones, ink) in enumerate(((.06, .52, RED, '#fff2d6'), (.56, .52, GREEN, '#fff2d6'), (.31, .06, YELLOW, '#cb3a30'))):
        a = rect(w * px, w * py, w * (px + .47), w * (py + .46))
        grainy(sheet, a, .66 - .5 * (x / w - px - .2) - .3 * (y / w - py - .2), tones, seed + k)
        grainy(sheet, rect(w * (px + .05), w * (py + .05), w * (px + .42), w * (py + .41)), .74, CREAM, seed + 4 + k, 1.6)
        mx, my = w * (px + .235), w * (py + .23)
        if k == 2:
            turns = np.arange(10) * np.pi / 5 - np.pi / 2
            sheet.poly(np.stack([mx + np.cos(turns) * np.where(np.arange(10) % 2, .06, .14) * w, my + np.sin(turns) * np.where(np.arange(10) % 2, .06, .14) * w], 1), hexa(ink), False)
        else:
            flower(sheet, mx, my, w * .13, '#1f4a74' if k else '#cb3a30')
    return sheet.picture(), (w * .545, w * .06)


def plane(size=210, seed=124):
    """A wooden aeroplane: the surprise."""
    s = size
    sheet = Sheet(s * 1.10, s * .72)
    x, y = sheet.grid()
    grainy(sheet, np.array([(.04, .10), (.17, .12), (.24, .34), (.12, .36)]) * s, .66, RED, seed)
    body = curve(np.array([(.08, .34), (.40, .28), (.74, .26), (.92, .32), (.94, .42), (.78, .50), (.42, .48), (.10, .40), (.08, .34)]) * s, 80)
    grainy(sheet, body, .80 - 1.8 * (y / s - .34), YELLOW, seed + 1)
    grainy(sheet, curve(np.array([(.54, .28), (.58, .18), (.68, .17), (.74, .27), (.54, .28)]) * s, 30), .8, BLUE, seed + 2)
    grainy(sheet, np.array([(.34, .42), (.62, .40), (.52, .66), (.30, .68)]) * s, .62, RED, seed + 3)
    grainy(sheet, np.array([(.36, .30), (.60, .28), (.70, .10), (.50, .10)]) * s, .50, RED, seed + 4)
    sheet.line([(s * .965, s * .20), (s * .985, s * .54)], hexa('#5a3417'), s * .030), sheet.line([(s * .965, s * .20), (s * .985, s * .54)], hexa('#e9bd7c'), s * .018)
    ball(sheet, s * .965, s * .37, s * .034, RED)
    return sheet.picture()


def music_box(width=230, seed=125):
    """A music box with a small tree that turns: a surprise that hangs among the toys."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.36)
    cx = w * .56
    x, y = sheet.grid()
    hanger(sheet, cx, w, w * .30)
    grainy(sheet, rect(cx - w * .46, w * .34, cx + w * .46, w * .44), .78 - 2 * (y / w - .38), RED, seed)
    shaded(sheet, sheet.mask(rect(cx - w * .40, w * .44, cx + w * .40, w * .94)), .9 - .9 * np.hypot((x - cx) / w, y / w - .72), ('#2a1a3a', '#6a4a6a', '#d08f4e', '#ffd98a'), seed + 1)
    for k, (low, half) in enumerate(((.92, .20), (.80, .155), (.69, .11))):
        grainy(sheet, np.array([(0, low - .20), (half, low), (-half, low)]) * w + (cx, 0), .66 - .8 * (x - cx) / w, GREEN, seed + 2 + k, 1.6)
    ball(sheet, cx, w * .485, w * .028, YELLOW)
    for side in (-1, 1):
        grainy(sheet, rect(cx + side * w * .40 - w * .035, w * .43, cx + side * w * .40 + w * .035, w * .95), .66 - .16 * side, YELLOW, seed + 6)
    grainy(sheet, rect(cx - w * .48, w * .94, cx + w * .48, w * 1.28), .66 - .4 * (x - cx) / w - .5 * (y / w - 1.1), BLUE, seed + 7)
    for k in (-1, 0, 1):
        flower(sheet, cx + k * w * .28, w * 1.11, w * .085, '#fff2d6' if k else '#fbd571', '#cb3a30')
    sheet.line([(cx + w * .48, w * 1.10), (cx + w * .54, w * 1.10), (cx + w * .54, w * 1.02)], hexa('#2a2024'), w * .024)
    ball(sheet, cx + w * .525, w * 1.01, w * .030, RED)
    return sheet.picture(), (cx, w * .02)


def workshop(width=1300, height=1500, seed=131):
    """The room of the toy maker."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    for k in range(13):
        plank(sheet, box(width * k / 13, 0, width * (k + 1) / 13, height), .40 + .035 * np.sin(k * 2.7) , seed + k, ('#241610', '#4a3020', '#755034', '#a0764c', '#c89c6c'), along=False)
    window(sheet, width * .37, height * .20, width * .26, height * .27, 17)
    # Tools on a board.
    plank(sheet, box(width * .04, height * .23, width * .30, height * .245), .6, seed + 20)
    for k in range(5):
        px, top = width * (.065 + .052 * k), height * .245
        long = height * (.10 + .025 * np.sin(k * 2.1))
        sheet.line([(px, top), (px, top + long)], hexa(('#8a4a2a', '#b0703a', '#7a3a26')[k % 3]), 13)
        head = (box(px - 24, top + long - 6, px + 24, top + long + 22), np.array([(px - 9, top + long), (px + 9, top + long), (px + 5, top + long + 70), (px - 5, top + long + 70)]), np.array([(px - 20, top + long), (px + 20, top + long), (px + 13, top + long + 60), (px - 13, top + long + 60)]))[k % 3]
        shaded(sheet, sheet.mask(head), .6 - .01 * (x - px), ('#23262c', '#4d545c', '#878f94', '#c9cdca'), seed + 21 + k)
    # Shelves with unfinished toys.
    for r, py in enumerate((.27, .39, .51)):
        for k in range(5):
            px, s = width * (.715 + .058 * k), width * .020
            tones = (RED, BLUE, YELLOW, GREEN, PINE)[(k * 2 + r) % 5]
            base = height * py
            if (k + r) % 3 == 0:
                shaded(sheet, sheet.mask(box(px - s, base - s * 2, px + s, base)), .62 - .4 * (x - px) / s * .5, tones, seed + 30 + k + r * 5)
            elif (k + r) % 3 == 1:
                shaded(sheet, sheet.mask(oval(px, base - s * 1.1, s * 1.1, s * 1.1)), .72 - .3 * (x - px + y - base + s) / s * .6, tones, seed + 30 + k + r * 5)
            else:
                shaded(sheet, sheet.mask(np.array([(px, base - s * 3.4), (px + s, base), (px - s, base)])), .62 - .4 * (x - px) / s * .5, tones, seed + 30 + k + r * 5)
        plank(sheet, box(width * .685, height * py, width * .985, height * (py + .011)), .64, seed + 40 + r)
    # Tins with paint above the bench, the bench with its vice.
    for k in range(6):
        px, s = width * (.10 + .055 * k), width * .021
        tones = (RED, BLUE, YELLOW, GREEN, CREAM, RED)[k]
        shaded(sheet, sheet.mask(box(px - s, height * .665 - s * 2.4, px + s, height * .665)), .5 - .5 * (x - px) / s * .5, ('#3a3a40', '#6f7274', '#a9abaa', '#dcdcd6'), seed + 50)
        shaded(sheet, sheet.mask(oval(px, height * .665 - s * 2.4, s, s * .34)), .7, tones, seed + 51 + k)
        drop = curve(np.array([(px - s * .7, height * .665 - s * 2.4), (px - s * .5, height * .665 - s * 1.2), (px - s * .2, height * .665 - s * 2.2)]), 10)
        sheet.line(drop, hexa(tones[2]), 7)
    plank(sheet, box(width * .03, height * .665, width * .64, height * .705), .66, seed + 60)
    plank(sheet, box(width * .06, height * .705, width * .61, height * .745), .40, seed + 61)
    for px in (.07, .55):
        plank(sheet, box(width * px, height * .745, width * (px + .05), height * .93), .46, seed + 62, along=False)
    shaded(sheet, sheet.mask(box(width * .58, height * .63, width * .625, height * .72)), .5, ('#23262c', '#4d545c', '#878f94', '#c9cdca'), seed + 63)
    # Boards in the corner, shavings on the floor.
    for k in range(4):
        a = width * (.78 + .045 * k)
        plank(sheet, np.array([(a, height * .56 + 20 * k), (a + width * .034, height * .56 + 20 * k), (a + width * .055, height * .93), (a + width * .018, height * .93)]), .60 - .05 * k, seed + 70 + k, PINE, along=False)
    ceiling = height * .11
    plank(sheet, box(0, 0, width, ceiling), .20, seed + 80)
    for k, a in enumerate((.12, .40, .68, .94)):
        plank(sheet, box(width * (a - .022), 0, width * (a + .022), ceiling * 1.14), .42, seed + 81 + k, along=False)
    for k in range(5):
        plank(sheet, box(0, height * (.92 + .016 * k), width, height * (.936 + .016 * k)), .32 + .02 * k, seed + 90 + k)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.7)
    glow(picture, width * .50, height * .34, width * .32, hexa('#7f86c4'), .28)
    for px, py in ((.24, .55), (.80, .17)):
        cv2.line(picture, (int(width * px), 0), (int(width * px), int(height * (py - .02))), (.08, .05, .04), 4)
        cv2.fillConvexPoly(picture, np.array([(width * px - 14, height * (py - .02)), (width * px + 14, height * (py - .02)), (width * px + 52, height * py), (width * px - 52, height * py)], np.int32), (.16, .28, .24), cv2.LINE_AA)
        glow(picture, width * px, height * (py + .012), width * .34, hexa('#ffbe70'), .85), glow(picture, width * px, height * (py + .010), width * .04, hexa('#fff4d8'), 1.3)
    return np.clip(picture, 0, 1) * np.array([.86, .82, .86], np.float32)


def boards(width=1024, height=300, seed=141):
    """The floor of the workshop: boards with curls of wood on them; it repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    veins = noise(height, width // 2, 8, seed, 12, 3)
    veins = np.hstack([veins, veins[:, ::-1]])
    shaded(sheet, np.ones_like(x), .60 + veins * .10 - .40 * y / height, ('#24140c', '#4b2f1c', '#785030', '#a67a4c', '#cda06c'), seed, 0, .02)
    for py in (0, 60, 126, 206):
        sheet.line([(0, py), (width, py)], hexa('#1c0f08'), 3)
    rng = np.random.default_rng(seed)
    for _ in range(64):
        cx, cy, r = rng.uniform(20, width - 20), 6 + abs(rng.normal(0, 60)), rng.uniform(6, 15)
        if cy > height - 90:
            continue
        a = np.linspace(rng.uniform(0, 6), rng.uniform(8, 12), 26)
        k = np.linspace(1, .35, 26)
        line = np.stack([cx + np.cos(a) * r * k, cy + np.sin(a) * r * k * .6], 1)
        sheet.line(line + (1, 3), hexa('#2a170c'), 4), sheet.line(line, hexa('#d9a765'), 4, 2), sheet.line(line - (0, 1), hexa('#f8dba4'), 1.6, .8)
    return sheet.picture()[..., :3]


# ---- things of the story ------------------------------------------------------------------------

def swaddle(size=160, seed=151):
    """White linen, folded and tied with a band."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    linen = ('#8d8072', '#c9bca6', '#f0e7d4', '#ffffff')
    for k in range(4):
        low, high = .84 - .145 * k, .84 - .145 * (k + 1)
        off = .012 * (-1) ** k
        fold = curve(np.array([(.10 + off, high + .02), (.50, high - .015), (.86 + off, high + .01), (.93 + off, (low + high) / 2), (.86 + off, low), (.50, low + .015), (.10 + off, low), (.08 + off, (low + high) / 2), (.10 + off, high + .02)]) * w, 80)
        shaded(sheet, sheet.mask(fold), .84 - 3.2 * (y / w - (low + high) / 2) - .16 * (x / w - .5), linen, seed + k, .05)
        outline(sheet, fold, '#7d6f5e', w * .010)
        sheet.line([(w * .86, w * (low + high) / 2), (w * .60, w * ((low + high) / 2 + .008))], hexa('#a89a84'), w * .008, w * .002)
    grainy(sheet, rect(w * .43, w * .245, w * .55, w * .86), .66 - .8 * (x / w - .49), BLUE, seed + 9, 1.6)
    for side in (-1, 1):
        wing = curve(np.array([(0, 0), (.12, -.10), (.21, -.05), (.17, .05), (0, 0)]) * w * (side, 1) + (w * .49, w * .235), 30)
        grainy(sheet, wing, .70, BLUE, seed + 10, 1.6)
    ball(sheet, w * .49, w * .235, w * .038, BLUE)
    return sheet.picture()


def manger(size=175, seed=152):
    """A manger full of straw."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    for a, b in (((.18, .92), (.40, .42)), ((.82, .92), (.60, .42)), ((.16, .42), (.42, .92)), ((.84, .42), (.58, .92))):
        line = np.array([a, b]) * w
        sheet.line(line, hexa('#2f1a0e'), w * .070), sheet.line(line, hexa('#8a5c34'), w * .050)
    rng = np.random.default_rng(seed)
    for _ in range(190):
        px, py = rng.uniform(.12, .88), rng.uniform(.30, .46)
        a = rng.uniform(-1, 1)
        long = rng.uniform(.06, .15)
        color = hexa(('#a8741f', '#dba53c', '#f7d67c', '#fff0b4')[rng.integers(4)])
        sheet.line(np.array([(px, py), (px + long * np.sin(a) , py - long * np.cos(a) * .8)]) * w, color, w * .012, w * .005)
    trough = np.array([(.07, .42), (.93, .42), (.80, .72), (.20, .72)]) * w
    for k in range(3):
        t0, t1 = k / 3, (k + 1) / 3
        part = np.array([(.07 + .13 * t0, .42 + .30 * t0), (.93 - .13 * t0, .42 + .30 * t0), (.93 - .13 * t1, .42 + .30 * t1), (.07 + .13 * t1, .42 + .30 * t1)]) * w
        grainy(sheet, part, .60 - .3 * (x / w - .4) - .06 * k, ('#2f1a0e', '#653f22', '#9c6a3c', '#cf9f66'), seed + k)
    return sheet.picture()


def prophecy(size=165, seed=153):
    """An open scroll with a star above its writing."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    paper = ('#8a6332', '#cfa765', '#f0d9a2', '#fdf2d0')
    page = curve(np.array([(.14, .30), (.50, .33), (.86, .30), (.85, .55), (.86, .80), (.50, .83), (.14, .80), (.15, .55), (.14, .30)]) * w, 90)
    shaded(sheet, sheet.mask(page), .84 - .3 * (x / w - .4), paper, seed)
    for side in (.10, .90):
        shaded(sheet, sheet.mask(rect(w * (side - .050), w * .22, w * (side + .050), w * .88)), .76 - 6 * np.abs(x / w - side), paper, seed + 1)
        for py in (.17, .93):
            ball(sheet, w * side, w * py, w * .048, GOLD_TONES)
    for k in range(4):
        for a, b in ((.21, .46), (.54, .79)):
            t = np.linspace(a, b, 24)
            sheet.line(np.stack([t * w, (.50 + .085 * k + .006 * np.sin(t * 90 + k)) * w], 1), hexa('#7c4a24'), w * .018)
    turns = np.arange(16) * np.pi / 8 - np.pi / 2
    far = np.where(np.arange(16) % 2, .035, np.where(np.arange(16) % 4, .06, .10)) * w
    sheet.poly(np.stack([w * .5 + np.cos(turns) * far, w * .41 + np.sin(turns) * far], 1), hexa('#c98a2b'), False)
    return sheet.picture()
