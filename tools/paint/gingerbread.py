"""The third tree: gingerbread with white icing, candy canes and small houses with a light inside."""
import cv2
import numpy as np

from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from ornaments import GOLD, GOLD_TONES, loop, outline, rect, shaded
from rooms import WOOD, box, evening_view, plank, window

DOUGH = ('#4f240e', '#8a4a1e', '#bd7434', '#dc9c56', '#f3c98a')
ICING = ('#a9958a', '#dccfc4', '#fff8ec', '#ffffff')
RED = ('#4a0810', '#97121e', '#cf2a2a', '#f0604e', '#ffb3a0')


def bake(sheet, points, seed, thick=.05, w=200, light=.62):
    """A biscuit: a darker side below, dough with tiny holes above."""
    x, y = sheet.grid()
    shaded(sheet, sheet.mask(points + (0, w * thick)), .16 + 0 * x, DOUGH, seed)
    low, high = points.min(0), points.max(0)
    inside = sheet.mask(points)
    edge = cv2.GaussianBlur(inside, (0, 0), w * .045 * sheet.fine)
    lit = light + .16 * (1 - (y - low[1]) / (high[1] - low[1]) * 1.6) - .10 * (x - low[0]) / (high[0] - low[0]) - .55 * smooth(.92, .50, edge)
    shaded(sheet, inside, lit, DOUGH, seed + 1, .10, .05)
    rng = np.random.default_rng(seed)
    crumbs = Sheet(sheet.width, sheet.height, sheet.fine)
    for _ in range(int((high - low).prod() / 260)):
        px, py = rng.uniform(low[0], high[0]), rng.uniform(low[1], high[1])
        r = rng.uniform(.5, 1.5)
        crumbs.poly(oval(px, py, r, r, 8), hexa('#7a3d18' if rng.random() < .6 else '#f0c48a'))
    sheet.lay(crumbs.rgb, crumbs.alpha * inside * .55)


def ice(sheet, line, thick, seed=1, color=ICING):
    """A thread of icing, round and shiny, with a shadow under it."""
    line = np.asarray(line, np.float64)
    sheet.line(line + (thick * .12, thick * .34), hexa('#5b2a10'), thick * 1.02)
    sheet.line(line, hexa(color[1]), thick)
    sheet.line(line - (0, thick * .08), hexa(color[2]), thick * .80)
    sheet.line(line - (thick * .10, thick * .22), hexa(color[3]), thick * .28)


def dot(sheet, x, y, r, tones=ICING):
    gx, gy = sheet.grid()
    sheet.poly(oval(x + r * .1, y + r * .3, r * 1.02, r * 1.02, 24), hexa('#5b2a10'))
    d = np.hypot(gx - x, gy - y) / r
    shaded(sheet, smooth(1.06, .94, d), .78 - .36 * ((gx - x) + 1.3 * (gy - y)) / r * .7, tones, 3, .03, .01)
    sheet.poly(oval(x - r * .28, y - r * .34, r * .20, r * .16, 12), hexa('#ffffff'))


def ribbon(sheet, cx, y0, y1, w):
    """The red ribbon by which a biscuit hangs."""
    for side in (-1, 1):
        sheet.line(curve(np.array([(cx, y0), (cx + side * w * .030, (y0 + y1) / 2), (cx, y1)]), 14), hexa('#7f121c'), w * .024)
        sheet.line(curve(np.array([(cx, y0), (cx + side * w * .030, (y0 + y1) / 2), (cx, y1)]), 14) - (w * .003, 0), hexa('#d23a38'), w * .012)


def heart(width=236, seed=81):
    w = width
    sheet = Sheet(w * 1.10, w * 1.30)
    cx = w * .55
    loop(sheet, cx, w * .085, w * .065, w * .022)
    ribbon(sheet, cx, w * .15, w * .36, w)
    t = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    shape = np.stack([16 * np.sin(t) ** 3, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], 1) / 33.5
    big = shape * w * (1.0, .98) + (cx, w * .71)
    bake(sheet, big, seed, w=w)
    inner = shape * w * .82 + (cx, w * .70)
    n = np.linspace(0, 1, 361)
    base = np.stack([np.interp(n * 120 % 120, np.arange(121), np.append(inner[:, k], inner[0, k])) for k in (0, 1)], 1)
    way = base - (cx, w * .70)
    ice(sheet, base + way / np.linalg.norm(way, axis=1)[:, None] * (np.cos(n * 2 * np.pi * 26) * w * .014)[:, None], w * .020)
    for k in range(6):
        a = k * np.pi / 3
        foot = np.array([cx, w * .68])
        petal = np.array([np.cos(a), np.sin(a)])
        side = np.array([-petal[1], petal[0]])
        leaf = curve([foot + petal * w * .045, foot + petal * w * .11 + side * w * .042, foot + petal * w * .19, foot + petal * w * .11 - side * w * .042, foot + petal * w * .045], 24)
        ice(sheet, leaf, w * .016)
    dot(sheet, cx, w * .68, w * .034, RED)
    for px, py in ((-.27, .56), (.27, .56), (0, .96)):
        dot(sheet, cx + w * px, w * py, w * .020)
    return sheet.picture(), (cx, w * .02)


