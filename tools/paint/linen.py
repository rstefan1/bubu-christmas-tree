"""The eighth tree: straw, string and linen, in a loft where the washing dries."""
import cv2
import numpy as np

from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from gifts import star
from ornaments import GOLD, loop, outline, rect, shaded
from rooms import box, plank

STRAW = ('#5a3a10', '#9a6a22', '#d8a844', '#f6d680', '#fff6cc')
LINEN = ('#6a5a42', '#a8936c', '#dac8a0', '#f6ebd0', '#fffdf4')
RED = ('#4a0c12', '#8a1a20', '#bf3532', '#e2705a', '#f8b8a0')
BLUE = ('#182c4a', '#2c4f7c', '#4c7cac', '#88b0d0', '#cfe2ee')
WICKER = ('#38200e', '#6e4420', '#a87238', '#d8a560', '#f6d8a0')
OAK = ('#2c170c', '#5a3319', '#8f5c32', '#c08c54', '#e6c08c')


def string(sheet, points, width=5, tones=LINEN):
    """A twisted string."""
    line = np.asarray(points, np.float64)
    sheet.line(line, hexa(tones[0]), width * 1.5), sheet.line(line, hexa(tones[2]), width)
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    for s in np.arange(0, far[-1], width * 1.3):
        k = min(int(np.searchsorted(far, s)), len(line) - 1)
        a, b = line[max(k - 1, 0)], line[k]
        way = (b - a) / (np.hypot(*(b - a)) + 1e-6)
        side = np.array([-way[1], way[0]]) * width * .42
        sheet.line([b - side - way * width * .3, b + side + way * width * .3], hexa(tones[4]), width * .22)


def stitches(sheet, line, tone='#bf3532', long=11, width=3.4):
    """A dashed line of thread along a shape."""
    line = np.asarray(line, np.float64)
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    at = lambda s: np.array([np.interp(s, far, line[:, 0]), np.interp(s, far, line[:, 1])])
    for s in np.arange(0, far[-1] - long, long * 1.7):
        sheet.line([at(s), at(s + long)], hexa(tone), width)


def weave(sheet, inside, seed, strong=.10, step=5.0):
    """The threads of coarse linen."""
    x, y = sheet.grid()
    threads = np.cos(x * 2 * np.pi / step) * .5 + np.cos(y * 2 * np.pi / step) * .5
    sheet.lay(hexa('#6a5434'), inside * np.clip(threads, 0, 1) * strong * (1 + noise(*x.shape, 30, seed, 1, 2)))


def straw_star(size=270, seed=801):
    """A star of straws tied with red thread."""
    sheet = Sheet(size, size * 1.12)
    cx, cy, r = size / 2, size * .60, size * .47
    loop(sheet, cx, size * .058, size * .044, size * .016)
    sheet.line([(cx, size * .10), (cx, cy - r * .8)], hexa(RED[2]), size * .012)
    rng = np.random.default_rng(seed)
    for ring, count, long in ((0, 8, .74), (1, 8, 1.0)):
        for k in range(count):
            a = np.pi * 2 * k / count + (np.pi / 8 if ring == 0 else 0)
            way, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
            for j in (-2, -1, 0, 1, 2):
                tip = np.array([cx, cy]) + way * r * long * (1 - .10 * abs(j)) + side * r * .085 * j
                foot = np.array([cx, cy]) + side * r * .022 * j
                middle = foot * .4 + tip * .6 + side * j * r * .012
                line = curve(np.array([foot, middle, tip]), 14)
                sheet.line(line, hexa(STRAW[0]), size * .026, size * .022)
                sheet.line(line, hexa(STRAW[2 + int(rng.integers(2))]), size * .019, size * .015)
                sheet.line(line - (size * .003, size * .003), hexa(STRAW[4]), size * .005)
            knot = np.array([cx, cy]) + way * r * long * .56
            for off in (-.016, .016):
                sheet.line([knot - side * r * .13 + way * r * off, knot + side * r * .13 + way * r * off], hexa(RED[1 if off < 0 else 2]), size * .015)
    for k in range(8):
        a = np.pi * k / 8
        way = np.array([np.cos(a), np.sin(a)]) * r * .15
        sheet.line([(cx, cy) - way, (cx, cy) + way], hexa(RED[1 + k % 3]), size * .016)
    return sheet.picture(), (cx, size * .014)


