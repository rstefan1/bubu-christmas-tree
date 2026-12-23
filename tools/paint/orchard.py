"""The ninth tree: apples, nuts and wooden rings, in an orchard on a winter morning."""
import cv2
import numpy as np

from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from gifts import spring, star
from linen import LINEN, OAK, STRAW, WICKER, string, wicker
from ornaments import GOLD, loop, outline, rect, shaded

RED = ('#4a0610', '#94121c', '#cc2a28', '#ee6a44', '#ffc28c')
GILT = ('#5a320c', '#a86c1c', '#e0a83a', '#f9d772', '#fff6c8')
GREEN = ('#2c4210', '#5a7a1e', '#94b03a', '#c8d870', '#f0f4b8')
LEAF = ('#12301a', '#265a2a', '#478442', '#7eb060', '#c0dc94')
SNOW = ('#5a78ac', '#93aed4', '#cfdcee', '#f2f6fc', '#ffffff')


def leaf(sheet, x, y, long, angle, seed=1, tones=LEAF):
    a = np.radians(angle)
    way, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    foot = np.array([x, y])
    shape = curve(np.array([foot, foot + way * long * .35 + side * long * .22, foot + way * long * .75 + side * long * .15, foot + way * long, foot + way * long * .70 - side * long * .17, foot + way * long * .30 - side * long * .20, foot]), 40)
    gx, gy = sheet.grid()
    shaded(sheet, sheet.mask(shape), .62 - .5 * ((gx - x) * side[0] + (gy - y) * side[1]) / long * 1.6, tones, seed, .08)
    outline(sheet, shape, tones[0], long * .030)
    sheet.line([foot, foot + way * long * .9], hexa(tones[3]), long * .030, long * .010)


def fruit(width=240, tones=RED, blush=None, pear=False, seed=1001):
    """An apple or a pear on its stalk, with leaves and a little snow."""
    w = width
    sheet = Sheet(w * 1.10, w * (1.52 if pear else 1.24))
    cx = w * .55
    x, y = sheet.grid()
    loop(sheet, cx, w * .056, w * .046, w * .017)
    stalk = curve(np.array([(0, .10), (.015, .20), (-.01, .36)]) * w + (cx, 0), 20)
    if pear:
        half = [(0, .30), (-.10, .285), (-.17, .36), (-.19, .52), (-.27, .72), (-.41, .95), (-.42, 1.18), (-.29, 1.38), (-.08, 1.44), (0, 1.425)]
    else:
        half = [(0, .345), (-.10, .285), (-.26, .265), (-.43, .37), (-.49, .58), (-.44, .85), (-.31, 1.06), (-.14, 1.145), (0, 1.105)]
    shape = curve(np.array(half + [(-px, py) for px, py in half[-2::-1]]) * w + (cx, 0), 200)
    inside = sheet.mask(shape)
    my = .95 if pear else .70
    u, v = (x - cx) / (w * .47), (y / w - my) / .44
    streak = noise(*x.shape, 26, seed, 1, 3) * .05 + .05 * np.cos(np.arctan2(v + 1.0, u) * 34)
    shaded(sheet, inside, .66 - .34 * u - .26 * v - .22 * smooth(.55, 1.1, np.hypot(u, v)) + streak, tones, seed, .05)
    if blush:
        sheet.lay(hexa(blush), inside * smooth(1.0, .1, np.hypot(u - .42, v - .05)) * .60)
    sheet.lay(hexa('#fffaf0'), inside * smooth(1.1, .55, np.hypot(((x - cx) / w + .23) * 1.0 / .085, (y / w - my + .19) / .12)) * .80)
    if not pear:
        dip = np.hypot((x - cx) / (w * .16), (y - w * .335) / (w * .050))
        sheet.lay(hexa(tones[0]), inside * smooth(1.1, .3, dip) * .75)
    outline(sheet, shape, tones[0], w * .013)
    sheet.line(stalk, hexa('#2f1a0c'), w * .040, w * .052), sheet.line(stalk, hexa('#8a5a30'), w * .024, w * .034)
    leaf(sheet, cx + w * .01, w * .235, w * .30, 14, seed + 2), leaf(sheet, cx - w * .01, w * .245, w * .22, 160, seed + 3)
    return sheet.picture(), (cx, w * .010)