def round_cookie(width=236, seed=82):
    w = width
    sheet = Sheet(w * 1.10, w * 1.30)
    cx, cy, r = w * .55, w * .78, w * .47
    loop(sheet, cx, w * .085, w * .065, w * .022)
    ribbon(sheet, cx, w * .15, w * .38, w)
    a = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    edge = r * (1 + .035 * np.cos(a * 16))
    bake(sheet, np.stack([cx + np.cos(a) * edge, cy + np.sin(a) * edge], 1), seed, w=w)
    for turn in range(6):
        way = turn * np.pi / 3 + np.pi / 6
        u, v = np.array([np.cos(way), np.sin(way)]), np.array([-np.sin(way), np.cos(way)])
        c = np.array([cx, cy])
        ice(sheet, [c, c + u * r * .74], w * .020)
        for far, long in ((.36, .17), (.56, .15)):
            for side in (-1, 1):
                ice(sheet, [c + u * r * far, c + u * r * (far + long * .8) + side * v * r * long], w * .016)
        dot(sheet, *(c + u * r * .80), w * .020)
        between = way + np.pi / 6
        dot(sheet, cx + np.cos(between) * r * .74, cy + np.sin(between) * r * .74, w * .015, RED)
    dot(sheet, cx, cy, w * .030, RED)
    return sheet.picture(), (cx, w * .02)


def man(width=226, seed=83):
    w = width
    sheet = Sheet(w * 1.12, w * 1.50)
    cx = w * .56
    loop(sheet, cx, w * .085, w * .065, w * .022)
    ribbon(sheet, cx, w * .15, w * .30, w)
    half = np.array([(0, .26), (.11, .275), (.19, .36), (.185, .48), (.12, .56), (.20, .60), (.40, .58), (.48, .64), (.46, .74), (.36, .78), (.21, .78), (.20, .92), (.28, 1.14), (.34, 1.30), (.26, 1.41), (.13, 1.39), (.05, 1.18), (0, 1.10)])
    points = np.vstack([half, (half * (-1, 1))[::-1][1:-1]])
    body = curve(np.vstack([points, points[:1]]) * w + (cx, 0), 200)
    bake(sheet, body, seed, w=w)
    for side in (-1, 1):
        sheet.poly(oval(cx + side * w * .070, w * .40, w * .020, w * .024, 18), hexa('#2e1408'))
        sheet.poly(oval(cx + side * w * .066, w * .394, w * .006, w * .006, 8), hexa('#ffffff'))
        sheet.lay(hexa('#d2502c'), smooth(1, 0, np.hypot(sheet.grid()[0] - cx - side * w * .115, sheet.grid()[1] - w * .455) / (w * .045)) * .5)
        ice(sheet, curve(np.array([(side * .40, .60), (side * .37, .68), (side * .40, .755)]) * w + (cx, 0), 14), w * .016)
        ice(sheet, curve(np.array([(side * .12, 1.33), (side * .22, 1.27), (side * .315, 1.26)]) * w + (cx, 0), 14), w * .016)
    ice(sheet, curve(np.array([(-.075, .465), (0, .505), (.075, .465)]) * w + (cx, 0), 16), w * .014)
    scarf = curve(np.array([(-.15, .545), (0, .60), (.15, .545), (.155, .60), (0, .665), (-.155, .60), (-.15, .545)]) * w + (cx, 0), 50)
    x, y = sheet.grid()
    shaded(sheet, sheet.mask(scarf), .7 - 1.8 * (y / w - .6) - .4 * (x - cx) / w, RED, seed + 3)
    for py in (.76, .88, 1.0):
        dot(sheet, cx, w * py, w * .024)
    return sheet.picture(), (cx, w * .02)


