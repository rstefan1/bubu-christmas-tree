"""The seventh tree: boxes, velvet and gold, in a hall with curtains."""
import cv2
import numpy as np

import bells
from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from ornaments import GOLD, GOLD_TONES, globe, loop, outline, rect, shaded
from rooms import box, plank

WINE = ('#2c0610', '#5f0f20', '#95202f', '#c8484a', '#f0a090')
ROYAL = ('#150f38', '#2c2264', '#4a3c94', '#7e70c0', '#c8c0ec')
EMERALD = ('#06241c', '#0f4a38', '#1f7858', '#58ab84', '#bfe4cc')
IVORY = ('#6b5a42', '#a89372', '#dccaa6', '#f7ecd2', '#fffbee')
GILT = ('#4d2a10', '#8f5a1e', '#cf9434', '#f3cb62', '#fff3bd')


def star(cx, cy, size, points=8, inner=.42, turn=-np.pi / 2):
    a = np.arange(points * 2) * np.pi / points + turn
    far = np.where(np.arange(points * 2) % 2, inner, 1) * size
    return np.stack([cx + np.cos(a) * far, cy + np.sin(a) * far], 1)


def print_paper(sheet, area, x0, y0, x1, y1, w, ink, kind, seed):
    """The pattern of the wrapping paper."""
    inside = sheet.mask(area)
    x, y = sheet.grid()
    step = w * .165
    rows = int((y1 - y0) / step) + 2
    for r in range(rows):
        for k in range(int((x1 - x0) / step) + 2):
            px, py = x0 + (k + (.5 if r % 2 else 0)) * step, y0 + (r + .45) * step
            if kind == 'stars':
                mark = sheet.mask(star(px, py, w * .036, 4, .34))
            elif kind == 'dots':
                mark = smooth(1.1, .9, np.hypot(x - px, y - py) / (w * .021))
            else:
                d = np.abs(x - px) / (step * .30) + np.abs(y - py) / (step * .44)
                mark = smooth(1.06, .96, d) * smooth(.72, .80, d)
            sheet.lay(hexa(ink), mark * inside * .85)


def parcel(width=220, tones=WINE, band=GILT, ink='#f3cb62', kind='stars', tall=.86, seed=601):
    """A wrapped present on its thread."""
    w = width
    sheet = Sheet(w * 1.14, w * (tall + .50))
    cx, lid = w * .57, w * .33
    x, y = sheet.grid()
    loop(sheet, cx, w * .070, w * .058, w * .021)
    low = lid + w * tall
    front = rect(cx - w * .46, lid + w * .10, cx + w * .46, low)
    shaded(sheet, sheet.mask(front), .60 - .36 * (x - cx) / w - .26 * (y - lid) / w, tones, seed, .06)
    print_paper(sheet, front, cx - w * .46, lid + w * .14, cx + w * .46, low, w, ink, kind, seed)
    outline(sheet, front, tones[0], w * .011)
    stripe = rect(cx - w * .065, lid + w * .10, cx + w * .065, low)
    shaded(sheet, sheet.mask(stripe), .72 - 2.6 * np.abs((x - cx) / w + .015) - .15 * (y - lid) / w, band, seed + 1, .04)
    cover = rect(cx - w * .50, lid, cx + w * .50, lid + w * .135)
    shaded(sheet, sheet.mask(cover), .76 - .30 * (x - cx) / w - 1.0 * (y - lid - w * .05) / w, tones, seed + 2, .05)
    outline(sheet, cover, tones[0], w * .011)
    shaded(sheet, sheet.mask(rect(cx - w * .065, lid, cx + w * .065, lid + w * .135)), .84 - 2.6 * np.abs((x - cx) / w + .015), band, seed + 3, .04)
    for side in (-1, 1):
        wing = curve(np.array([(0, -.015), (.09, -.13), (.21, -.17), (.27, -.10), (.22, -.03), (.10, .01), (0, .012)]) * w * (side, 1) + (cx, lid - w * .015), 60)
        shaded(sheet, sheet.mask(wing), .74 - .1 * side + .16 * np.cos((x - cx) / w * 40), band, seed + 4, .05)
        outline(sheet, wing, band[0], w * .009)
    knot = oval(cx, lid - w * .030, w * .055, w * .050)
    shaded(sheet, sheet.mask(knot), .74, band, seed + 5)
    outline(sheet, knot, band[0], w * .009)
    sheet.line([(cx, w * .125), (cx, lid - w * .075)], hexa(GOLD['mid']), w * .018)
    return sheet.picture(), (cx, w * .012)