def walnut(width=200, seed=1011):
    """A golden walnut with a ribbon."""
    w = width
    sheet = Sheet(w * 1.10, w * 1.42)
    cx = w * .55
    x, y = sheet.grid()
    loop(sheet, cx, w * .066, w * .054, w * .020)
    sheet.line([(cx, w * .12), (cx, w * .32)], hexa('#94121c'), w * .024)
    shape = curve(np.array([(0, .30), (-.24, .36), (-.42, .56), (-.46, .84), (-.35, 1.12), (-.12, 1.30), (0, 1.34), (.12, 1.30), (.35, 1.12), (.46, .84), (.42, .56), (.24, .36), (0, .30)]) * w + (cx, 0), 160)
    inside = sheet.mask(shape)
    u, v = (x - cx) / (w * .46), (y / w - .82) / .52
    folds = noise(*x.shape, 26, seed, 1.0, 2) * .16 + .10 * np.cos(u * 11 + 3 * np.sin(v * 5 + u * 3)) * np.cos(v * 9 + 2 * np.sin(u * 6))
    shaded(sheet, inside, .62 - .30 * u - .24 * v - .20 * smooth(.6, 1.1, np.hypot(u, v)) + folds, GILT, seed, .05)
    outline(sheet, shape, GILT[0], w * .015)
    for off, tone, width_ in ((0, GILT[0], .060), (0, GILT[2], .040), (-.012, GILT[4], .010)):
        sheet.line(curve(np.array([(off, .31), (off + .03, .60), (off - .02, .95), (off, 1.33)]) * w + (cx, 0), 40), hexa(tone), w * width_)
    for side in (-1, 1):
        lobe = curve(np.array([(0, .30), (side * .13, .19), (side * .26, .22), (side * .25, .33), (side * .10, .35), (0, .30)]) * w + (cx, 0), 40)
        shaded(sheet, sheet.mask(lobe), .60 - .1 * side, RED, seed + 1)
        outline(sheet, lobe, RED[0], w * .010)
    shaded(sheet, sheet.mask(oval(cx, w * .30, w * .045, w * .045)), .7, RED, seed + 2)
    return sheet.picture(), (cx, w * .012)


def orange(width=220, seed=1021):
    """A dried slice of orange, seen from the front."""
    w = width
    sheet = Sheet(w * 1.08, w * 1.20)
    cx, cy = w * .54, w * .66
    x, y = sheet.grid()
    loop(sheet, cx, w * .058, w * .048, w * .018)
    sheet.line([(cx, w * .10), (cx, w * .20)], hexa('#94121c'), w * .022)
    d, a = np.hypot(x - cx, y - cy) / (w * .48), np.arctan2(y - cy, x - cx)
    shaded(sheet, smooth(1.01, .99, d), .60 - .2 * ((x - cx) + (y - cy)) / w, ('#6a2c06', '#b85a10', '#e8862a', '#ffb85c'), seed, .06)
    shaded(sheet, smooth(.90, .88, d), .8, ('#c08a4c', '#ecc88c', '#fcecc4'), seed + 1, .05)
    part = np.abs(((a / (2 * np.pi) * 10) % 1) - .5)
    flesh = smooth(.455, .43, part + .02 / np.maximum(d, .08)) * smooth(.83, .80, d) * smooth(.10, .13, d)
    shaded(sheet, flesh, .52 + .16 * np.cos(d * 40 + 6 * np.sin(a * 10)) + .2 * (1 - d) - .16 * ((x - cx) + (y - cy)) / w, ('#a8400a', '#e07818', '#fba83c', '#ffd888'), seed + 2, .10)
    sheet.lay(hexa('#5a2406'), smooth(.030, .012, np.abs(d - .99)))
    return sheet.picture(), (cx, w * .010)