def cane(width=190, seed=84):
    """A candy cane that hangs from its bend, with a green bow. It is wide on top, so that Bubu can stand."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.72)
    cx = w * .56
    x, y = sheet.grid()
    loop(sheet, cx, w * .10, w * .08, w * .026)
    path = curve(np.array([(-.33, .86), (-.345, .60), (-.27, .37), (-.06, .285), (.17, .31), (.31, .47), (.335, .72), (.335, 1.10), (.335, 1.58)]) * w + (cx, 0), 160)
    far = np.full(x.shape, 1e9, np.float32)
    along = np.zeros_like(x)
    long = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
    ways = np.gradient(path, axis=0)
    for k in range(len(path)):
        d = np.hypot(x - path[k, 0], y - path[k, 1])
        near = d < far
        far = np.where(near, d, far)
        way = ways[k] / np.hypot(*ways[k])
        off = (x - path[k, 0]) * way[0] + (y - path[k, 1]) * way[1]
        aside = (y - path[k, 1]) * way[0] - (x - path[k, 0]) * way[1]
        along = np.where(near, long[k] + off + aside * .7, along)
    r = w * .105
    body = smooth(r + .7, r - .7, far)
    stripe = smooth(.16, .26, np.abs(((along / (w * .30)) % 1) - .5))
    light = .86 - .50 * smooth(.35, 1, far / r) - .18 * smooth(-.4, .5, (x - cx) / w)
    shaded(sheet, body, light, ('#8d7f86', '#c9bcc0', '#fbf3ee', '#ffffff'), seed, .03, .015)
    shaded(sheet, body * stripe, light, RED, seed + 1, .03, .015)
    sheet.lay(hexa('#ffffff'), smooth(r * .30, r * .12, np.abs(far - r * .42)) * smooth(0, -w * .01, (x - np.interp(y, [0, w * 2], [cx, cx])) * 0 - 1) * body * .28)
    sheet.lay(hexa('#4d0a12'), smooth(r * .80, r, far) * body * .28)
    bx, by = cx + w * .335, w * .84
    for side in (-1, 1):
        wing = curve(np.array([(0, 0), (.09, -.11), (.22, -.12), (.23, .03), (.11, .06), (0, 0)]) * w * (side, 1) + (bx, by), 40)
        wing[:, 0] = np.minimum(wing[:, 0], w * 1.10)
        shaded(sheet, sheet.mask(wing), .66 - 1.6 * (y - by) / w, ('#0f2a1e', '#1f5a38', '#3f8d55', '#8cc887'), seed + 2)
        outline(sheet, wing, '#0c2016', w * .010)
        tail = np.array([(0, .02), (side * .05, .04), (side * .13, .26), (side * .07, .23), (side * .03, .27)]) * w + (bx, by)
        shaded(sheet, sheet.mask(tail), .5 - 1.0 * (y - by - .1 * w) / w, ('#0f2a1e', '#1f5a38', '#3f8d55', '#8cc887'), seed + 3)
    dot(sheet, bx, by, w * .045, GOLD_TONES)
    return sheet.picture(), (cx, w * .02)


def candy(width=280, seed=85, tones=RED):
    """A round sweet in its paper."""
    w = width
    sheet = Sheet(w * 1.06, w * .86)
    cx, cy, r = w * .53, w * .52, w * .27
    x, y = sheet.grid()
    loop(sheet, cx, w * .07, w * .052, w * .018)
    sheet.line([(cx, w * .12), (cx, w * .27)], hexa(GOLD['mid']), w * .016)
    for side in (-1, 1):
        fan = np.array([(.20, -.05), (.36, -.17), (.42, -.12), (.48, -.17), (.47, -.06), (.51, 0), (.47, .06), (.48, .17), (.42, .12), (.36, .17), (.20, .05)]) * w * (side, 1) + (cx, cy)
        ray = np.arctan2(y - cy, np.abs(x - cx) - w * .20)
        shaded(sheet, sheet.mask(fan), .62 + .26 * np.cos(ray * 16), ('#8d6f76', '#d9c2c2', '#fff4ee', '#ffffff'), seed, .05)
        shaded(sheet, sheet.mask(fan) * smooth(.15, .4, np.cos(ray * 8)), .60, tones, seed + 1, .05)
        outline(sheet, fan, tones[1], w * .006)
    u, v = (x - cx) / r, (y - cy) / r
    d = np.hypot(u, v)
    ball = smooth(1.01, .99, d)
    lit = .24 + .72 * np.clip(-.42 * u - .52 * v + .66 * np.sqrt(np.clip(1 - d ** 2, 0, 1)), 0, 1)
    swirl = np.cos(np.arctan2(v, u) * 6 + d * 3.4)
    shaded(sheet, ball, lit + .22, ('#8d6f76', '#d9c2c2', '#fff4ee', '#ffffff'), seed + 2, .03)
    shaded(sheet, ball * smooth(-.12, .12, swirl), lit, tones, seed + 3, .03)
    sheet.lay(hexa('#ffffff'), smooth(1.1, .6, np.hypot((u * .8 - v * .6) / .26, (u * .6 + v * .8 + .60) / .12)) * .85 * ball)
    outline(sheet, oval(cx, cy, r, r), tones[0], w * .006)
    return sheet.picture(), (cx, w * .012)


def cabin(width=270, lit=True, seed=86):
    """A gingerbread house. Only one of them has a light in its windows and smoke in its chimney."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.26)
    cx, ridge, eave = w * .56, w * .26, w * .62
    x, y = sheet.grid()
    loop(sheet, cx, w * .085, w * .065, w * .022)
    ribbon(sheet, cx, w * .14, w * .27, w)
    chimney = rect(cx + w * .20, w * .20, cx + w * .32, w * .42)
    shaded(sheet, sheet.mask(chimney), .55 - .8 * (x - cx - w * .26) / w, DOUGH, seed)
    ice(sheet, [(cx + w * .185, w * .20), (cx + w * .335, w * .20)], w * .040)
    wall = rect(cx - w * .39, eave - w * .06, cx + w * .39, w * 1.16)
    bake(sheet, wall, seed + 1, .03, w)
    pane = ('#c0691c', '#f6b54a', '#ffe89e', '#fffce4') if lit else ('#22161a', '#3a2a30', '#54444a', '#6e5f64')
    for side in (-1, 1):
        px, py, s = cx + side * w * .225, w * .80, w * .078
        a = np.vstack([oval(px, py - s * .3, s, s, 20, np.pi, 2 * np.pi), [(px + s, py + s * 1.1), (px - s, py + s * 1.1)]])
        shaded(sheet, sheet.mask(a), .96 - .35 * np.hypot(x - px, y - py) / s, pane, seed + 2)
        ice(sheet, np.vstack([a, a[:1]]), w * .018)
        ice(sheet, [(px, py - s * 1.1), (px, py + s)], w * .010), ice(sheet, [(px - s, py + s * .05), (px + s, py + s * .05)], w * .010)
    door = np.vstack([oval(cx, w * .90, w * .085, w * .10, 20, np.pi, 2 * np.pi), [(cx + w * .085, w * 1.16), (cx - w * .085, w * 1.16)]])
    shaded(sheet, sheet.mask(door), .60 - 1.4 * (x - cx) / w, ('#3c1410', '#7d2a20', '#b8483a', '#e08a70'), seed + 3)
    ice(sheet, door, w * .018)
    dot(sheet, cx + w * .045, w * 1.03, w * .014, GOLD_TONES)
    ice(sheet, np.stack([cx + np.linspace(-.39, .39, 60) * w, w * (1.15 + .012 * np.cos(np.linspace(0, 44, 60)))], 1), w * .024)
    roof = np.array([(cx - w * .37, ridge), (cx + w * .37, ridge), (cx + w * .52, eave), (cx - w * .52, eave)])
    bake(sheet, roof, seed + 4, .03, w, .50)
    for r in range(3):
        t = (r + .62) / 3
        half, py = w * (.37 + .15 * t), ridge + (eave - ridge) * t
        n = 6 + r
        for k in range(n):
            a = cx - half + half * 2 * (k + .5) / n
            ice(sheet, np.stack([a + half / n * np.cos(np.linspace(np.pi, 0, 14)) * .94, py - w * .035 + w * .042 * np.sin(np.linspace(0, np.pi, 14))], 1), w * .015)
    for k in range(9):
        dot(sheet, cx + w * (-.32 + .08 * k), ridge + w * .055, w * .016, (RED, ICING, ('#0f3a24', '#1f7a48', '#58b878', '#b8f0c0'))[k % 3])
    t = np.linspace(-1, 1, 60)
    snow = np.vstack([np.stack([cx + w * .40 * t, ridge - w * .035 + w * .012 * np.abs(t) ** 3], 1), np.stack([cx + w * .40 * t[::-1], ridge + w * (.018 + .014 * np.cos(t[::-1] * 15))], 1)])
    shaded(sheet, sheet.mask(snow), .85 - 3.4 * (y - ridge) / w, ICING, seed + 6, .03)
    drip = np.vstack([[(cx - w * .53, eave - w * .02), (cx + w * .53, eave - w * .02)], np.stack([cx + w * .53 * np.linspace(1, -1, 90), eave + w * (.034 + .026 * np.cos(np.linspace(0, 60, 90)))], 1)])
    shaded(sheet, sheet.mask(drip), .92 - 4 * (y - eave) / w, ICING, seed + 7, .03)
    picture = sheet.picture()
    if lit:
        color, cover = picture[..., :3].copy(), picture[..., 3:]
        for side in (-1, 1):
            glow(color, cx + side * w * .225, w * .80, w * .24, hexa('#ffb040'), .55)
        picture = np.dstack([color, cover])
    else:
        picture[..., :3] *= (.86, .84, .92)
    return picture, (cx, w * .02)