def string_globe(radius=126, tones=LINEN, seed=811):
    """A globe wound of string, with a small light inside."""
    size = radius * 2 + 20
    sheet = Sheet(size, size + radius * .40)
    cx, cy = size / 2, radius * 1.40 + 10
    loop(sheet, cx, radius * .13, radius * .11, radius * .04)
    x, y = sheet.grid()
    u, v = (x - cx) / radius, (y - cy) / radius
    far = np.hypot(u, v)
    shaded(sheet, smooth(1.0, .985, far), .78 - .55 * far + .1 * (-u - v), ('#5a2c0c', '#a4601c', '#eaa844', '#ffe08a', '#fff8d8'), seed, .06)
    rng = np.random.default_rng(seed)
    for k in range(46):
        # Big circles around the ball: only their near half is seen.
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        a = np.cross(n, [0, 0, 1])
        a /= np.linalg.norm(a) + 1e-9
        b = np.cross(n, a)
        t = np.linspace(0, 2 * np.pi, 70)
        p = np.outer(np.cos(t), a) + np.outer(np.sin(t), b)
        near = p[:, 2] > -.02
        start = int(np.argmin(near)) if not near.all() else 0
        order = np.roll(np.arange(70), -start)
        line = np.array([(cx + p[i, 0] * radius * .985, cy + p[i, 1] * radius * .985) for i in order if near[i]])
        if len(line) > 3:
            lit = 1 if (line[:, 0].mean() - cx) + (line[:, 1].mean() - cy) < 0 else 0
            sheet.line(line, hexa(tones[0]), radius * .056), sheet.line(line, hexa(tones[1 + (k + lit) % 3]), radius * .040), sheet.line(line - (1, 1), hexa(tones[4]), radius * .010)
    sheet.lay(hexa('#1c0c04'), smooth(1.0, .985, far) * smooth(.45, 1.2, far * .7 + .35 * (u + v)) * .55)
    cap = np.vstack([oval(cx, cy - radius * .98, radius * .24, radius * .09, 30)])
    shaded(sheet, sheet.mask(cap), .6, tones, seed + 3)
    outline(sheet, cap, tones[0], radius * .02)
    sheet.line([(cx, radius * .22), (cx, cy - radius)], hexa(tones[2]), radius * .05)
    return sheet.picture(), (cx, radius * .03)


def linen_heart(width=230, seed=821):
    """A stuffed heart of linen with red embroidery."""
    w = width
    sheet = Sheet(w * 1.08, w * 1.16)
    cx = w * .54
    loop(sheet, cx, w * .060, w * .050, w * .018)
    string(sheet, [(cx, w * .11), (cx, w * .33)], w * .020, RED)
    shape = curve(np.array([(0, .34), (-.10, .235), (-.27, .195), (-.43, .28), (-.475, .47), (-.38, .70), (-.18, .92), (0, 1.09), (.18, .92), (.38, .70), (.475, .47), (.43, .28), (.27, .195), (.10, .235), (0, .34)]) * w + (cx, 0), 160)
    x, y = sheet.grid()
    inside = sheet.mask(shape)
    shaded(sheet, inside, .84 - .42 * np.hypot((x - cx) / w + .10, y / w - .48) * 1.5 - .16 * (x - cx) / w, LINEN, seed, .04)
    weave(sheet, inside, seed, .16)
    outline(sheet, shape, LINEN[0], w * .013)
    middle = np.array([cx, w * .58])
    stitches(sheet, middle + (shape - middle) * .87, RED[2], w * .042, w * .015)
    for k in range(8):
        a = np.pi / 4 * k
        way = np.array([np.cos(a), np.sin(a)])
        side = np.array([-way[1], way[0]])
        petal = curve(np.array([middle + way * w * .035, middle + way * w * .10 + side * w * .034, middle + way * w * .175, middle + way * w * .10 - side * w * .034, middle + way * w * .035]), 26)
        sheet.poly(petal, hexa(RED[2] if k % 2 == 0 else BLUE[2]))
    sheet.poly(oval(*middle, w * .034, w * .034, 20), hexa('#e8b952'))
    for side in (-1, 1):
        for px, py in ((.27, .42), (.20, .80)):
            sheet.poly(star(cx + side * w * px, w * py, w * .040, 4, .3), hexa(RED[2]), False)
    return sheet.picture(), (cx, w * .010)


def linen_bird(width=260, seed=831):
    """A bird sewn of blue linen."""
    w = width
    sheet = Sheet(w * 1.10, w * 1.0)
    cx = w * .55
    x, y = sheet.grid()
    loop(sheet, cx, w * .055, w * .045, w * .017)
    string(sheet, [(cx, w * .10), (cx, w * .36)], w * .018)
    body = curve(np.array([(-.50, .52), (-.38, .44), (-.22, .42), (-.04, .335), (.12, .33), (.20, .25), (.32, .235), (.41, .30), (.42, .38), (.37, .55), (.22, .74), (0, .80), (-.20, .72), (-.36, .60), (-.52, .66), (-.50, .52)]) * w + (cx, 0), 160)
    inside = sheet.mask(body)
    beak = np.array([(.405, .315), (.505, .355), (.415, .385)]) * w + (cx, 0)
    shaded(sheet, sheet.mask(beak), .6, STRAW, seed)
    outline(sheet, beak, STRAW[0], w * .008)
    shaded(sheet, inside, .74 - .5 * (y / w - .45) - .16 * (x - cx) / w, BLUE, seed, .05)
    weave(sheet, inside, seed, .20)
    outline(sheet, body, BLUE[0], w * .012)
    wing = curve(np.array([(.14, .44), (-.02, .42), (-.20, .50), (-.30, .62), (-.10, .67), (.08, .62), (.16, .52), (.14, .44)]) * w + (cx, 0), 70)
    shaded(sheet, sheet.mask(wing), .80 - .4 * (y / w - .5), LINEN, seed + 1, .04)
    weave(sheet, sheet.mask(wing), seed, .16)
    outline(sheet, wing, LINEN[0], w * .010)
    middle = wing.mean(0)
    stitches(sheet, middle + (wing - middle) * .82, RED[2], w * .036, w * .013)
    for k in range(3):
        sheet.line([(cx - w * (.36 + .045 * k), w * (.535 + .01 * k)), (cx - w * (.44 + .03 * k), w * (.55 + .025 * k))], hexa(LINEN[3]), w * .012)
    d = np.hypot(x - cx - w * .31, y - w * .32) / (w * .026)
    sheet.lay(hexa('#1a1410'), smooth(1.05, .95, d))
    sheet.poly(oval(cx + w * .302, w * .312, w * .008, w * .008, 10), hexa('#ffffff'))
    for k in range(4):
        sheet.poly(star(cx + w * (.02 + .07 * k), w * (.735 - .035 * k), w * .026, 4, .35), hexa('#e8b952'), False)
    return sheet.picture(), (cx, w * .010)