def cinnamon(width=230, seed=1031):
    """Sticks of cinnamon tied with a ribbon."""
    w = width
    sheet = Sheet(w * 1.08, w * .98)
    cx = w * .54
    x, y = sheet.grid()
    loop(sheet, cx, w * .058, w * .048, w * .018)
    for side in (-1, 1):
        string(sheet, [(cx, w * .10), (cx + side * w * .22, w * .36)], w * .020, STRAW)
    wood = ('#3a1808', '#6e3414', '#a45a28', '#d08a4c', '#f0bc84')
    for k, (py, off) in enumerate(((.78, -.02), (.69, .03), (.60, -.03), (.51, .02), (.42, 0))):
        stick = rect(cx - w * (.46 - .02 * k) + w * off, w * (py - .055), cx + w * (.46 - .02 * k) + w * off, w * (py + .055))
        shaded(sheet, sheet.mask(stick), .72 - 4.4 * (y / w - py) + .05 * np.cos(x / 9 + k), wood, seed + k, .10)
        outline(sheet, stick, wood[0], w * .012)
        for side in (-1, 1):
            ex = cx + side * w * (.46 - .02 * k) + w * off
            end = oval(ex, w * py, w * .024, w * .055)
            shaded(sheet, sheet.mask(end), .8, wood, seed + 9)
            outline(sheet, end, wood[0], w * .009)
            sheet.poly(oval(ex, w * py, w * .009, w * .026, 14), hexa(wood[0]))
    band = rect(cx - w * .075, w * .355, cx + w * .075, w * .845)
    shaded(sheet, sheet.mask(band), .66 - 1.6 * np.abs((x - cx) / w), RED, seed + 20)
    outline(sheet, band, RED[0], w * .010)
    for side in (-1, 1):
        lobe = curve(np.array([(0, .58), (side * .12, .46), (side * .27, .48), (side * .27, .64), (side * .12, .66), (0, .58)]) * w + (cx, 0), 40)
        shaded(sheet, sheet.mask(lobe), .66, RED, seed + 21)
        outline(sheet, lobe, RED[0], w * .010)
        tail = np.array([(0, .60), (side * .10, .66), (side * .19, .92), (side * .11, .90), (side * .05, .95), (0, .64)]) * w + (cx, 0)
        shaded(sheet, sheet.mask(tail), .56, RED, seed + 22)
        outline(sheet, tail, RED[0], w * .010)
    shaded(sheet, sheet.mask(oval(cx, w * .58, w * .050, w * .050)), .75, GILT, seed + 23)
    return sheet.picture(), (cx, w * .010)