def biscuit(width=172, seed=88):
    """A stepping stone of dough; it does not hold for long."""
    w = width
    sheet = Sheet(w * 1.08, w * .52)
    t = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    shape = np.stack([w * .54 + w * .49 * np.sign(c) * np.abs(c) ** .45, w * .20 + w * .155 * np.sign(s) * np.abs(s) ** .6 + w * .010 * np.cos(t * 22)], 1)
    bake(sheet, shape, seed, .11, w, .70)
    wave = np.linspace(-.40, .40, 80)
    ice(sheet, np.stack([w * (.54 + wave), w * (.20 + .055 * np.sin(wave * 32))], 1), w * .026)
    return sheet.picture(), (w * .54, w * .12)


def crumb(size=40, seed=89):
    sheet = Sheet(size, size)
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, 9, endpoint=False)
    r = size * rng.uniform(.28, .46, 9)
    bake(sheet, np.stack([size / 2 + np.cos(a) * r, size / 2 + np.sin(a) * r], 1), seed, .06, size * 2)
    return sheet.picture()


def jar(width=190, seed=90):
    """A glass jar with sweets and a cloth on its lid."""
    w = width
    sheet = Sheet(w * 1.16, w * 1.10)
    cx, lid, low = w * .58, w * .16, w * 1.05
    x, y = sheet.grid()
    glass = curve(np.array([(-.34, .30), (-.44, .42), (-.45, .90), (-.36, 1.04), (.36, 1.04), (.45, .90), (.44, .42), (.34, .30), (-.34, .30)]) * w + (cx, 0), 120)
    inside = sheet.mask(glass)
    shaded(sheet, inside, .5 - .4 * (x - cx) / w, ('#3a4a58', '#68808c', '#a6bfc4', '#e4f0ee'), seed)
    rng = np.random.default_rng(seed)
    sweets = Sheet(sheet.width, sheet.height)
    for k in range(60):
        px, py = cx + rng.uniform(-.40, .40) * w, rng.uniform(.46, 1.0) * w
        d = np.hypot(x - px, y - py) / (w * .072)
        shaded(sweets, smooth(1.03, .96, d), .7 - .3 * ((x - px) + (y - py)) / (w * .072), (RED, GOLD_TONES, ('#0f3a24', '#1f7a48', '#58b878', '#b8f0c0'), ICING)[k % 4], seed + k, .03)
    sheet.lay(sweets.rgb, sweets.alpha * inside)
    sheet.lay(hexa('#dff2f4'), smooth(.05, .02, np.abs((x - cx) / w + .33)) * inside * .5)
    outline(sheet, glass, '#2b3b46', w * .012)
    cloth = np.vstack([[(cx - w * .36, lid), (cx + w * .36, lid)], np.stack([cx + w * np.linspace(.50, -.50, 60), w * (.37 + .030 * np.cos(np.linspace(0, 40, 60)))], 1)])
    check = np.where((np.floor(x / (w * .055)) + np.floor(y / (w * .055))) % 2, .30, -.02)
    shaded(sheet, sheet.mask(cloth), .60 + check - .3 * (x - cx) / w, ('#6a0f18', '#b82a30', '#f0a89a', '#fff2e8'), seed + 1, .05)
    outline(sheet, cloth, '#5a0d14', w * .010)
    return sheet.picture(), (cx, lid)