def spool(width=190, tones=RED, seed=841):
    """A wooden spool full of thread."""
    w = width
    sheet = Sheet(w * 1.10, w * 1.36)
    cx = w * .55
    x, y = sheet.grid()
    loop(sheet, cx, w * .070, w * .058, w * .021)
    string(sheet, [(cx, w * .125), (cx, w * .28)], w * .024)
    a = np.clip((x - cx) / (w * .5), -1, 1)
    body = curve(np.array([(-.33, .40), (-.375, .60), (-.385, .75), (-.375, .92), (-.33, 1.10), (.33, 1.10), (.375, .92), (.385, .75), (.375, .60), (.33, .40)]) * w + (cx, 0), 80)
    body = np.array([(-.35, .40), (-.39, .60), (-.40, .75), (-.39, .92), (-.35, 1.10), (.35, 1.10), (.39, .92), (.40, .75), (.39, .60), (.35, .40)]) * w + (cx, 0)
    inside = sheet.mask(body)
    turns = np.cos((y + 7 * a * a - .06 * (x - cx)) * 2 * np.pi / (w * .044))
    shaded(sheet, inside, .60 - .34 * a - .18 * a * a + .13 * turns, tones, seed, .04)
    outline(sheet, body, tones[0], w * .012)
    for y0, y1 in ((.27, .41), (1.09, 1.23)):
        disc = np.vstack([oval(cx, w * y0, w * .49, w * .055, 40, np.pi, 2 * np.pi), oval(cx, w * y1, w * .49, w * .055, 40, 0, np.pi)])
        shaded(sheet, sheet.mask(disc), .66 - .36 * a, OAK, seed + 1, .08)
        outline(sheet, disc, OAK[0], w * .012)
    top = oval(cx, w * .275, w * .47, w * .048)
    shaded(sheet, sheet.mask(top), .84 - .2 * a, OAK, seed + 2, .06)
    end = curve(np.array([(.30, .98), (.46, 1.00), (.44, 1.16), (.36, 1.26), (.42, 1.33)]) * w + (cx, 0), 30)
    sheet.line(end, hexa(tones[1]), w * .024), sheet.line(end, hexa(tones[3]), w * .012)
    return sheet.picture(), (cx, w * .012)