def hopper(width=230, seed=1041):
    """A green apple with a cushion of leaves on a spring: it throws Bubu up."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.44)
    cx = w * .56
    x, y = sheet.grid()
    body, ring = fruit(w * .86, GREEN, '#e8683c', seed=seed)
    body = cv2.resize(body, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    h, bw = body.shape[:2]
    top = int(w * .235 * 2) if h == int(w * .86 * 1.24) * 2 else int(w * .235 * 2)
    left = int(cx * 2 - bw / 2)
    cut = int(w * .86 * .20 * 2)
    piece = body[cut:]
    rows = min(piece.shape[0], sheet.alpha.shape[0] - int(w * .37 * 2))
    y0 = int(w * .37 * 2)
    area = np.s_[y0:y0 + rows, left:left + bw]
    spring(sheet, cx, w * .33, w * .56, w * .16, w, 4)
    sheet.lay(piece[:rows, :, :3], piece[:rows, :, 3], area)
    for k, (dx, a, long) in enumerate(((-.05, 184, .42), (.05, -4, .42), (-.02, 168, .34), (.02, 12, .34), (-.10, 196, .30), (.10, -16, .30))):
        leaf(sheet, cx + w * dx, w * .315, w * long, a, seed + k)
    loop(sheet, cx, w * .058, w * .048, w * .018)
    for side in (-1, 1):
        cord = np.array([(cx, w * .10), (cx + side * w * .43, w * .62)])
        sheet.line(cord, hexa(GILT[1]), w * .018), sheet.line(cord, hexa(GILT[3]), w * .010)
    return sheet.picture(), (cx, w * .010)


def hoop(width=210, seed=1051):
    """A wooden ring to swing on. Anchored where its rope is tied, on top."""
    w = width
    sheet = Sheet(w * 1.04, w * 1.10)
    cx, cy = w * .52, w * .58
    x, y = sheet.grid()
    d = np.hypot(x - cx, y - cy) / w
    a = np.arctan2(y - cy, x - cx)
    ring = smooth(.062, .056, np.abs(d - .40))
    shaded(sheet, ring, .62 - .45 * ((x - cx) + (y - cy)) / w * .8 + .32 * (1 - np.abs(d - .385) / .06) - .2 + .05 * np.cos(a * 30 + d * 90), OAK, seed, .08)
    for r in (.340, .460):
        sheet.lay(hexa(OAK[0]), smooth(.012, .005, np.abs(d - r)))
    for k in range(3):
        b = np.pi / 2 + (k - 1) * 2.1 - (0 if k == 1 else 0)
        for off in np.linspace(-.13, .13, 6):
            way = np.array([np.cos(b + off), np.sin(b + off)])
            sheet.line([np.array([cx, cy]) + way * w * .335, np.array([cx, cy]) + way * w * .465], hexa(RED[1 + int(abs(off) * 100) % 2]), w * .024)
    for k in range(5):
        string(sheet, [(cx - w * .05 + w * .025 * k, w * .10), (cx - w * .05 + w * .025 * k, w * .26)], w * .024, LINEN)
    shaded(sheet, sheet.mask(oval(cx, w * .085, w * .050, w * .060)), .7, LINEN, seed + 1)
    outline(sheet, oval(cx, w * .085, w * .050, w * .060), LINEN[0], w * .010)
    return sheet.picture(), (cx, w * .05)


def hedgehog(width=240, seed=1061):
    """The surprise: a hedgehog with an apple, in a hanging nest."""
    w = width
    sheet = Sheet(w * 1.08, w * 1.26)
    cx = w * .54
    x, y = sheet.grid()
    loop(sheet, cx, w * .056, w * .046, w * .017)
    for side in (-1, 1):
        string(sheet, [(cx, w * .10), (cx + side * w * .45, w * .86)], w * .018)
    dark = ('#2a180e', '#54341e', '#8a6038', '#c09a68', '#ecd4a8')
    rng = np.random.default_rng(seed)
    back = np.vstack([oval(cx - w * .04, w * .72, w * .32, w * .30, 50, np.pi, 2 * np.pi), [(cx + w * .28, w * .90), (cx - w * .36, w * .90)]])
    for ring in range(6):
        r = 1.12 - .16 * ring
        for k in range(26):
            a = np.pi * (1.02 + .96 * (k + rng.uniform(-.3, .3)) / 25)
            foot = np.array([cx - w * .04 + np.cos(a) * w * .30 * (r - .22), w * .74 + np.sin(a) * w * .30 * (r - .22)])
            tip = np.array([cx - w * .04 + np.cos(a + .10) * w * .33 * r, w * .74 + np.sin(a + .10) * w * .32 * r])
            sheet.line([foot, tip], hexa(dark[0]), w * .030, w * .010), sheet.line([foot, tip], hexa(dark[1 + (k + ring) % 3]), w * .019, w * .005)
    face = curve(np.array([(.06, .56), (.22, .55), (.34, .64), (.46, .74), (.42, .80), (.26, .86), (.04, .86), (.00, .70), (.06, .56)]) * w + (cx, 0), 80)
    shaded(sheet, sheet.mask(face), .76 - .5 * (y / w - .68), ('#8a5c34', '#cfa06c', '#f0d0a0', '#fff0d4'), seed + 1, .06)
    outline(sheet, face, dark[0], w * .010)
    sheet.poly(oval(cx + w * .455, w * .755, w * .030, w * .028, 20), hexa('#1c1010'))
    sheet.poly(oval(cx + w * .25, w * .665, w * .027, w * .032, 20), hexa('#1c1010')), sheet.poly(oval(cx + w * .243, w * .655, w * .010, w * .010, 10), hexa('#ffffff'))
    sheet.line(curve(np.array([(.30, .795), (.35, .805), (.39, .785)]) * w + (cx, 0), 12), hexa('#5a2a14'), w * .011)
    sheet.lay(hexa('#ee8a6a'), smooth(1, .2, np.hypot(x - cx - w * .24, y - w * .755) / (w * .05)) * .5)
    ear = oval(cx + w * .10, w * .575, w * .050, w * .055)
    shaded(sheet, sheet.mask(ear), .5, ('#8a5c34', '#cfa06c', '#f0d0a0'), seed + 2)
    outline(sheet, ear, dark[0], w * .010)
    apple = np.hypot(x - cx + w * .08, y - w * .395) / (w * .095)
    shaded(sheet, smooth(1.02, .97, apple), .66 - .22 * ((x - cx + w * .08) + (y - w * .395)) / (w * .095), RED, seed + 3)
    sheet.lay(hexa(RED[0]), smooth(.08, .03, np.abs(apple - .99)))
    leaf(sheet, cx - w * .08, w * .31, w * .10, -20, seed + 4)
    nest = np.array([(-.48, .85), (-.44, 1.02), (-.36, 1.18), (-.30, 1.22), (.30, 1.22), (.36, 1.18), (.44, 1.02), (.48, .85)]) * w + (cx, 0)
    wicker(sheet, nest, seed, 7)
    rim = curve(np.array([(-.50, .855), (0, .875), (.50, .855)]) * w + (cx, 0), 30)
    sheet.line(rim, hexa(WICKER[0]), w * .056), sheet.line(rim, hexa(WICKER[3]), w * .038)
    return sheet.picture(), (cx, w * .010)


def crate(width=250, seed=1071):
    """A crate full of apples."""
    w = width
    sheet = Sheet(w * 1.04, w * .72)
    cx = w * .52
    x, y = sheet.grid()
    for px, py, tones in ((-.34, .19, RED), (-.12, .16, GREEN), (.12, .17, RED), (.34, .19, GILT), (-.23, .27, GILT), (0, .26, RED), (.23, .27, RED)):
        d = np.hypot(x - cx - px * w, (y - py * w) * 1.06) / (w * .13)
        shaded(sheet, smooth(1.02, .97, d), .66 - .22 * ((x - cx - px * w) + (y - py * w)) / (w * .13), tones, seed + int(px * 50))
        sheet.lay(hexa(tones[0]), smooth(.08, .03, np.abs(d - .985)))
        sheet.line([(cx + px * w, w * (py - .10)), (cx + px * w + 4, w * (py - .155))], hexa('#4a2c14'), w * .016)
    for k in range(3):
        a = rect(cx - w * .50, w * (.31 + .13 * k), cx + w * .50, w * (.42 + .13 * k))
        shaded(sheet, sheet.mask(a), .62 - 1.0 * (y / w - .36 - .13 * k), OAK, seed + 20 + k, .12)
        outline(sheet, a, OAK[0], w * .011)
    for side in (-1, 1):
        a = rect(cx + side * w * .44 - w * .045, w * .29, cx + side * w * .44 + w * .045, w * .70)
        shaded(sheet, sheet.mask(a), .72, OAK, seed + 30, .10)
        outline(sheet, a, OAK[0], w * .011)
    leaf(sheet, cx - w * .02, w * .495, w * .16, -18, seed + 40), leaf(sheet, cx + w * .02, w * .495, w * .16, 198, seed + 41)
    return sheet.picture(), (cx, w * .20)


def barrel(width=210, seed=1081):
    """A small barrel."""
    w = width
    sheet = Sheet(w * 1.06, w * .98)
    cx = w * .53
    x, y = sheet.grid()
    shape = curve(np.array([(-.40, .10), (-.47, .32), (-.49, .52), (-.47, .72), (-.40, .94), (0, .97), (.40, .94), (.47, .72), (.49, .52), (.47, .32), (.40, .10), (0, .085), (-.40, .10)]) * w + (cx, 0), 120)
    a = np.clip((x - cx) / (w * .49), -1, 1)
    slat = np.arcsin(a) * 5
    shaded(sheet, sheet.mask(shape), .60 - .34 * a - .16 * smooth(.42, .5, np.abs((slat % 1) - .5)), OAK, seed, .10)
    outline(sheet, shape, OAK[0], w * .013)
    for py, half in ((.20, .435), (.36, .475), (.68, .475), (.84, .435)):
        band = curve(np.array([(-half, py), (0, py + .03), (half, py)]) * w + (cx, 0), 30)
        sheet.line(band, hexa('#2a2a30'), w * .056), sheet.line(band, hexa('#8a8c98'), w * .034), sheet.line(band - (0, w * .008), hexa('#d8dce4'), w * .008)
    top = oval(cx, w * .10, w * .40, w * .060)
    shaded(sheet, sheet.mask(top), .78 - .2 * a, OAK, seed + 1, .08)
    outline(sheet, top, OAK[0], w * .012)
    snow = curve(np.array([(-.40, .09), (-.30, .02), (0, .005), (.30, .02), (.40, .09), (.33, .15), (.20, .115), (.05, .16), (-.12, .12), (-.26, .16), (-.40, .09)]) * w + (cx, 0), 80)
    shaded(sheet, sheet.mask(snow), .84 - 1.2 * (y / w - .05), SNOW, seed + 2, .04)
    return sheet.picture(), (cx, w * .05)


def grove(width=1300, height=1500, seed=1091):
    """An orchard in the snow, in the light of the morning."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    t = np.clip(y / height / .62 + noise(height, width, 260, seed, 3.5, 4) * .06, 0, 1)
    sky = mix(hexa('#5b93cf'), hexa('#a9cdea'), smooth(0, .55, t)[..., None])
    sheet.lay(mix(sky, hexa('#ffe2b8'), smooth(.45, 1, t)[..., None]), np.ones_like(x))
    for k, (cx, cy, r) in enumerate(((210, 210, 90), (330, 180, 110), (450, 215, 80), (900, 330, 80), (1010, 300, 105), (1120, 335, 76))):
        sheet.lay(hexa('#ffffff'), smooth(1, .2, np.hypot((x - cx) / 1.7, y - cy) / r) * .60)
    for k, (base, high, near, far) in enumerate(((.56, .05, '#b4c8e4', '#e4ecf6'), (.62, .035, '#c4d4ea', '#f2f4f8'))):
        line = height * (base - high * np.sin(x[0] / width * (5 + 3 * k) + 1.4 * k + .6))
        sheet.lay(mix(hexa(far), hexa(near), smooth(0, 190, y - line)[..., None]), smooth(line - 1, line + 1, y))
    # The barn.
    bx, by = width * .70, height * .585
    barn = np.array([(bx, by), (bx, by - 120), (bx + 110, by - 200), (bx + 220, by - 120), (bx + 220, by)])
    shaded(sheet, sheet.mask(barn), .46 + .05 * np.cos(x / 4), ('#4a1c16', '#7c3426', '#a8543c', '#cc805c'), seed + 5)
    roof = np.array([(bx - 22, by - 108), (bx + 110, by - 216), (bx + 242, by - 108), (bx + 224, by - 98), (bx + 110, by - 186), (bx - 4, by - 98)])
    shaded(sheet, sheet.mask(roof), .85, SNOW, seed + 6, .04)
    sheet.poly(rect(bx + 74, by - 84, bx + 146, by), hexa('#4a2016'), False), sheet.poly(rect(bx + 92, by - 146, bx + 128, by - 114), hexa('#ffd27a'), False)
    line = height * .60 + 14 * np.sin(x[0] / 150)
    sheet.lay(mix(hexa('#f6f8fc'), hexa('#9fb8dc'), smooth(0, 560, y - line)[..., None]), smooth(line - 2, line + 2, y))
    rng = np.random.default_rng(seed)

    def tree(px, py, tall):
        def branch(foot, angle, long, thick, deep):
            tip = foot + np.array([np.cos(angle), -np.sin(angle)]) * long
            bend = curve(np.array([foot, (foot + tip) / 2 + rng.uniform(-.08, .08, 2) * long, tip]), 10)
            sheet.line(bend, hexa('#4a3a3c'), thick, thick * .66), sheet.line(bend - (thick * .12, thick * .28), hexa('#f4f8fc'), thick * .42, thick * .3)
            if deep:
                for off in (-.55, .05, .5) if deep > 1 else (-.45, .4):
                    branch(tip if off else bend[7], angle + off + rng.uniform(-.14, .14), long * rng.uniform(.58, .74), thick * .62, deep - 1)
            else:
                for _ in range(2):
                    ax, ay = tip + rng.uniform(-14, 14, 2)
                    r = tall * .021
                    sheet.poly(oval(ax, ay + r, r, r, 14), hexa(('#c22c28', '#d84a34', '#e8a83c')[int(rng.integers(3))])), sheet.poly(oval(ax, ay + r * .3, r * .8, r * .42, 12), hexa('#ffffff'))
        sheet.lay(hexa('#7f9cca'), smooth(1, .4, np.hypot((x - px) / (tall * .42), (y - py) / (tall * .06))) * .5)
        branch(np.array([px, py]), np.pi / 2 + rng.uniform(-.06, .06), tall * .30, tall * .070, 3)
    for px, py, tall in ((.40, .64, 240), (.56, .645, 220), (.09, .70, 420), (.90, .715, 440), (.30, .76, 330), (.68, .77, 340)):
        tree(width * px, height * py, tall)
    # A fence of boards.
    fy = height * .84
    for py in (fy - 74, fy - 30):
        a = rect(0, py, width, py + 17)
        shaded(sheet, sheet.mask(a), .52, OAK, seed + 20), sheet.line([(0, py - 2), (width, py - 2)], hexa('#ffffff'), 8)
    for k in range(15):
        px = width * (k + .5) / 15
        a = np.array([(px - 13, fy + 22), (px - 13, fy - 98), (px, fy - 116), (px + 13, fy - 98), (px + 13, fy + 22)])
        shaded(sheet, sheet.mask(a), .60 - .010 * (x - px), OAK, seed + 21 + k), outline(sheet, a, OAK[0], 3)
        sheet.poly(oval(px, fy - 108, 15, 9, 16), hexa('#ffffff'))
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.7)
    glow(picture, width * .30, height * .50, 520, hexa('#ffdca0'), .50)
    return np.clip(picture, 0, 1) * np.array([.90, .92, .95], np.float32)