def sack(width=230, seed=91):
    """A sack of flour."""
    w = width
    sheet = Sheet(w * 1.16, w * 1.02)
    cx, lid = w * .58, w * .13
    x, y = sheet.grid()
    linen = ('#6d5539', '#a88a5e', '#d6bb8c', '#f2e2bf')
    body = curve(np.array([(-.36, .20), (-.45, .50), (-.50, .86), (-.36, .98), (.36, .98), (.50, .86), (.45, .50), (.36, .20), (0, .26), (-.36, .20)]) * w + (cx, 0), 120)
    shaded(sheet, sheet.mask(body), .74 - .42 * (x - cx) / w - .3 * (y / w - .6) + .06 * np.cos(x / w * 150) * np.cos(y / w * 150), linen, seed, .10)
    outline(sheet, body, '#5a452d', w * .010)
    flour = curve(np.array([(-.37, .22), (-.24, .12), (0, .09), (.24, .12), (.37, .22), (.20, .29), (0, .31), (-.20, .29), (-.37, .22)]) * w + (cx, 0), 60)
    shaded(sheet, sheet.mask(flour), .84 - 1.6 * (y / w - .2), ('#b5a08c', '#e2d3c0', '#fff9ee', '#ffffff'), seed + 1, .05)
    for side in (-1, 1):
        fold = curve(np.array([(0, .29), (side * .20, .26), (side * .38, .18), (side * .42, .27), (side * .22, .37), (0, .39)]) * w + (cx, 0), 40)
        shaded(sheet, sheet.mask(fold), .66 - 1.0 * (y / w - .3), linen, seed + 2)
        outline(sheet, fold, '#5a452d', w * .008)
    fx, fy = cx, w * .66
    for k in range(5):
        for side in (-1, 1):
            foot = np.array([fx, fy + w * (.14 - .06 * k)])
            tip = foot + np.array([side * .085, -.075]) * w
            leaf = curve([foot, (foot + tip) / 2 + np.array([side * .012, .028]) * w, tip, (foot + tip) / 2 - np.array([side * .012, .020]) * w, foot], 20)
            sheet.poly(leaf, hexa('#a8662a'), False)
    sheet.line([(fx, fy + w * .24), (fx, fy - w * .16)], hexa('#a8662a'), w * .012)
    return sheet.picture(), (cx, lid)