def hatbox(width=230, tones=ROYAL, seed=611):
    """A round box of velvet with golden braid."""
    w = width
    sheet = Sheet(w * 1.14, w * 1.14)
    cx, lid, low = w * .57, w * .33, w * .98
    x, y = sheet.grid()
    loop(sheet, cx, w * .065, w * .055, w * .020)
    t = np.linspace(0, np.pi, 40)
    a = np.clip((x - cx) / (w * .48), -1, 1)

    def ring(py, high, half, tone, lit, k):
        edge = np.stack([cx + np.cos(t) * w * half, py + np.sin(t) * w * half * .22], 1)
        shape = np.vstack([edge, edge[::-1] + (0, high)])
        shaded(sheet, sheet.mask(shape), lit - .34 * a - .20 * smooth(.5, 1, np.abs(a)), tone, seed + k, .05)
        outline(sheet, shape, tone[0], w * .009)
    ring(lid + w * .02, low - lid - w * .12, .46, tones, .56, 0)
    for k in range(9):
        p = np.sin((k - 4) * .36)
        px, py = cx + p * w * .44, w * .73 + w * .095 * np.sqrt(1 - p * p)
        sheet.poly(star(px, py, w * .050 * np.sqrt(1 - .8 * p * p), 4, .36), hexa('#f3cb62'), False)
    ring(low - w * .135, w * .035, .465, GILT, .70, 1), ring(lid, w * .125, .50, tones, .66, 2), ring(lid + w * .105, w * .032, .505, GILT, .74, 3)
    top = oval(cx, lid, w * .50, w * .11)
    shaded(sheet, sheet.mask(top), .78 - .3 * (x - cx) / w, tones, seed + 4, .05)
    outline(sheet, top, tones[0], w * .009)
    for side in (-1, 1):
        cord = curve(np.array([(side * .46, .42), (side * .34, .20), (0, .125)]) * w + (cx, 0), 20)
        sheet.line(cord, hexa(GILT[1]), w * .028), sheet.line(cord, hexa(GILT[3]), w * .016)
    return sheet.picture(), (cx, w * .010)


def pouch(width=200, seed=621):
    """A velvet pouch tied with a golden cord."""
    w = width
    sheet = Sheet(w * 1.14, w * 1.42)
    cx = w * .57
    x, y = sheet.grid()
    loop(sheet, cx, w * .075, w * .062, w * .022)
    sheet.line([(cx, w * .13), (cx, w * .40)], hexa(GOLD['mid']), w * .018)
    ruff = curve(np.array([(-.13, .50), (-.24, .36), (-.31, .24), (-.18, .28), (-.08, .22), (.03, .27), (.12, .21), (.20, .28), (.31, .23), (.24, .36), (.13, .50), (-.13, .50)]) * w + (cx, 0), 90)
    shaded(sheet, sheet.mask(ruff), .66 + .24 * np.cos((x - cx) / w * 34) - .5 * (y / w - .35), EMERALD, seed, .05)
    outline(sheet, ruff, EMERALD[0], w * .012)
    sack = curve(np.array([(-.12, .47), (-.30, .62), (-.44, .86), (-.43, 1.12), (-.28, 1.30), (0, 1.35), (.28, 1.30), (.43, 1.12), (.44, .86), (.30, .62), (.12, .47), (-.12, .47)]) * w + (cx, 0), 120)
    fan = np.arctan2(x - cx, np.maximum(y - w * .30, 1))
    shaded(sheet, sheet.mask(sack), .54 - .5 * (x - cx) / w + .12 * np.cos(fan * 15) * smooth(1.25, .5, y / w) - .3 * (y / w - .9), EMERALD, seed + 1, .06)
    outline(sheet, sack, EMERALD[0], w * .012)
    sheet.poly(star(cx, w * .95, w * .17, 8, .40), hexa('#7a4a14'), False), sheet.poly(star(cx - w * .005, w * .945, w * .155, 8, .40), hexa('#f3cb62'), False)
    cord = curve(np.array([(-.15, .47), (0, .52), (.15, .47)]) * w + (cx, 0), 20)
    sheet.line(cord, hexa(GILT[0]), w * .070), sheet.line(cord, hexa(GILT[3]), w * .046)
    for side, long in ((-1, .30), (1, .24)):
        tail = curve(np.array([(0, .50), (side * .07, .60), (side * .10, .50 + long)]) * w + (cx, 0), 20)
        sheet.line(tail, hexa(GILT[0]), w * .036), sheet.line(tail, hexa(GILT[3]), w * .020)
        d = np.hypot(x - tail[-1, 0], y - tail[-1, 1]) / (w * .038)
        shaded(sheet, smooth(1.04, .95, d), .7 - .2 * d, GILT, seed + 2)
    return sheet.picture(), (cx, w * .014)