def meadow(width=1024, height=300, seed=1101):
    """Snow with fallen apples; it repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    pile = noise(height, width // 2, 60, seed, 4, 4)
    pile = np.hstack([pile, pile[:, ::-1]])
    line = 14 + 5 * np.sin(x[0] / width * 2 * np.pi * 3)
    shaded(sheet, np.ones_like(x), .92 + .04 * smooth(line + 8, line, y) + pile * .14 - .62 * y / height, SNOW, seed, 0, .02)
    rng = np.random.default_rng(seed)
    for k in range(13):
        px, py, r = rng.uniform(30, width - 30), rng.uniform(44, 190), rng.uniform(13, 19)
        tones = (RED, GILT, RED, GREEN)[k % 4]
        sheet.lay(hexa('#6f8cbc'), smooth(1, .3, np.hypot((x - px - 6) / (r * 1.6), (y - py - r * .7) / (r * .6))) * .6)
        d = np.hypot(x - px, y - py) / r
        shaded(sheet, smooth(1.04, .95, d) * smooth(py + r * .75, py + r * .6, y), .64 - .2 * ((x - px) + (y - py)) / r, tones, seed + k)
        sheet.line([(px, py - r * .8), (px + 3, py - r * 1.4)], hexa('#4a2c14'), 3)
    for k in range(40):
        px, py = rng.uniform(10, width - 10), rng.uniform(30, 210)
        sheet.line([(px, py), (px + rng.uniform(-5, 5), py - rng.uniform(8, 18))], hexa('#a88a4c'), 2.4, 1)
    return sheet.picture()[..., :3]


# ---- things of the story ------------------------------------------------------------------------

def sandals(size=180, seed=1111):
    """A pair of leather sandals."""
    s = size
    sheet = Sheet(s, s)
    x, y = sheet.grid()
    skin = ('#3a1c0a', '#7a4218', '#b8743a', '#e0a86c', '#f8dcb0')
    for k, (dx, dy, turn) in enumerate(((-.17, -.03, -.16), (.17, .05, .10))):
        cos, sin = np.cos(turn), np.sin(turn)
        at = lambda p: (np.asarray(p, np.float64) @ np.array([[cos, sin], [-sin, cos]]) + (.5 + dx, .5 + dy)) * s
        sole = np.array([(-.06, -.40), (-.13, -.30), (-.14, -.12), (-.10, .06), (-.115, .24), (-.06, .37), (.04, .38), (.10, .28), (.10, .06), (.135, -.12), (.13, -.28), (.05, -.40), (-.06, -.40)])
        low, shape = curve(at(sole * 1.10 + (.012, .018)), 80), curve(at(sole), 80)
        shaded(sheet, sheet.mask(low), .25, skin, seed + k)
        shaded(sheet, sheet.mask(shape), .70 - .4 * (x / s - .5 - dx) - .2 * (y / s - .5), skin, seed + 2 + k, .10)
        outline(sheet, low, skin[0], s * .010)
        for a, b, c in (((-.145, -.18), (0, -.27), (.145, -.14)), ((-.145, -.06), (0, -.16), (.14, -.02)), ((-.12, .20), (0, .10), (.11, .22))):
            band = curve(at([a, b, c]), 20)
            sheet.line(band, hexa(skin[0]), s * .062), sheet.line(band, hexa(skin[1]), s * .044), sheet.line(band - (0, s * .008), hexa(skin[3]), s * .008)
        spine = at([(0, -.27), (0, .12)])
        sheet.line(spine, hexa(skin[0]), s * .046), sheet.line(spine, hexa(skin[1]), s * .030)
        shaded(sheet, sheet.mask(oval(*at([(0, -.15)])[0], s * .032, s * .032)), .8, GILT, seed + 5)
    return sheet.picture()


def sprout(size=180, seed=1121):
    """A young plant that grows in a clay pot."""
    s = size
    sheet = Sheet(s, s)
    x, y = sheet.grid()
    clay = ('#4a2010', '#8f4a24', '#c87a44', '#e8ac78', '#fbdcb8')
    stem = curve(np.array([(.50, .64), (.485, .48), (.515, .32), (.50, .17)]) * s, 30)
    sheet.line(stem, hexa(LEAF[0]), s * .040, s * .024), sheet.line(stem, hexa(LEAF[3]), s * .024, s * .012)
    for px, py, long, a in ((.49, .52, .30, -28), (.49, .50, .28, 206), (.51, .36, .25, -36), (.51, .35, .25, 214), (.50, .20, .17, -64), (.50, .20, .16, 240)):
        leaf(sheet, s * px, s * py, s * long, a, seed + int(py * 100))
    pot = np.array([(.27, .68), (.33, .96), (.67, .96), (.73, .68)]) * s
    shaded(sheet, sheet.mask(pot), .66 - .8 * (x / s - .44), clay, seed, .06)
    outline(sheet, pot, clay[0], s * .012)
    rim = rect(s * .23, s * .60, s * .77, s * .70)
    shaded(sheet, sheet.mask(rim), .76 - .7 * (x / s - .44), clay, seed + 1, .05)
    outline(sheet, rim, clay[0], s * .012)
    for k in range(5):
        sheet.poly(star(s * (.36 + .07 * k), s * .82, s * .024, 4, .4), hexa('#fbdcb8'), False)
    return sheet.picture()