def copper(width=260, seed=92):
    """A copper pot with its lid."""
    w = width
    sheet = Sheet(w * 1.30, w * .86)
    cx, lid = w * .65, w * .17
    x, y = sheet.grid()
    tones = ('#3e160c', '#8a3a1c', '#c96a34', '#f0a466', '#ffe0ba')
    side = .56 + .30 * np.cos((x - cx) / w * 5.2 + .8) - .12 * (y / w - .5)
    for s in (-1, 1):
        d = np.hypot((x - cx - s * w * .50) / (w * .10), (y - w * .46) / (w * .085))
        shaded(sheet, smooth(.18, .10, np.abs(d - .85)), .6 - .5 * (y / w - .46), tones, seed)
    body = curve(np.array([(-.46, .27), (-.47, .60), (-.40, .78), (0, .82), (.40, .78), (.47, .60), (.46, .27)]) * w + (cx, 0), 90)
    shaded(sheet, sheet.mask(body), side, tones, seed + 1, .06)
    outline(sheet, body, tones[0], w * .008)
    top = curve(np.array([(-.49, .28), (-.36, .19), (0, .165), (.36, .19), (.49, .28), (0, .32), (-.49, .28)]) * w + (cx, 0), 80)
    shaded(sheet, sheet.mask(top), side + .12, tones, seed + 2, .06)
    outline(sheet, top, tones[0], w * .008)
    return sheet.picture(), (cx, lid)