def jar_lamp(width=170, seed=851):
    """A glass jar with a candle, its neck wound with string."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.62)
    cx = w * .56
    x, y = sheet.grid()
    loop(sheet, cx, w * .080, w * .066, w * .024)
    for side in (-1, 1):
        string(sheet, curve(np.array([(0, .15), (side * .24, .30), (side * .33, .50)]) * w + (cx, 0), 20), w * .026)
    glass = curve(np.array([(-.31, .48), (-.33, .58), (-.45, .70), (-.47, .95), (-.46, 1.35), (-.38, 1.50), (0, 1.53), (.38, 1.50), (.46, 1.35), (.47, .95), (.45, .70), (.33, .58), (.31, .48), (0, .46), (-.31, .48)]) * w + (cx, 0), 160)
    d = np.hypot((x - cx) / w, (y / w - 1.06) * .8)
    shaded(sheet, sheet.mask(glass), .98 - 1.15 * d, ('#4a2a1a', '#a85f1e', '#f0a83c', '#ffdc84', '#fffbe0'), seed, .05)
    candle = rect(cx - w * .13, w * 1.12, cx + w * .13, w * 1.46)
    shaded(sheet, sheet.mask(candle), .80 - .5 * (x - cx) / w, ('#a87a40', '#e0bc80', '#fbeac0', '#fffdf0'), seed + 1)
    flame = curve(np.array([(0, .80), (-.06, .97), (-.05, 1.07), (0, 1.10), (.05, 1.07), (.06, .97), (0, .80)]) * w + (cx, 0), 40)
    sheet.poly(flame, hexa('#ffb43c'))
    sheet.poly(np.array([cx, w * 1.02]) + (flame - (cx, w * 1.02)) * .6 + (0, w * .02), hexa('#fffbe0'))
    sheet.lay(hexa('#ffffff'), smooth(1.1, .5, np.hypot((x - cx + w * .33) / (w * .045), (y - w * .98) / (w * .22))) * .7)
    outline(sheet, glass, '#5a3a20', w * .018)
    for k in range(5):
        string(sheet, curve(np.array([(-.325, .485 + .028 * k), (0, .505 + .028 * k), (.325, .485 + .028 * k)]) * w + (cx, 0), 16), w * .026)
    for side in (-1, 1):
        lobe = curve(np.array([(0, .58), (side * .13, .50), (side * .22, .56), (side * .14, .64), (0, .60)]) * w + (cx, 0), 30)
        sheet.line(lobe, hexa(RED[1]), w * .036), sheet.line(lobe, hexa(RED[3]), w * .016)
    return sheet.picture(), (cx, w * .014)


def wicker(sheet, shape, seed, rows=11):
    """Woven willow inside a shape."""
    inside = sheet.mask(shape)
    x, y = sheet.grid()
    x0, y0 = shape.min(0)
    x1, y1 = shape.max(0)
    row = (y - y0) / (y1 - y0) * rows
    odd = np.floor(row) % 2
    wave = np.cos((x - x0) / (x1 - x0) * np.pi * 15 + odd * np.pi)
    part = row - np.floor(row)
    shaded(sheet, inside, .54 + .20 * wave + .30 * np.sin(np.pi * part) - .22 - .24 * ((x - x0) / (x1 - x0) - .5), WICKER, seed, .05)
    outline(sheet, shape, WICKER[0], (x1 - x0) * .012)


def basket(width=250, seed=861):
    """The basket that goes up and down. Bubu stands on its cushion, at the anchor."""
    w = width
    sheet = Sheet(w * 1.08, w * 1.32)
    cx, top = w * .54, w * .80
    x, y = sheet.grid()
    bow = curve(np.array([(-.44, .84), (-.42, .40), (-.24, .13), (0, .06), (.24, .13), (.42, .40), (.44, .84)]) * w + (cx, 0), 80)
    sheet.line(bow, hexa(WICKER[0]), w * .060), sheet.line(bow, hexa(WICKER[2]), w * .042)
    for k in range(0, 78, 3):
        a, b = bow[k], bow[k + 2]
        side = np.array([-(b - a)[1], (b - a)[0]])
        side = side / (np.hypot(*side) + 1e-6) * w * .021
        sheet.line([a - side, b + side], hexa(WICKER[3 + k % 2]), w * .012)
    cushion = curve(np.array([(-.43, .84), (-.38, .795), (-.12, .785), (.12, .785), (.38, .795), (.43, .84), (.38, .90), (-.38, .90), (-.43, .84)]) * w + (cx, 0), 70)
    shaded(sheet, sheet.mask(cushion), .72 - .3 * (x - cx) / w, RED, seed, .06)
    weave(sheet, sheet.mask(cushion), seed, .12)
    outline(sheet, cushion, RED[0], w * .010)
    shape = curve(np.array([(-.47, .87), (-.45, 1.02), (-.36, 1.24), (-.28, 1.285), (.28, 1.285), (.36, 1.24), (.45, 1.02), (.47, .87), (-.47, .87)]) * w + (cx, 0), 120)
    shape = np.array([(-.48, .87), (-.45, 1.05), (-.39, 1.22), (-.32, 1.28), (.32, 1.28), (.39, 1.22), (.45, 1.05), (.48, .87)]) * w + (cx, 0)
    wicker(sheet, shape, seed, 9)
    rim = curve(np.array([(-.50, .88), (0, .895), (.50, .88)]) * w + (cx, 0), 40)
    sheet.line(rim, hexa(WICKER[0]), w * .060), sheet.line(rim, hexa(WICKER[2]), w * .044)
    for k in range(0, 38, 2):
        sheet.line([rim[k] + (0, w * .018), rim[k + 1] - (0, w * .018)], hexa(WICKER[4]), w * .012)
    for k in range(3):
        cxk = cx + w * .22 * (k - 1)
        sheet.poly(star(cxk, w * 1.07, w * .055, 8, .4), hexa(LINEN[4]), False)
    return sheet.picture(), (cx, top)


def pull(width=210, seed=871):
    """A wooden bar on two strings: whoever stands on it pulls the rope. Anchored on the bar."""
    w = width
    sheet = Sheet(w * 1.10, w * 1.42)
    cx, bar = w * .55, w * .98
    x, y = sheet.grid()
    for side in (-1, 1):
        string(sheet, [(cx, w * .12), (cx + side * w * .40, bar + w * .02)], w * .030)
    shaded(sheet, sheet.mask(oval(cx, w * .12, w * .065, w * .075)), .7, LINEN, seed)
    outline(sheet, oval(cx, w * .12, w * .065, w * .075), LINEN[0], w * .012)
    log = rect(cx - w * .48, bar, cx + w * .48, bar + w * .115)
    shaded(sheet, sheet.mask(log), .86 - 5 * (y - bar) / w * .9 + .05 * np.cos(x / 7), OAK, seed, .10)
    outline(sheet, log, OAK[0], w * .014)
    for side in (-1, 1):
        shaded(sheet, sheet.mask(oval(cx + side * w * .48, bar + w * .0575, w * .036, w * .062)), .74, STRAW, seed + 1)
        outline(sheet, oval(cx + side * w * .48, bar + w * .0575, w * .036, w * .062), OAK[0], w * .011)
        for k in range(3):
            string(sheet, [(cx + side * w * (.36 + .035 * k), bar - w * .015), (cx + side * w * (.36 + .035 * k), bar + w * .13)], w * .022, RED)
    for k in range(9):
        off = (k - 4) / 4
        sheet.line(curve(np.array([(0, 1.10), (off * .05, 1.20), (off * .11, 1.38)]) * w + (cx, 0), 12), hexa(RED[1 + k % 3]), w * .020, w * .010)
    sheet.line([(cx - w * .05, w * 1.17), (cx + w * .05, w * 1.17)], hexa('#e8b952'), w * .026)
    return sheet.picture(), (cx, bar)


def pulley(width=120, seed=881):
    """A wooden pulley wheel. Anchored in its middle."""
    w = width
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    d = np.hypot(x - w / 2, y - w / 2) / w
    shaded(sheet, smooth(.48, .47, d), .62 - .4 * ((x + y) / w - 1) + .12 * np.cos(d * 60), OAK, seed, .08)
    sheet.lay(hexa(OAK[0]), smooth(.03, .015, np.abs(d - .465))), sheet.lay(hexa(OAK[0]), smooth(.02, .008, np.abs(d - .34)) * .8)
    for k in range(6):
        a = np.pi / 3 * k
        sheet.poly(oval(w / 2 + np.cos(a) * w * .22, w / 2 + np.sin(a) * w * .22, w * .055, w * .055, 20), hexa(OAK[0]))
    shaded(sheet, smooth(.095, .085, d), .8 - 2 * ((x + y) / w - 1), (GOLD['dark'], GOLD['mid'], GOLD['light'], GOLD['shine']), seed + 1)
    return sheet.picture(), (w / 2, w / 2)


def weight(width=100, seed=891):
    """A little sack of grain, the weight of the basket. Anchored at its knot."""
    w = width
    sheet = Sheet(w * 1.1, w * 1.4)
    cx = w * .55
    x, y = sheet.grid()
    sack = curve(np.array([(-.10, .26), (-.32, .42), (-.44, .80), (-.40, 1.16), (0, 1.28), (.40, 1.16), (.44, .80), (.32, .42), (.10, .26), (-.10, .26)]) * w + (cx, 0), 100)
    shaded(sheet, sheet.mask(sack), .66 - .4 * (x - cx) / w - .3 * (y / w - .8), LINEN, seed, .08)
    weave(sheet, sheet.mask(sack), seed, .24)
    outline(sheet, sack, LINEN[0], w * .022)
    ruff = curve(np.array([(-.10, .26), (-.22, .06), (0, .12), (.22, .06), (.10, .26), (-.10, .26)]) * w + (cx, 0), 40)
    shaded(sheet, sheet.mask(ruff), .7, LINEN, seed + 1, .08)
    outline(sheet, ruff, LINEN[0], w * .020)
    string(sheet, [(cx - w * .13, w * .27), (cx + w * .13, w * .27)], w * .06, RED)
    sheet.poly(star(cx, w * .82, w * .19, 8, .42), hexa(BLUE[2]), False)
    return sheet.picture(), (cx, w * .10)


def deck(width=120, seed=901):
    """A piece of the rope bridge: three boards and the rope under them. Anchored at the left of its top."""
    w = width
    sheet = Sheet(w, w * .36)
    x, y = sheet.grid()
    string(sheet, [(0, w * .27), (w, w * .27)], w * .052)
    for k in range(3):
        a = rect(w * (k / 3 + .012), w * .015, w * ((k + 1) / 3 - .012), w * .20)
        shaded(sheet, sheet.mask(a), .80 - 1.9 * (y / w) + .05 * k * (-1) ** k, OAK, seed + k, .12)
        outline(sheet, a, OAK[0], w * .016)
        for px in (.10, .24):
            sheet.poly(oval(w * (k / 3 + px), w * .07, w * .012, w * .012, 10), hexa(OAK[0]))
    return sheet.picture(), (0, w * .015)


def mouse(width=230, seed=911):
    """The surprise: a cloth mouse on a ball of wool."""
    w = width
    sheet = Sheet(w * 1.10, w * 1.42)
    cx = w * .55
    x, y = sheet.grid()
    grey = ('#4a4650', '#7c7682', '#b0a8b2', '#dcd6dc', '#f8f4f6')
    loop(sheet, cx, w * .058, w * .048, w * .018)
    for side in (-1, 1):
        string(sheet, [(cx, w * .10), (cx + side * w * .44, w * .98)], w * .018)
    ball = np.hypot(x - cx, y - w * 1.06) / (w * .33)
    shaded(sheet, smooth(1.01, .99, ball), .66 - .3 * ((x - cx) / w + (y / w - 1.06)) * 2, RED, seed, .05)
    for k in range(9):
        a = k * .7
        t = np.linspace(-1, 1, 20)
        n, m = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        line = np.array([cx, w * 1.06]) + (n[None] * (t * .97)[:, None] + m[None] * (.42 * np.sqrt(1 - t ** 2 * .94) * (-1) ** k)[:, None]) * w * .33
        sheet.line(line, hexa(RED[0]), w * .012), sheet.line(line + 1.5, hexa(RED[3]), w * .007)
    sheet.lay(hexa(RED[0]), smooth(.05, .02, np.abs(ball - .99)))
    tail = curve(np.array([(.20, .84), (.38, .86), (.44, .74), (.36, .66), (.42, .56)]) * w + (cx, 0), 40)
    sheet.line(tail, hexa(grey[0]), w * .034), sheet.line(tail, hexa('#e8a898'), w * .020)

    def blob(px, py, rx, ry, tones, lit=.72):
        gx, gy = (x - cx - px * w) / (rx * w), (y - py * w) / (ry * w)
        shaded(sheet, smooth(1.03, .97, np.hypot(gx, gy)), lit - .20 * (gx + 1.2 * gy), tones, seed + int(px * 90), .05)
        outline(sheet, oval(cx + px * w, py * w, rx * w, ry * w), tones[0], w * .009)
    blob(0, .74, .19, .17, grey)
    for side in (-1, 1):
        blob(side * .185, .365, .125, .125, grey), blob(side * .185, .372, .078, .080, ('#a85a50', '#e09a8c', '#f8c8b8'))
    blob(0, .50, .205, .175, grey)
    for side in (-1, 1):
        sheet.poly(oval(cx + side * w * .085, w * .475, w * .027, w * .032, 18), hexa('#1a1214'))
        sheet.poly(oval(cx + side * w * .085 - w * .008, w * .465, w * .010, w * .010, 10), hexa('#ffffff'))
        for k in (-1, 0, 1):
            sheet.line([(cx + side * w * .06, w * (.555 + .008 * k)), (cx + side * w * .26, w * (.545 + .030 * k))], hexa('#4a4650'), w * .007, w * .003)
        blob(side * .10, .87, .055, .040, ('#a85a50', '#e09a8c', '#f8c8b8')), blob(side * .085, .69, .040, .034, ('#a85a50', '#e09a8c', '#f8c8b8'))
    sheet.poly(oval(cx, w * .545, w * .026, w * .020, 16), hexa('#c4554c'))
    sheet.line(curve(np.array([(-.04, .585), (0, .605), (.04, .585)]) * w + (cx, 0), 12), hexa('#4a3a40'), w * .010)
    scarf = curve(np.array([(-.15, .625), (0, .665), (.15, .625), (.15, .665), (0, .710), (-.15, .665), (-.15, .625)]) * w + (cx, 0), 40)
    shaded(sheet, sheet.mask(scarf), .6, BLUE, seed + 5)
    outline(sheet, scarf, BLUE[0], w * .008)
    return sheet.picture(), (cx, w * .010)


def yarn(width=240, seed=921):
    """A wicker basket with balls of wool, on the floor."""
    w = width
    sheet = Sheet(w * 1.06, w * .82)
    cx = w * .53
    x, y = sheet.grid()
    for px, py, r, tones in ((-.24, .25, .17, RED), (.24, .25, .17, BLUE), (0, .20, .18, LINEN), (-.10, .33, .16, STRAW), (.13, .33, .16, RED)):
        d = np.hypot(x - cx - px * w, y - py * w) / (r * w)
        a = seed + px * 40
        turn = np.cos(((x - cx) * np.cos(a) + y * np.sin(a) + 4 * np.sin(y / 14)) / w * 160)
        shaded(sheet, smooth(1.01, .98, d), .66 - .34 * ((x - cx) / w - px + y / w - py) / r * .7 + .14 * turn, tones, int(a), .04)
        sheet.lay(hexa(tones[0]), smooth(.06, .02, np.abs(d - .985)))
    shape = np.array([(-.48, .34), (-.44, .60), (-.38, .78), (.38, .78), (.44, .60), (.48, .34)]) * w + (cx, 0)
    wicker(sheet, shape, seed, 8)
    rim = curve(np.array([(-.50, .35), (0, .37), (.50, .35)]) * w + (cx, 0), 30)
    sheet.line(rim, hexa(WICKER[0]), w * .062), sheet.line(rim, hexa(WICKER[3]), w * .040)
    return sheet.picture(), (cx, w * .33)


def folded(width=230, seed=931):
    """Folded linen, one over another."""
    w = width
    sheet = Sheet(w * 1.04, w * .70)
    cx = w * .52
    x, y = sheet.grid()
    for k, (tones, half) in enumerate(((BLUE, .48), (LINEN, .46), (RED, .47), (LINEN, .44))):
        y0 = w * (.52 - .15 * k)
        shape = curve(np.array([(-half, .02), (-half + .02, .0), (half - .02, .0), (half, .02), (half + .01, .08), (half, .145), (-half, .145), (-half - .01, .08), (-half, .02)]) * w + (cx, y0), 60)
        shaded(sheet, sheet.mask(shape), .76 - 1.8 * (y - y0) / w - .15 * (x - cx) / w, tones, seed + k, .06)
        weave(sheet, sheet.mask(shape), seed, .14)
        sheet.line([(cx - w * half * .96, y0 + w * .075), (cx + w * half * .92, y0 + w * .075)], hexa(tones[0]), w * .010)
        stitches(sheet, [(cx - w * half * .9, y0 + w * .115), (cx + w * half * .9, y0 + w * .115)], RED[2] if tones is not RED else LINEN[4], w * .04, w * .012)
        outline(sheet, shape, tones[0], w * .010)
    return sheet.picture(), (cx, w * .07)


def loft(width=1300, height=1500, seed=941):
    """A warm loft: beams, a round window, linen on lines, baskets and a loom."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    wall = ('#2a180e', '#54341c', '#80542e', '#a87a48', '#cca26c')
    boards = np.floor(x / 74)
    shaded(sheet, np.ones_like(x), .50 + .06 * np.sin(boards * 2.4) - .16 * smooth(500, 1500, y) - .12 * smooth(.0, 6, np.abs((x % 74) - 37) - 32), wall, seed, .06, .03)
    from rooms import evening_view
    # The round window.
    cx, cy, r = width * .5, height * .27, 176
    view = cv2.resize(np.asarray(evening_view(420, 420, 5), np.float32)[..., :3], (width // 3, width // 3))
    d = np.hypot(x - cx, y - cy)
    sheet.lay(mix(hexa('#2c3f7a'), hexa('#f0a070'), smooth(cy - r, cy + r * .9, y)[..., None]), smooth(r + 1, r - 1, d))
    snow = smooth(0, 3, y - (cy + r * .42 + 16 * np.sin(x / 60)))
    sheet.lay(mix(hexa('#aebfe4'), hexa('#6f86c0'), smooth(cy + 60, cy + r, y)[..., None]), snow * smooth(r + 1, r - 1, d))
    rng = np.random.default_rng(seed)
    for k in range(9):
        px = cx - r + 24 + 40 * k
        h = rng.uniform(36, 80)
        if abs(px - cx) < r * .86:
            sheet.poly(np.array([(px, cy + r * .40 - h), (px + h * .27, cy + r * .46), (px - h * .27, cy + r * .46)]), hexa('#2f4470'))
    ring = smooth(20, 17, np.abs(d - r - 8))
    shaded(sheet, ring, .62 - .3 * ((x - cx) + (y - cy)) / 400, OAK, seed + 1, .08)
    for a in ((cx - 6, cy - r, cx + 6, cy + r), (cx - r, cy - 6, cx + r, cy + 6)):
        shaded(sheet, sheet.mask(rect(*a)), .56, OAK, seed + 2)
    # Beams of the roof.
    for side in (-1, 1):
        shape = np.array([(.5 + side * .05, 0), (.5 + side * .13, 0), (.5 + side * .54, .33), (.5 + side * .54, .38)]) * (width, height)
        shaded(sheet, sheet.mask(shape), .40 + .1 * side * -1, OAK, seed + 3, .12)
        outline(sheet, shape, OAK[0], 5)
    plank(sheet, box(0, height * .455, width, height * .485), .50, seed + 5, OAK)
    # Linen on the lines.
    for row, (py, count) in enumerate(((.50, 6), (.105, 0))):
        if not count:
            continue
        t = np.linspace(0, 1, 60)
        line = np.stack([t * width, height * py + 26 * np.sin(np.pi * ((t * 3) % 1))], 1)
        string(sheet, line, 7)
        px = 40
        for k, (w, h, tones) in enumerate(((190, 230, LINEN), (120, 170, RED), (210, 260, LINEN), (150, 190, BLUE), (200, 240, LINEN), (120, 170, STRAW))):
            top = height * py + 26 * np.sin(np.pi * (((px + w / 2) / width * 3) % 1))
            sway = 10 * np.sin(k * 1.9)
            shape = np.vstack([[(px, top), (px + w, top)], [(px + w + sway, top + h)], np.stack([np.linspace(px + w + sway, px + sway, 20), top + h + 6 * np.sin(np.linspace(0, 9, 20))], 1)])
            shaded(sheet, sheet.mask(shape), .62 + .15 * np.cos((x - px) / w * 17 + k) - .10 * (y - top) / h, tones, seed + 10 + k, .04)
            for q in (0, 1):
                stitches(sheet, [(px + 14 + sway * .9, top + h - 18 - 12 * q), (px + w - 14 + sway * .9, top + h - 18 - 12 * q)], RED[2] if tones is not RED else LINEN[3], 14, 4)
            for q in (.12, .88):
                sheet.poly(rect(px + w * q - 5, top - 12, px + w * q + 5, top + 14), hexa(OAK[3]), False)
            px += w + 26
    # A shelf with baskets, and the loom.
    plank(sheet, box(0, height * .745, width, height * .758), .56, seed + 20, OAK)
    for k in range(7):
        bx, w = 50 + 184 * k, 128
        tones = (RED, BLUE, LINEN, STRAW)[k % 4]
        for j in range(3):
            dd = np.hypot(x - bx - 28 - 36 * j, y - height * .745 + 74 + 8 * (j % 2)) / 28
            shaded(sheet, smooth(1.02, .96, dd), .62 - .3 * dd + .12 * np.cos((x + y * (j - 1)) / 4), (RED, BLUE, STRAW, LINEN)[(k + j) % 4], seed + 30 + k * 3 + j)
        shape = np.array([(bx - 8, height * .745 - 66), (bx + w + 8, height * .745 - 66), (bx + w - 6, height * .745), (bx + 6, height * .745)])
        wicker(sheet, shape, seed + 60 + k, 6)
    plank(sheet, box(0, height * .92, width, height), .26, seed + 41, OAK)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.7)
    glow(picture, cx, cy + 40, 420, hexa('#ffb070'), .35)
    for px, py in ((width * .14, height * .40), (width * .86, height * .40)):
        glow(picture, px, py, 330, hexa('#ffb050'), .55), glow(picture, px, py, 40, hexa('#fff2c0'), 1.2)
    return np.clip(picture, 0, 1) * np.array([.84, .80, .76], np.float32)


def rag_rug(width=1024, height=300, seed=951):
    """A rug woven of rags, over old boards; it repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    pile = noise(height, width // 2, 7, seed, 4, 3)
    pile = np.hstack([pile, pile[:, ::-1]])
    shaded(sheet, np.ones_like(x), .34 + pile * .12, OAK, seed, 0, .03)
    for k in range(17):
        sheet.line([(k * 64, 0), (k * 64, height)], hexa(OAK[0]), 3)
    stripes = ((10, 26, RED), (26, 40, LINEN), (40, 52, BLUE), (52, 78, LINEN), (78, 92, STRAW), (92, 124, RED), (124, 136, LINEN), (136, 154, BLUE), (154, 178, LINEN), (178, 194, RED), (194, 204, STRAW))
    for y0, y1, tones in stripes:
        knots = np.cos(x * 2 * np.pi / 16 + (y0 % 3) * 2) * .10
        shaded(sheet, smooth(y0 - 1, y0 + 1, y) * smooth(y1 + 1, y1 - 1, y), .60 + knots + pile * .10 - .16 * y / height + .12 * np.sin(np.pi * (y - y0) / (y1 - y0)), tones, seed + y0, 0, .03)
    return sheet.picture()[..., :3]


# ---- things of the story ------------------------------------------------------------------------

def night_moon(size=175, seed=961):
    """The moon over the sleeping houses."""
    s = size
    sheet = Sheet(s, s)
    x, y = sheet.grid()
    d = np.hypot(x - s / 2, y - s / 2) / s
    shaded(sheet, smooth(.485, .475, d), .30 + .5 * (y / s) + .16 * smooth(.3, .1, np.hypot(x / s - .60, y / s - .34)), ('#0d1638', '#1c2c62', '#36508e', '#6d83b8', '#b4bfdc'), seed, .05)
    for px, py, r in ((.24, .30, .014), (.36, .18, .010), (.30, .47, .010), (.78, .52, .012), (.45, .36, .008), (.18, .46, .009)):
        sheet.poly(star(s * px, s * py, s * r * 2.2, 4, .35), hexa('#fff6d8'), False)
    m = np.hypot(x / s - .60, y / s - .33) / .135
    shaded(sheet, smooth(1.03, .97, m), .84 - .22 * m, ('#b08a3c', '#ecd07c', '#fff4c4', '#fffdf0'), seed + 1, .08)
    ball = smooth(.485, .475, d)
    for bx, by, w, h in ((.10, .62, .20, .24), (.28, .56, .18, .30), (.45, .64, .22, .22), (.64, .58, .20, .28)):
        shape = rect(s * bx, s * by, s * (bx + w), s * .97)
        shaded(sheet, sheet.mask(shape) * ball, .44 - .8 * (x / s - bx - .1), ('#1c1a34', '#3c3658', '#6c5c78', '#a08a94'), seed + 2)
        sheet.lay(hexa('#ffcf70'), sheet.mask(rect(s * (bx + w * .38), s * (by + .07), s * (bx + w * .62), s * (by + .13))) * ball)
    sheet.lay(hexa(GOLD['dark']), smooth(.020, .012, np.abs(d - .476))), sheet.lay(hexa(GOLD['light']), smooth(.012, .004, np.abs(d - .474)))
    return sheet.picture()


def palm_tree(size=185, seed=971):
    """A palm on golden sand."""
    s = size
    sheet = Sheet(s, s)
    x, y = sheet.grid()
    mound = np.vstack([oval(s * .5, s * .93, s * .36, s * .10, 40, np.pi, 2 * np.pi), [(s * .86, s * .96), (s * .14, s * .96)]])
    shaded(sheet, sheet.mask(mound), .7 - .5 * (x / s - .5), ('#8a5a22', '#c8924a', '#ecc684', '#fcecc0'), seed)
    outline(sheet, mound, '#7a4a1a', s * .010)
    t = np.linspace(0, 1, 30)
    trunk = np.stack([s * (.44 + .12 * t ** 1.5), s * (.90 - .56 * t)], 1)
    sheet.line(trunk, hexa('#3f2614'), s * .092, s * .064), sheet.line(trunk - (s * .006, 0), hexa('#94663a'), s * .070, s * .044)
    for k in range(3, 29, 3):
        sheet.line([trunk[k] - (s * .032, s * .010), trunk[k] + (0, s * .012), trunk[k] + (s * .032, -s * .010)], hexa('#5a3a1e'), s * .012)
    top = trunk[-1]
    for k in range(9):
        a = np.radians(200 - 27.5 * k)
        long = s * .37
        tip = top + (np.cos(a) * long, -np.sin(a) * long * .62 + long * .40)
        rib = curve(np.array([top, top + (np.cos(a) * long * .55, -np.sin(a) * long * .74), tip]), 20)
        half = np.sin(np.pi * np.linspace(0, 1, 20) ** .75) * s * .052
        way = np.gradient(rib, axis=0)
        way /= np.hypot(way[:, 0], way[:, 1])[:, None] + 1e-6
        side = np.stack([-way[:, 1], way[:, 0]], 1)
        leaf = np.vstack([rib + side * half[:, None], (rib - side * half[:, None])[::-1]])
        shaded(sheet, sheet.mask(leaf), .5 + .24 * np.sin(k * 2.3), ('#17401f', '#2f6b30', '#5a9a48', '#9cc870'), seed + k)
        outline(sheet, leaf, '#143418', s * .008)
        sheet.line(rib, hexa('#cfe49a'), s * .008)
    for px, py in ((-.03, .02), (.03, .025), (0, .045)):
        sheet.poly(oval(top[0] + s * px, top[1] + s * py, s * .024, s * .028, 16), hexa('#a8541c'))
    return sheet.picture()