def velvet(radius=142, seed=631):
    """A globe of wine red velvet with golden braids."""
    picture, middle, ring = globe(radius, WINE, None, seed=seed)
    sheet = Sheet(picture.shape[1], picture.shape[0])
    big = cv2.resize(picture, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    sheet.rgb[:], sheet.alpha[:] = big[..., :3], big[..., 3]
    x, y = sheet.grid()
    cx, cy = middle
    u, v = (x - cx) / radius, (y - cy) / radius
    inside = smooth(1.0, .985, np.hypot(u, v))
    for k in (-.62, 0, .62):
        line = np.abs(u - k * np.sqrt(np.clip(1 - v * v, 0, 1)))
        shaded(sheet, inside * smooth(.050, .040, line), .70 - .3 * (u + v) + .2 * np.cos(v * 60), GILT, seed + 1, .04)
    belt = np.abs(v - .20 * np.sqrt(np.clip(1 - u * u, 0, 1)) + .05)
    shaded(sheet, inside * smooth(.115, .105, belt), .66 - .3 * u, IVORY, seed + 2, .04)
    for edge in (-.105, .105):
        shaded(sheet, inside * smooth(.024, .016, np.abs(v - .20 * np.sqrt(np.clip(1 - u * u, 0, 1)) + .05 - edge)), .74 - .3 * u, GILT, seed + 3, .04)
    for k in range(7):
        p = np.sin((k - 3) * .46)
        sheet.poly(star(cx + p * radius * .97, cy + radius * (.20 * np.sqrt(1 - p * p) - .05), radius * .070 * np.sqrt(1 - .75 * p * p), 4, .4), hexa('#95202f'), False)
    return sheet.picture(), ring


def spring(sheet, cx, top, low, half, w, turns=5):
    """A spring of brass."""
    t = np.linspace(0, turns * 2 * np.pi, 160)
    line = np.stack([cx + np.cos(t) * half, np.linspace(low, top, 160) + np.sin(t) * w * .020], 1)
    sheet.line(line, hexa('#3a2210'), w * .040), sheet.line(line, hexa('#c98a2b'), w * .026), sheet.line(line - (0, w * .006), hexa('#fff0b8'), w * .008)


def jack(width=220, hung=True, seed=641):
    """An open box with a cushion on a spring: whoever stands on it flies."""
    w = width
    sheet = Sheet(w * 1.14, w * (1.30 if hung else 1.06))
    cx, up = w * .57, w * .28 if hung else w * .04
    x, y = sheet.grid()
    low = up + w * .98
    spring(sheet, cx, up + w * .12, up + w * .46, w * .20, w)
    front = rect(cx - w * .46, up + w * .36, cx + w * .46, low)
    shaded(sheet, sheet.mask(front), .62 - .36 * (x - cx) / w - .30 * (y - up - w * .6) / w, ROYAL, seed, .06)
    outline(sheet, front, ROYAL[0], w * .011)
    for y0, y1 in ((.36, .43), (.91, .98)):
        shaded(sheet, sheet.mask(rect(cx - w * .475, up + w * y0, cx + w * .475, up + w * y1)), .76 - .4 * (x - cx) / w, GILT, seed + 1, .04)
        outline(sheet, rect(cx - w * .475, up + w * y0, cx + w * .475, up + w * y1), GILT[0], w * .008)
    sheet.poly(star(cx, up + w * .67, w * .20, 8, .40), hexa(GILT[1]), False), sheet.poly(star(cx - w * .006, up + w * .664, w * .185, 8, .40), hexa(GILT[3]), False)
    cushion = curve(np.array([(-.40, .02), (-.20, -.012), (0, .012), (.20, -.012), (.40, .02), (.44, .08), (.40, .15), (.20, .165), (0, .155), (-.20, .165), (-.40, .15), (-.44, .08), (-.40, .02)]) * w + (cx, up), 90)
    shaded(sheet, sheet.mask(cushion), .74 - 2.4 * (y - up - w * .06) / w - .2 * (x - cx) / w, WINE, seed + 2, .06)
    outline(sheet, cushion, WINE[0], w * .011)
    for side in (-1, 1):
        d = np.hypot(x - cx - side * w * .43, y - up - w * .085) / (w * .036)
        shaded(sheet, smooth(1.05, .95, d), .72 - .2 * d, GILT, seed + 3)
    if hung:
        loop(sheet, cx, w * .062, w * .052, w * .020)
        for side in (-1, 1):
            cord = np.array([(cx, w * .11), (cx + side * w * .46, up + w * .38)])
            sheet.line(cord, hexa(GILT[1]), w * .020), sheet.line(cord, hexa(GILT[3]), w * .011)
    return sheet.picture(), (cx, w * .010 if hung else up)


def chest(width=196, seed=651):
    """A large present that can be pushed along a board. Anchored in the middle of its lid; as tall as wide."""
    w = width
    sheet = Sheet(w * 1.04, w * 1.02)
    cx = w * .52
    x, y = sheet.grid()
    front = rect(cx - w * .48, w * .10, cx + w * .48, w * 1.0)
    shaded(sheet, sheet.mask(front), .62 - .36 * (x - cx) / w - .26 * (y / w - .5), WINE, seed, .06)
    print_paper(sheet, front, cx - w * .48, w * .16, cx + w * .48, w, w, '#f3cb62', 'diamonds', seed)
    outline(sheet, front, WINE[0], w * .014)
    for a in (rect(cx - w * .085, w * .10, cx + w * .085, w * 1.0), rect(cx - w * .48, w * .52, cx + w * .48, w * .67)):
        shaded(sheet, sheet.mask(a), .74 - .3 * (x - cx) / w, GILT, seed + 1, .05)
        outline(sheet, a, GILT[0], w * .009)
    lid = rect(cx - w * .51, w * .005, cx + w * .51, w * .145)
    shaded(sheet, sheet.mask(lid), .80 - .3 * (x - cx) / w - 1.2 * (y / w - .07), WINE, seed + 2, .05)
    outline(sheet, lid, WINE[0], w * .014)
    shaded(sheet, sheet.mask(rect(cx - w * .085, w * .010, cx + w * .085, w * .140)), .84, GILT, seed + 3, .04)
    for side in (-1, 1):
        arrow = np.array([(side * .20, .33), (side * .33, .33), (side * .33, .27), (side * .43, .365), (side * .33, .46), (side * .33, .40), (side * .20, .40)]) * w + (cx, 0)
        sheet.poly(arrow, hexa('#fff3d0'), False)
        outline(sheet, arrow, '#5f0f20', w * .010)
    seal = oval(cx, w * .595, w * .10, w * .10, 30)
    shaded(sheet, sheet.mask(seal), .74 - .3 * ((x - cx) + (y - w * .595)) / w / .1 * .5, WINE, seed + 4)
    sheet.poly(star(cx, w * .595, w * .065, 5, .45), hexa('#fff3d0'), False)
    return sheet.picture(), (cx, w * .010)


def kitten(width=230, seed=661):
    """The surprise: a kitten in an open box."""
    w = width
    sheet = Sheet(w * 1.14, w * 1.30)
    cx = w * .57
    x, y = sheet.grid()
    loop(sheet, cx, w * .060, w * .050, w * .019)
    for side in (-1, 1):
        cord = np.array([(cx, w * .105), (cx + side * w * .45, w * .72)])
        sheet.line(cord, hexa(GILT[1]), w * .020), sheet.line(cord, hexa(GILT[3]), w * .011)
    fur = ('#7a3a10', '#b8641e', '#e8963c', '#ffc878', '#ffe8bc')

    def blob(px, py, rx, ry, tones, k, lit=.70):
        gx, gy = (x - cx - px * w) / (rx * w), (y - py * w) / (ry * w)
        shaded(sheet, smooth(1.03, .97, np.hypot(gx, gy)), lit - .20 * (gx + 1.2 * gy), tones, seed + k, .06)
    for side in (-1, 1):
        ear = curve(np.array([(side * .10, .40), (side * .22, .21), (side * .27, .44), (side * .10, .40)]) * w + (cx, 0), 24)
        shaded(sheet, sheet.mask(ear), .62, fur, seed)
        outline(sheet, ear, fur[0], w * .009)
        inner = curve(np.array([(side * .15, .40), (side * .21, .285), (side * .235, .42), (side * .15, .40)]) * w + (cx, 0), 20)
        sheet.poly(inner, hexa('#f3a890'))
    blob(0, .52, .27, .22, fur, 1)
    outline(sheet, oval(cx, w * .52, w * .27, w * .22), fur[0], w * .010)
    for px in (-.10, 0, .10):
        sheet.line([(cx + px * w, w * (.315 + abs(px) * .25)), (cx + px * w * .8, w * .40)], hexa(fur[1]), w * .030, w * .010)
    blob(0, .60, .125, .085, ('#c8a888', '#f0dcc4', '#fffaf0'), 2, .8)
    for side in (-1, 1):
        sheet.poly(oval(cx + side * w * .115, w * .515, w * .042, w * .048, 20), hexa('#1c120c'))
        sheet.poly(oval(cx + side * w * .115 - w * .012, w * .500, w * .015, w * .016, 12), hexa('#ffffff'))
        for k in (-1, 0, 1):
            sheet.line([(cx + side * w * .12, w * (.605 + .012 * k)), (cx + side * w * .30, w * (.595 + .030 * k))], hexa('#fff3dc'), w * .008, w * .003)
    sheet.poly(np.array([(cx - w * .028, w * .565), (cx + w * .028, w * .565), (cx, w * .592)]), hexa('#d8604c'))
    sheet.line(curve(np.array([(-.045, .612), (-.020, .628), (0, .600), (.020, .628), (.045, .612)]) * w + (cx, 0), 20), hexa('#5a2a14'), w * .011)
    front = rect(cx - w * .45, w * .70, cx + w * .45, w * 1.24)
    shaded(sheet, sheet.mask(front), .62 - .36 * (x - cx) / w - .3 * (y / w - .95), EMERALD, seed + 5, .06)
    print_paper(sheet, front, cx - w * .45, w * .72, cx + w * .45, w * 1.24, w, '#f3cb62', 'stars', seed)
    outline(sheet, front, EMERALD[0], w * .011)
    shaded(sheet, sheet.mask(rect(cx - w * .47, w * .68, cx + w * .47, w * .755)), .76 - .4 * (x - cx) / w, GILT, seed + 6, .04)
    outline(sheet, rect(cx - w * .47, w * .68, cx + w * .47, w * .755), GILT[0], w * .009)
    for side in (-1, 1):
        blob(side * .15, .700, .075, .055, fur, 7)
        outline(sheet, oval(cx + side * w * .15, w * .70, w * .075, w * .055), fur[0], w * .009)
        for k in (-1, 0, 1):
            sheet.line([(cx + side * w * .15 + k * w * .024, w * .705), (cx + side * w * .15 + k * w * .024, w * .738)], hexa(fur[0]), w * .009)
    return sheet.picture(), (cx, w * .010)


def hall(width=1300, height=1500, seed=671):
    """A hall with velvet curtains, a chandelier and shelves full of presents."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    wall = ('#1c0e22', '#3a1c38', '#5e3050', '#86506c', '#b0808e')
    stripes = .06 * np.sign(np.cos(x / width * np.pi * 26))
    shaded(sheet, np.ones_like(x), .50 + stripes - .20 * y / height, wall, seed, .04, .02)
    for r in range(15):
        for k in range(14):
            px, py = width * (k + (.5 if r % 2 else 0)) / 13, height * (.03 + r * .052)
            sheet.poly(star(px, py, 13, 4, .36), hexa('#8f5f4a'), False)
    # The tall window between its curtains.
    from rooms import window
    window(sheet, width * .36, height * .15, width * .28, height * .40, 23)
    for side in (-1, 1):
        edge = np.array([(.5 + side * .34, .06), (.5 + side * .10, .06), (.5 + side * .14, .20), (.5 + side * .22, .34), (.5 + side * .28, .44), (.5 + side * .25, .60), (.5 + side * .24, .75), (.5 + side * .36, .75), (.5 + side * .36, .40), (.5 + side * .34, .06)]) * (width, height)
        cloth = curve(edge, 120)
        fold = .22 * np.cos((x - width * .5) / width * 74 + 2.4 * np.sin(y / height * 5))
        shaded(sheet, sheet.mask(cloth), .46 + fold - .14 * (y / height - .3), WINE, seed + 2, .05)
        tie = np.array([(.5 + side * .245, .425), (.5 + side * .365, .435), (.5 + side * .365, .455), (.5 + side * .245, .450)]) * (width, height)
        shaded(sheet, sheet.mask(tie), .7, GILT, seed + 3)
    top = np.vstack([[(width * .12, height * .035), (width * .88, height * .035)], np.stack([np.linspace(.88, .12, 90) * width, height * (.095 + .022 * np.abs(np.sin(np.linspace(0, 7 * np.pi, 90))))], 1)])
    shaded(sheet, sheet.mask(top), .56 + .18 * np.cos(x / width * 120), WINE, seed + 4, .05)
    sheet.line(top[2:], hexa(GILT[3]), 9)
    plank(sheet, box(width * .10, height * .022, width * .90, height * .040), .66, seed + 5, GILT)
    # Shelves with presents, left and right.
    rng = np.random.default_rng(seed)
    for side in (0, 1):
        a, b = (.015, .125) if side == 0 else (.875, .985)
        for r, py in enumerate((.24, .36, .48, .60, .72)):
            px = width * a + 6
            while px < width * b - 26:
                w, h = rng.uniform(34, 62), rng.uniform(40, 86)
                w = min(w, width * b - px)
                tones = (WINE, ROYAL, EMERALD, IVORY)[rng.integers(4)]
                base = height * py
                shaded(sheet, sheet.mask(box(px, base - h, px + w - 4, base)), .60 - .4 * (x - px) / w * .5, tones, seed + int(px))
                shaded(sheet, sheet.mask(box(px + w * .40, base - h, px + w * .56, base)), .72, GILT, seed + 8)
                sheet.poly(oval(px + w * .30, base - h - 6, 11, 7, 14), hexa(GILT[2])), sheet.poly(oval(px + w * .62, base - h - 6, 11, 7, 14), hexa(GILT[3]))
                px += w
            plank(sheet, box(width * a - 20, height * py, width * b + 20, height * (py + .010)), .56, seed + 20 + r, ('#1c0c08', '#48200f', '#7a4020', '#a86c3c', '#d0a068'))
    panel = height * .775
    plank(sheet, box(0, panel, width, height * .93), .34, seed + 30, ('#170a08', '#38180e', '#5e301c', '#86502e', '#b4825a'))
    for k in range(8):
        a = box(width * (k + .12) / 8, panel + 30, width * (k + .88) / 8, height * .905)
        shaded(sheet, sheet.mask(a), .44 - .2 * (y - panel) / 200, ('#170a08', '#38180e', '#5e301c', '#86502e', '#b4825a'), seed + 31 + k)
        outline(sheet, a, GILT[1], 5)
    plank(sheet, box(0, panel - 12, width, panel + 10), .62, seed + 40, GILT)
    plank(sheet, box(0, height * .925, width, height), .26, seed + 41, ('#170a08', '#38180e', '#5e301c', '#86502e', '#b4825a'))
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.6)
    glow(picture, width * .5, height * .34, width * .32, hexa('#7f86c4'), .22)
    # The chandelier.
    cx, cy = int(width * .5), int(height * .115)
    cv2.line(picture, (cx, 0), (cx, cy), tuple(float(c) for c in hexa('#6e3d12')), 7)
    for half, py in ((190, 40), (110, 0)):
        cv2.ellipse(picture, (cx, cy + py), (half, half // 5), 0, 0, 360, tuple(float(c) for c in hexa('#7a4a14')), 13, cv2.LINE_AA)
        cv2.ellipse(picture, (cx, cy + py), (half, half // 5), 0, 0, 180, tuple(float(c) for c in hexa('#f0c763')), 5, cv2.LINE_AA)
        for k in range(7):
            a = np.pi * (k / 6)
            px, py2 = cx + np.cos(a) * half, cy + py + np.sin(a) * half / 5
            cv2.rectangle(picture, (int(px) - 5, int(py2) - 34), (int(px) + 5, int(py2)), (.96, .90, .78), -1)
            glow(picture, px, py2 - 44, 74, hexa('#ffc060'), .8), glow(picture, px, py2 - 44, 13, hexa('#fffbe0'), 1.4)
    glow(picture, cx, cy + 30, width * .46, hexa('#ffb860'), .55)
    return np.clip(picture, 0, 1) * np.array([.88, .82, .86], np.float32)


def carpet(width=1024, height=300, seed=691):
    """A red carpet with a golden border; it repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    pile = noise(height, width // 2, 7, seed, 3, 3)
    pile = np.hstack([pile, pile[:, ::-1]])
    shaded(sheet, np.ones_like(x), .52 + pile * .10 - .30 * y / height, WINE, seed, 0, .03)
    for y0, y1, tones, lit in ((8, 18, GILT, .72), (18, 62, ROYAL, .48), (62, 70, GILT, .66), (232, 238, GILT, .5)):
        shaded(sheet, smooth(y0 - 1, y0 + 1, y) * smooth(y1 + 1, y1 - 1, y), lit + pile * .08, tones, seed + 1, 0, .03)
    for k in range(17):
        for px, py, size, color in ((k * 64, 40, 15, GILT[3]), (k * 128 + 32, 118, 34, GILT[2]), (k * 128 + 96, 186, 30, ROYAL[2])):
            sheet.poly(star(px, py, size, 8 if size > 20 else 4, .42) * (1, .62) + (0, py * .38), hexa(color), False)
    return sheet.picture()[..., :3]


# ---- things of the story ------------------------------------------------------------------------

def gold(size=175, seed=701):
    """A small chest full of golden coins."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    wood = ('#2c1208', '#5f2c12', '#935026', '#c88a50', '#eec490')
    back = curve(np.array([(.14, .46), (.12, .24), (.26, .12), (.74, .12), (.88, .24), (.86, .46), (.50, .48), (.14, .46)]) * w, 60)
    shaded(sheet, sheet.mask(back), .40 - .3 * (y / w - .3), wood, seed)
    outline(sheet, back, wood[0], w * .012)
    rng = np.random.default_rng(seed)
    for k in range(46):
        px, py = rng.uniform(.17, .83), rng.uniform(.36, .52)
        py -= .12 * (1 - ((px - .5) / .36) ** 2)
        d = oval(w * px, w * py, w * .062, w * .040, 20)
        shaded(sheet, sheet.mask(d), .78 - 3 * (y / w - py) - 1.6 * (x / w - px), GILT, seed + k, .03)
        outline(sheet, d, GILT[1], w * .007)
    front = rect(w * .12, w * .48, w * .88, w * .86)
    shaded(sheet, sheet.mask(front), .62 - .4 * (x / w - .4) - .5 * (y / w - .65), wood, seed + 60, .08)
    outline(sheet, front, wood[0], w * .012)
    for a in (rect(w * .10, w * .46, w * .90, w * .54), rect(w * .10, w * .80, w * .90, w * .88), rect(w * .20, w * .46, w * .28, w * .88), rect(w * .72, w * .46, w * .80, w * .88)):
        shaded(sheet, sheet.mask(a), .72 - .4 * (x / w - .4), GILT, seed + 61, .05)
        outline(sheet, a, GILT[0], w * .007)
    lock = oval(w * .5, w * .62, w * .07, w * .08, 24)
    shaded(sheet, sheet.mask(lock), .8, GILT, seed + 62)
    outline(sheet, lock, GILT[0], w * .010)
    sheet.poly(oval(w * .5, w * .61, w * .018, w * .022, 12), hexa('#2c1208'))
    return sheet.picture()


def incense(size=175, seed=711):
    """A golden bowl from which fragrant smoke rises."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    for k, (off, tone) in enumerate(((-.09, '#b9c2d8'), (.08, '#cfd6e6'), (0, '#eef1f8'))):
        t = np.linspace(0, 1, 40)
        line = np.stack([w * (.5 + off * (1 - t) + .085 * np.sin(t * 8 + k * 1.7) * t ** .7), w * (.50 - .46 * t)], 1)
        mask = Sheet(w, w)
        mask.line(line, (1, 1, 1), w * .050, w * .012)
        sheet.lay(hexa(tone), cv2.GaussianBlur(mask.alpha, (0, 0), 2.4) * .92)
    bowl = np.vstack([oval(w * .5, w * .53, w * .32, w * .27, 40, 0, np.pi)])
    shaded(sheet, sheet.mask(bowl), .70 - .9 * (x / w - .42) - .6 * (y / w - .62), GILT, seed, .05)
    outline(sheet, bowl, GILT[0], w * .012)
    rim = oval(w * .5, w * .53, w * .34, w * .075)
    shaded(sheet, sheet.mask(rim), .84 - .4 * (x / w - .4), GILT, seed + 1, .04)
    outline(sheet, rim, GILT[0], w * .010)
    coal = oval(w * .5, w * .53, w * .28, w * .052)
    shaded(sheet, sheet.mask(coal), .95 - 2.4 * np.hypot(x / w - .5, (y / w - .53) * 3), ('#2a0f0a', '#8a2a10', '#e8742a', '#ffd070'), seed + 2, .30)
    foot = np.array([(.46, .79), (.54, .79), (.56, .86), (.66, .92), (.34, .92), (.44, .86)]) * w
    shaded(sheet, sheet.mask(foot), .66 - .9 * (x / w - .46), GILT, seed + 3)
    outline(sheet, foot, GILT[0], w * .010)
    for k in range(5):
        sheet.poly(star(w * (.30 + .10 * k), w * (.655 + .030 * (1 - abs(k - 2) / 2)), w * .030, 4, .4), hexa('#7a2a1c'), False)
    return sheet.picture()


def myrrh(size=175, seed=721):
    """A jar with precious ointment."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    stone = ('#5c4a44', '#9c8478', '#d6c0ae', '#f6ead8', '#ffffff')
    jar = curve(np.array([(.40, .30), (.38, .36), (.24, .48), (.20, .64), (.28, .82), (.40, .90), (.60, .90), (.72, .82), (.80, .64), (.76, .48), (.62, .36), (.60, .30), (.50, .29), (.40, .30)]) * w, 120)
    veins = noise(*x.shape, 24, seed, 2.6, 3)
    shaded(sheet, sheet.mask(jar), .70 - .8 * (x / w - .42) - .3 * (y / w - .6) + .16 * smooth(.06, 0, np.abs(veins)) * -1, stone, seed, .05)
    outline(sheet, jar, stone[0], w * .013)
    for y0, half in ((.50, .285), (.74, .285)):
        belt = curve(np.array([(-half, y0), (0, y0 + .045), (half, y0)]) * w + (w * .5, 0), 30)
        sheet.line(belt, hexa(GILT[0]), w * .050), sheet.line(belt, hexa(GILT[3]), w * .032)
    for k in range(5):
        px = .5 + .105 * (k - 2)
        sheet.poly(star(w * px, w * (.645 + .024 * (1 - abs(k - 2) / 2)), w * .045, 4, .4), hexa('#95202f'), False)
    lid = np.vstack([oval(w * .5, w * .27, w * .15, w * .10, 30, np.pi, 2 * np.pi), [(w * .66, w * .30), (w * .34, w * .30)]])
    shaded(sheet, sheet.mask(lid), .76 - 1.2 * (x / w - .46), GILT, seed + 1)
    outline(sheet, lid, GILT[0], w * .011)
    d = np.hypot(x / w - .5, y / w - .145) / .045
    shaded(sheet, smooth(1.05, .95, d), .74 - .3 * (x / w - .5 + y / w - .145) / .045, GILT, seed + 2)
    for side in (-1, 1):
        ear = curve(np.array([(side * .24, .47), (side * .37, .46), (side * .36, .60), (side * .28, .64)]) * w + (w * .5, 0), 24)
        sheet.line(ear, hexa(stone[0]), w * .055), sheet.line(ear, hexa(stone[2]), w * .034)
    return sheet.picture()