def kitchen(width=1300, height=1500, seed=93):
    """A warm bakery: an oven, shelves with jars, copper pans, a window."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    wall = .54 + noise(height, width, 220, seed, 1.4, 5) * .05 - .24 * smooth(.40, .03, y / height)
    shaded(sheet, np.ones_like(x), wall, ('#3a1f1c', '#6b3f33', '#9b6650', '#c69072', '#e6b893'), seed, .05, .02)
    # White and blue tiles as high as the table.
    size = width / 16
    u, v = (x % size) / size, ((y - height * .60) % size) / size
    tile = smooth(0, .05, np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)))
    flower = smooth(.05, -.02, np.hypot(u - .5, v - .5) - .22 - .10 * np.cos(np.arctan2(v - .5, u - .5) * 4))
    part = smooth(height * .60, height * .602, y)
    shaded(sheet, part, .30 + .46 * tile - .10 * (y / height - .6), ('#4a3a3c', '#8d7a74', '#cdbba8', '#efe2cc'), seed + 1, .06, .02)
    sheet.lay(hexa('#4f6f8c'), part * flower * .55)
    plank(sheet, box(0, height * .585, width, height * .612), .58, seed + 2)
    window(sheet, width * .39, height * .22, width * .24, height * .27, 11)
    # The oven of bricks.
    ox, oy, ow, oh = width * .66, height * .46, width * .33, height * .46
    brick = ('#3d1810', '#74301f', '#a54e33', '#cc7a55')
    shaded(sheet, sheet.mask(box(ox, oy, ox + ow, oy + oh)), .22 + 0 * x, brick, seed + 3)
    rows = 13
    for r in range(rows):
        for c in range(6):
            a = ox + ow * (c - (.5 if r % 2 else 0)) / 5
            b = box(max(ox, a + 3), oy + oh * r / rows + 3, min(ox + ow, a + ow / 5 - 3), oy + oh * (r + 1) / rows - 3)
            if b[1, 0] - b[0, 0] > 8:
                shaded(sheet, sheet.mask(b), .52 + .16 * np.sin(r * 5.1 + c * 2.7), brick, seed + r + c, .10)
    mouth = np.vstack([oval(ox + ow / 2, oy + oh * .52, ow * .30, oh * .20, 40, np.pi, 2 * np.pi), [(ox + ow * .80, oy + oh * .74), (ox + ow * .20, oy + oh * .74)]])
    sheet.poly(mouth + (0, 0), hexa('#120806'))
    heat = np.hypot((x - ox - ow / 2) / (ow * .30), (y - oy - oh * .74) / (oh * .34))
    shaded(sheet, sheet.mask(mouth), 1.0 - .95 * heat, ('#1c0a06', '#7a2208', '#e07018', '#ffcf62', '#fff4c4'), seed + 4, .24)
    plank(sheet, box(ox - ow * .04, oy - height * .02, ox + ow * 1.04, oy), .64, seed + 5)
    # Shelves with jars.
    for r, py in enumerate((.30, .42, .54)):
        for k in range(5):
            px, s = width * (.055 + .062 * k), width * .022
            tones = (RED, ('#2f4a2a', '#5d7d46', '#93b06c', '#cfe0a8'), GOLD_TONES, ('#3a2244', '#684478', '#9c78ac', '#d8c0e0'), DOUGH)[(k + r * 2) % 5]
            shaded(sheet, sheet.mask(box(px - s, height * py - s * 2.7, px + s, height * py)), .55 - .5 * (x - px) / s * .5, tones, seed + 20 + k + r * 5)
            shaded(sheet, sheet.mask(box(px - s * .8, height * py - s * 3.2, px + s * .8, height * py - s * 2.7)), .6, ICING[:1] + DOUGH[2:], seed + 40)
        plank(sheet, box(width * .02, height * py, width * .345, height * (py + .011)), .62, seed + 50 + r)
    # A rail with copper pans.
    sheet.line([(width * .66, height * .235), (width * .98, height * .235)], hexa('#2a1a16'), 8)
    for k in range(4):
        px, py, r = width * (.70 + .082 * k), height * (.315 + .012 * (k % 2)), width * (.034 - .003 * k)
        sheet.line([(px, height * .235), (px, py - r)], hexa('#5a2a16'), 7)
        d = np.hypot(x - px, y - py) / r
        shaded(sheet, smooth(1.02, .98, d), .72 - .32 * ((x - px) + (y - py)) / r - .2 * smooth(.7, .8, d), ('#3e160c', '#8a3a1c', '#c96a34', '#f0a466', '#ffe0ba'), seed + 60 + k)
    # A table with gingerbread.
    plank(sheet, box(width * .03, height * .765, width * .56, height * .795), .64, seed + 70)
    for px in (.05, .51):
        plank(sheet, box(width * px, height * .795, width * (px + .03), height * .93), .42, seed + 71, along=False)
    for k in range(6):
        px, py, r = width * (.09 + .083 * k), height * .752, width * .028
        shaded(sheet, sheet.mask(oval(px, py, r, r * .72)), .62 - .5 * (y - py) / r, DOUGH, seed + 80 + k)
        sheet.line(oval(px, py, r * .66, r * .44, 30), hexa('#fff4e4'), 3)
    ceiling = height * .115
    plank(sheet, box(0, 0, width, ceiling), .22, seed + 90)
    for k, a in enumerate((.10, .37, .64, .90)):
        plank(sheet, box(width * (a - .02), 0, width * (a + .02), ceiling * 1.12), .44, seed + 91 + k, along=False)
    for k in range(5):
        plank(sheet, box(0, height * (.92 + .016 * k), width, height * (.936 + .016 * k)), .32, seed + 96 + k)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.7)
    glow(picture, ox + ow / 2, oy + oh * .66, width * .34, hexa('#ff8a30'), .8)
    glow(picture, width * .51, height * .35, width * .30, hexa('#7f86c4'), .26)
    for px in (.20, .56):
        sheet_y = height * .19
        cv2.line(picture, (int(width * px), 0), (int(width * px), int(sheet_y)), (.10, .06, .05), 4)
        glow(picture, width * px, sheet_y, width * .26, hexa('#ffbe70'), .75), glow(picture, width * px, sheet_y, width * .03, hexa('#fff4d8'), 1.3)
    return np.clip(picture, 0, 1) * np.array([.86, .82, .86], np.float32)


def tiles(width=1024, height=300, seed=99):
    """The kitchen floor: a strip of cloth with hearts on warm tiles; it repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    wave = noise(height, width // 2, 40, seed, 2, 3)
    wave = np.hstack([wave, wave[:, ::-1]])
    size = 128
    u, v = (x % size) / size, (y % (size * .72)) / (size * .72)
    joint = smooth(0, .03, np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)))
    check = ((np.floor(x / size) + np.floor(y / (size * .72))) % 2) * .12
    shaded(sheet, np.ones_like(x), (.42 + check + wave * .09) * (.45 + .55 * joint) - .25 * y / height, ('#2a120c', '#5a2b1c', '#8c4a30', '#b8734c', '#dca37a'), seed, 0, .02)
    top, low = 20, 150
    weave = .92 + .08 * np.sin(x * 2 * np.pi / 4) * np.sin(y * 1.9)
    band = smooth(top - .5, top + .5, y) * smooth(low + .5, low - .5, y)
    sheet.lay(hexa('#e9dcc2') * (weave * (1.02 - .25 * y / height))[..., None], band)
    for a, b in ((22, 34), (136, 148)):
        sheet.lay(hexa('#a52a30') * weave[..., None], smooth(a - .5, a + .5, y) * smooth(b + .5, b - .5, y))
    t = np.linspace(0, 2 * np.pi, 40)
    shape = np.stack([16 * np.sin(t) ** 3, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], 1)
    for k in range(16):
        c = (k + .5) * 64
        sheet.poly(shape * (1.05 if k % 2 else .7) + (c, 86), hexa('#a52a30'), False)
        for py in (52, 120):
            sheet.poly([(c - 32, py - 6), (c - 26, py), (c - 32, py + 6), (c - 38, py)], hexa('#a52a30'))
    return sheet.picture()[..., :3]


# ---- things of the story ------------------------------------------------------------------------

def gate(size=165, seed=101):
    """The gate of a city: two towers and an open arch."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    clay = ('#5f3d24', '#a07040', '#d6a669', '#f8dda8')
    for side in (-1, 1):
        cx = w * (.5 + side * .33)
        edge = [(cx - w * .135 + w * .27 * j / 6, w * (.17 if (j % 2) else .115)) for j in range(7)]
        tower = np.array(edge + [(cx + w * .135, w * .92), (cx - w * .135, w * .92)])
        shaded(sheet, sheet.mask(tower), .74 - 1.4 * (x - cx) / w * .8 - .2 * (y / w - .5), clay, seed + side)
        outline(sheet, tower, '#54331d', w * .010)
        shaded(sheet, sheet.mask(rect(cx - w * .025, w * .30, cx + w * .025, w * .42)), .7, ('#5a2c12', '#e09a3c', '#ffe08e'), seed + 5)
    mid = rect(w * .30, w * .30, w * .70, w * .92)
    shaded(sheet, sheet.mask(mid), .66 - .3 * (y / w - .5), clay, seed + 3)
    outline(sheet, mid, '#54331d', w * .010)
    arch = np.vstack([oval(w * .5, w * .60, w * .145, w * .155, 30, np.pi, 2 * np.pi), [(w * .645, w * .92), (w * .355, w * .92)]])
    shaded(sheet, sheet.mask(arch), .88 - 1.5 * np.hypot(x / w - .5, y / w - .82), ('#3a1c10', '#8d4d1c', '#ffcb66', '#fff0b8'), seed + 4)
    outline(sheet, arch, '#3a2010', w * .016)
    return sheet.picture()


def hourglass(size=160, seed=103):
    """The time that has come."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    c = w / 2
    t = np.linspace(-1, 1, 60)
    half = w * (.030 + .20 * np.abs(t) ** .75 * (1 - .18 * np.abs(t) ** 6))
    glass = np.vstack([np.stack([c - half, c + t * w * .34], 1), np.stack([c + half, c + t * w * .34], 1)[::-1]])
    shaded(sheet, sheet.mask(glass), .72 - .9 * (x - c) / w, ('#5a7480', '#9db8be', '#dcebea', '#ffffff'), seed)
    sand = sheet.mask(glass) * np.maximum(smooth(c - w * .20, c - w * .19, y) * smooth(c + 1, c - 1, y), smooth(c + w * .18 + np.abs(x - c) * .5 - 1, c + w * .18 + np.abs(x - c) * .5 + 1, y))
    shaded(sheet, sand, .66 - .8 * (x - c) / w, ('#8a5a1c', '#cf9634', '#f6cf70', '#fff0b8'), seed + 1)
    sheet.line([(c, c), (c, c + w * .22)], hexa('#cf9634'), w * .014)
    outline(sheet, glass, '#4a5f68', w * .010)
    for py in (.10, .84):
        plate = rect(w * .20, w * py, w * .80, w * (py + .065))
        shaded(sheet, sheet.mask(plate), .72 - 5 * (y / w - py - .03), ('#3c1f14', '#6d3a22', '#a0623a', '#d8a070'), seed + 2)
        outline(sheet, plate, '#2c150d', w * .010)
    for px in (.24, .74):
        shaded(sheet, sheet.mask(rect(w * px, w * .16, w * (px + .035), w * .85)), .6, ('#3c1f14', '#6d3a22', '#a0623a', '#d8a070'), seed + 3)
    return sheet.picture()


def shut_door(size=165, seed=104):
    """A closed door with an iron ring."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    frame = np.vstack([oval(w * .5, w * .42, w * .36, w * .36, 40, np.pi, 2 * np.pi), [(w * .86, w * .95), (w * .14, w * .95)]])
    shaded(sheet, sheet.mask(frame), .72 - .5 * (x / w - .4), ('#5f3d24', '#a07040', '#d6a669', '#f8dda8'), seed)
    outline(sheet, frame, '#54331d', w * .010)
    door = np.vstack([oval(w * .5, w * .44, w * .27, w * .28, 40, np.pi, 2 * np.pi), [(w * .77, w * .95), (w * .23, w * .95)]])
    shaded(sheet, sheet.mask(door), .54 - .5 * (x / w - .5) + .12 * np.cos(x / w * 60), ('#2c150d', '#5a2f1a', '#8a5230', '#ba8050'), seed + 1)
    for k in range(1, 5):
        px = .23 + .54 * k / 5
        sheet.line([(w * px, w * (.44 - .28 * np.sqrt(max(0, 1 - ((px - .5) / .27) ** 2)))), (w * px, w * .95)], hexa('#1f0e08'), w * .010)
    for py in (.46, .78):
        sheet.line([(w * .24, w * py), (w * .76, w * py)], hexa('#1c1a1e'), w * .045), sheet.line([(w * .24, w * (py - .008)), (w * .76, w * (py - .008))], hexa('#5e6068'), w * .014)
    loop(sheet, w * .62, w * .63, w * .052, w * .020)
    outline(sheet, door, '#1f0e08', w * .016)
    return sheet.picture()
