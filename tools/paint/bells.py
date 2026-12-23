"""The fifth tree: golden bells, white ribbons and small angels, in a bell tower."""
import cv2
import numpy as np

from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from ornaments import GOLD, GOLD_TONES, bow, globe, loop, outline, rect, shaded
from rooms import box, plank

BRASS = ('#4d2a10', '#8f5a1e', '#cf9434', '#efc560', '#fff0b4')
SILVER = ('#28323f', '#5b6b7a', '#98a8b2', '#d3dde0', '#ffffff')
PORCELAIN = ('#6a6f86', '#a7adc0', '#dcdfe6', '#fbf9f2', '#ffffff')
SILK = ('#7b8198', '#b4bacb', '#e2e4e9', '#fbfaf5', '#ffffff')
SKIN = ('#a8694a', '#d99c75', '#f1c5a0', '#ffe4c8')
HAIR = ('#7a4a16', '#b97a2a', '#e6b050', '#ffe09a')
STONE = ('#23232f', '#474857', '#737484', '#a2a2ac', '#d2cfcf')


def body(cx, top, w, high):
    """The outline of an open bell: shoulders, waist, a wide lip."""
    half = np.array([(.0, .0), (.17, .012), (.27, .075), (.315, .20), (.335, .42), (.37, .62), (.435, .78), (.50, .90), (.505, .955), (.47, .985)])
    right = curve(half, 60) * (w, high) + (cx, top)
    lip = np.stack([np.linspace(.47, -.47, 30) * w + cx, top + high * (.985 + .030 * np.sqrt(1 - np.linspace(-1, 1, 30) ** 2))], 1)
    return np.vstack([right, lip, ((right - (cx, 0)) * (-1, 1) + (cx, 0))[::-1]])


def open_bell(width=210, tones=BRASS, ink=None, seed=201, ribbon=None, pattern='flowers'):
    """A bell with its mouth open, a tongue inside, a pattern around it."""
    w = width
    sheet = Sheet(w * 1.16, w * 1.42)
    cx, top, high = w * .58, w * .27, w * 1.0
    x, y = sheet.grid()
    u, v = (x - cx) / w, (y - top) / high
    loop(sheet, cx, w * .10, w * .080, w * .028)
    crown = curve(np.array([(-.085, .30), (-.075, .20), (0, .165), (.075, .20), (.085, .30), (0, .31), (-.085, .30)]) * w + (cx, 0), 40)
    shaded(sheet, sheet.mask(crown), .62 - 2.4 * (x - cx) / w, tones, seed + 1, .05)
    clapper = np.hypot(x - cx, y - top - high * 1.045) / (w * .078)
    shaded(sheet, smooth(1.03, .97, clapper), .60 - .3 * ((x - cx) + (y - top - high * 1.02)) / (w * .08), tones, seed + 2, .04)
    shape = body(cx, top, w, high)
    inside = sheet.mask(shape)
    wide = np.interp(v, (0, .075, .2, .42, .62, .78, .9, 1), (.17, .27, .315, .335, .37, .435, .5, .5))
    a = np.clip(u / wide, -1, 1)
    lit = .50 + .34 * np.cos((a + .42) * 1.9) - .30 * smooth(.35, 1, a) + .20 * smooth(.80, .97, a) - .10 * smooth(.2, .9, v) + .16 * smooth(.84, .90, v) * smooth(.97, .92, v)
    shaded(sheet, inside, lit, tones, seed, .05)
    for low, thick in ((.115, .010), (.145, .006), (.70, .010), (.735, .006), (.865, .012)):
        band = smooth(thick + .004, thick - .002, np.abs(v - low - .035 * np.sqrt(np.clip(1 - a ** 2, 0, 1)) + .018))
        sheet.lay(hexa(tones[0]), band * inside * .62), sheet.lay(hexa(tones[-1]), np.roll(band, 3, 0) * inside * .30)
    color = hexa(ink or tones[0])
    for k in range(7):
        place = np.sin((k - 3) * .47)
        px, py = cx + place * w * .345, top + high * (.43 + .030 * np.cos(place * 1.5))
        s = w * .062 * np.cos((k - 3) * .44)
        if pattern == 'flowers':
            for p in range(5):
                turn = p * 2 * np.pi / 5 - np.pi / 2
                sheet.lay(color, smooth(1.1, .8, np.hypot((x - px - np.cos(turn) * s * .62) / (s * .42 + .1), (y - py - np.sin(turn) * w * .040) / (w * .027))) * inside * .85)
            sheet.lay(hexa(tones[-1]), smooth(1.2, .7, np.hypot((x - px) / (s * .28 + .1), (y - py) / (w * .018))) * inside)
        else:
            d = np.abs(x - px) / (s + .1) + np.abs(y - py) / (w * .080)
            sheet.lay(color, smooth(1.06, .96, d) * smooth(.50, .58, d) * inside * .85), sheet.lay(color, smooth(.30, .22, d) * inside * .85)
    spot = smooth(1.1, .5, np.hypot((u + .155 - .06 * v) / .030, (v - .33) / .17))
    sheet.lay(hexa('#fffdf2'), spot * .72 * inside)
    outline(sheet, shape, tones[0], w * .012)
    if ribbon:
        tie(sheet, cx, w * .245, w * .60, ribbon)
    return sheet.picture(), (cx, w * .025)


def tie(sheet, x, y, width, tones, seed=4):
    """Lays a satin bow on a sheet."""
    picture, knot = bow(int(width), tones, seed)
    f = sheet.fine
    big = cv2.resize(picture, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    left, top = int((x - knot[0]) * f), int((y - knot[1]) * f)
    y0, x0 = max(0, -top), max(0, -left)
    big = big[y0:, x0:]
    area = np.s_[max(0, top):max(0, top) + big.shape[0], max(0, left):max(0, left) + big.shape[1]]
    room = sheet.alpha[area].shape
    big = big[:room[0], :room[1]]
    area = np.s_[area[0].start:area[0].start + big.shape[0], area[1].start:area[1].start + big.shape[1]]
    sheet.lay(big[..., :3], big[..., 3], area)


def trio(width=220, seed=210):
    """Three round sleigh bells on a white ribbon."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.24)
    cx = w * .56
    x, y = sheet.grid()
    loop(sheet, cx, w * .085, w * .070, w * .024)
    for px, py in ((-.25, .60), (.25, .60), (0, .92)):
        sheet.line(curve(np.array([(cx, w * .20), (cx + px * w * .5, w * (py - .30)), (cx + px * w, w * (py - .22))]), 20), hexa('#cfd4de'), w * .030)
    for k, (px, py) in enumerate(((-.27, .62), (.27, .62), (0, .93))):
        r = w * .235
        mx, my = cx + px * w, w * py
        u, v = (x - mx) / r, (y - my) / r
        far = np.hypot(u, v)
        deep = np.sqrt(np.clip(1 - far ** 2, 0, 1))
        ball = smooth(1.01, .985, far)
        shaded(sheet, ball, .16 + .78 * np.clip(-.44 * u - .54 * v + .68 * deep, 0, 1) + .14 * smooth(.7, 1, far) * smooth(.2, .9, u + v), BRASS if k != 2 else SILVER, seed + k, .05)
        ink = hexa('#2a1408' if k != 2 else '#1c2430')
        sheet.lay(ink, ball * smooth(.055, .035, np.abs(u)) * smooth(.12, .2, v))
        for side in (-.5, 0, .5):
            sheet.lay(ink, ball * smooth(1.1, .9, np.hypot(u - side * .9, v - (.16 if side else .20)) / .10))
        sheet.lay(hexa('#fffbe6'), smooth(1.1, .7, np.hypot((u + .32) / .20, (v + .46) / .11)) * .8 * ball)
        outline(sheet, oval(mx, my, r, r), BRASS[0] if k != 2 else SILVER[0], w * .010)
    tie(sheet, cx, w * .27, w * .74, SILK)
    return sheet.picture(), (cx, w * .02)


def white_bow(width=250, seed=220, tones=SILK):
    """A large rosette of silk with a small golden bell."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.22)
    cx = w * .56
    x, y = sheet.grid()
    loop(sheet, cx, w * .075, w * .060, w * .021)
    sheet.line([(cx, w * .13), (cx, w * .3)], hexa(GOLD['mid']), w * .018)
    tie(sheet, cx, w * .44, w * .98, tones, seed)
    picture, ring = open_bell(int(w * .30), BRASS, seed=seed + 1)
    big = cv2.resize(picture, None, fx=sheet.fine, fy=sheet.fine, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    top, left = int(w * .50 * sheet.fine), int((cx - ring[0]) * sheet.fine)
    area = np.s_[top:top + big.shape[0], left:left + big.shape[1]]
    sheet.lay(big[..., :3], big[..., 3], area)
    return sheet.picture(), (cx, w * .02)


def harp(width=190, seed=230):
    """A small golden harp."""
    w = width
    sheet = Sheet(w * 1.16, w * 1.56)
    cx = w * .58
    x, y = sheet.grid()
    loop(sheet, cx, w * .085, w * .070, w * .024)
    sheet.line([(cx, w * .15), (cx, w * .34)], hexa(GOLD['mid']), w * .022)
    for k in range(9):
        t = k / 8
        a, b = (cx - w * .32 + w * .60 * t, w * (.42 - .05 * np.sin(t * 3.1) + .05 * t)), (cx - w * .32 + w * .52 * t, w * (1.34 - .42 * t ** 1.2))
        sheet.line([a, b], hexa('#8a5a1c'), w * .012), sheet.line([a, b], hexa('#fff2c4'), w * .007)
    back = curve(np.array([(-.40, .42), (-.41, .90), (-.40, 1.32)]) * w + (cx, 0), 30)
    side = curve(np.array([(-.38, 1.38), (-.02, 1.22), (.26, .92), (.40, .56)]) * w + (cx, 0), 40)
    neck = curve(np.array([(-.44, .40), (-.24, .30), (.02, .40), (.24, .38), (.42, .46), (.46, .56)]) * w + (cx, 0), 40)
    for line, a, b in ((back, .075, .085), (side, .16, .075), (neck, .10, .085)):
        sheet.line(line, hexa(BRASS[0]), w * (a + .024), w * (b + .024)), sheet.line(line, hexa(BRASS[2]), w * a, w * b), sheet.line(line - (w * .010, w * .010), hexa(BRASS[4]), w * a * .32, w * b * .3)
    for px, py, r in ((-.42, .40, .075), (.45, .55, .062), (-.40, 1.36, .070)):
        d = np.hypot(x - cx - px * w, y - py * w) / (r * w)
        shaded(sheet, smooth(1.04, .96, d), .70 - .34 * ((x - cx - px * w) + (y - py * w)) / (r * w), BRASS, seed, .04)
    return sheet.picture(), (cx, w * .02)


def angel(height=250, seed=240):
    """A small angel of porcelain that watches from a branch. Nobody steps on it."""
    h = height
    sheet = Sheet(h * 1.02, h * 1.06)
    cx = h * .51
    x, y = sheet.grid()

    def at(points):
        return np.array(points) * h + (cx, 0)
    for side in (-1, 1):
        for row, (long, tones) in enumerate(((.42, BRASS), (.32, PORCELAIN), (.21, BRASS))):
            for k in range(7 - row):
                a = np.radians(-38 + 17 * k + row * 5)
                way = np.array([side * np.cos(a), np.sin(a)])
                flank = np.array([-way[1], way[0]]) * .038
                foot = np.array([side * .05, .43 + .012 * k])
                reach = long * (1 - .045 * k)
                feather = curve(at([foot, foot + way * reach * .6 - flank, foot + way * reach, foot + way * reach * .6 + flank, foot]), 34)
                shaded(sheet, sheet.mask(feather), .60 + .10 * row - .03 * k, tones, seed + k, .05)
                outline(sheet, feather, '#9a7434', h * .005)
    gown = curve(at([(-.085, .40), (.085, .40), (.14, .60), (.215, .94), (.12, .985), (0, .965), (-.12, .985), (-.215, .94), (-.14, .60), (-.085, .40)]), 90)
    fold = .13 * np.cos((x - cx) / h * 60 * (1 - .4 * y / h)) * smooth(.5, .9, y / h)
    shaded(sheet, sheet.mask(gown), .72 - 1.0 * (x - cx) / h + fold, PORCELAIN, seed + 20, .04)
    outline(sheet, gown, '#6d7590', h * .007)
    hem = curve(at([(-.205, .915), (-.12, .955), (0, .935), (.12, .955), (.205, .915)]), 40)
    sheet.line(hem, hexa('#d9a23c'), h * .018)
    for side in (-1, 1):
        sleeve = curve(at([(side * .075, .43), (side * .15, .52), (side * .13, .60), (side * .03, .60), (side * .02, .55), (side * .06, .50), (side * .075, .43)]), 40)
        shaded(sheet, sheet.mask(sleeve), .80 - .2 * side, PORCELAIN, seed + 21, .04)
        outline(sheet, sleeve, '#6d7590', h * .006)
    sheet.poly(oval(cx, h * .575, h * .035, h * .028, 24), hexa(SKIN[2]))
    # A golden ring around the head, then hair, face, closed eyes.
    ring = oval(cx, h * .145, h * .135, h * .040)
    sheet.line(np.vstack([ring, ring[:1]]), hexa('#a86f1e'), h * .020), sheet.line(np.vstack([ring, ring[:1]]), hexa('#ffe08a'), h * .011)
    d = np.hypot((x - cx) / (.128 * h), (y - .275 * h) / (.128 * h))
    shaded(sheet, smooth(1.03, .97, d), .66 - .3 * ((x - cx) + (y - h * .27)) / (h * .12), HAIR, seed + 30, .06)
    for a in np.linspace(.1, np.pi - .1, 8):
        lock = np.hypot(x - cx - np.cos(a) * h * .118 * -1, y - h * (.275 + .040 * np.sin(a) + .055)) / (h * .034)
        if abs(np.cos(a)) > .55:
            shaded(sheet, smooth(1.05, .95, lock), .7, HAIR, seed + 31, .05)
    d = np.hypot((x - cx) / (.095 * h), (y - .295 * h) / (.102 * h))
    shaded(sheet, smooth(1.03, .97, d), .86 - .22 * (x - cx) / (h * .1) - .10 * (y - h * .29) / (h * .1), SKIN, seed + 32, .03)
    for side in (-1, 1):
        sheet.line(curve(at([(side * .040 - .020, .292), (side * .040, .302), (side * .040 + .020, .292)]), 12), hexa('#5a3018'), h * .008)
        sheet.lay(hexa('#e8795a'), smooth(1, 0, np.hypot(x - cx - side * h * .055, y - h * .328) / (h * .026)) * .5)
    sheet.line(curve(at([(-.022, .345), (0, .356), (.022, .345)]), 12), hexa('#b0483a'), h * .008)
    return sheet.picture(), (cx, h * .10)


def sash(width=300, seed=250):
    """A swag of white silk between two golden knots: a step. Anchored in the middle of its upper edge."""
    w = width
    sheet = Sheet(w * 1.10, w * .60)
    cx = w * .55
    x, y = sheet.grid()
    t = np.linspace(-1, 1, 50)
    upper = np.stack([cx + t * w * .46, w * (.10 + .05 * (1 - t ** 2))], 1)
    lower = np.stack([cx + t[::-1] * w * .46, w * (.15 + .28 * (1 - t ** 2) ** .8)], 1)
    shape = np.vstack([upper, lower])
    fold = .20 * np.cos((y / w - .1 - .16 * (1 - ((x - cx) / w / .46) ** 2)) * 74)
    shaded(sheet, sheet.mask(shape), .70 + fold - .3 * (x - cx) / w, SILK, seed, .05)
    outline(sheet, shape, '#767d96', w * .007)
    sheet.line(lower + (0, -w * .012), hexa('#d9a23c'), w * .016)
    for side in (-1, 1):
        for k, (dx, dy) in enumerate(((-.02, .33), (.035, .29))):
            tail = np.array([(-.030, 0), (.030, 0), (.045 + dx, dy), (dx, dy - .035), (-.045 + dx, dy)]) * w * (side, 1) + (cx + side * w * .46, w * .10)
            shaded(sheet, sheet.mask(tail), .66 - .1 * k + 1.4 * (x - cx - side * w * .46) / w * side, SILK, seed + 1 + k, .05)
            outline(sheet, tail, '#767d96', w * .006)
        d = np.hypot(x - cx - side * w * .46, y - w * .115) / (w * .045)
        shaded(sheet, smooth(1.03, .97, d), .74 - .34 * ((x - cx - side * w * .46) + (y - w * .115)) / (w * .045), BRASS, seed + 5, .04)
    return sheet.picture(), (cx, w * .115)


def great_bell(width=260, seed=260):
    """A bell in its wooden frame, on the floor. The first step."""
    w = width
    sheet = Sheet(w * 1.12, w * .98)
    cx = w * .56
    x, y = sheet.grid()
    wood = ('#24130a', '#523018', '#84542e', '#b88250', '#dcb07c')
    picture, _ = open_bell(int(w * .62), BRASS, seed=seed + 1)
    big = cv2.resize(picture, None, fx=sheet.fine, fy=sheet.fine, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    top, left = int(w * .04 * sheet.fine), int((cx - w * .62 * .58) * sheet.fine)
    big = big[:sheet.alpha.shape[0] - top]
    for side in (-1, 1):
        post = np.array([(side * .43 - .045, .10), (side * .43 + .045, .10), (side * .43 + .055, .90), (side * .43 - .055, .90)]) * w + (cx, 0)
        shaded(sheet, sheet.mask(post), .60 - .16 * side - .6 * (x - cx - side * w * .43) / w, wood, seed + 2, .08)
        outline(sheet, post, wood[0], w * .009)
    sheet.lay(big[..., :3], big[..., 3], np.s_[top:top + big.shape[0], left:left + big.shape[1]])
    for y0, y1, k in ((.03, .12, 0), (.86, .95, 1)):
        beam = rect(cx - w * .52, w * y0, cx + w * .52, w * y1)
        shaded(sheet, sheet.mask(beam), .70 - 2.2 * (y / w - y0) - .10 * k, wood, seed + 4 + k, .08)
        outline(sheet, beam, wood[0], w * .009)
    return sheet.picture(), (cx, w * .03)


def tower(width=1300, height=1500, seed=271):
    """High in a bell tower: arches towards the night, beams, great bells."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    t = np.clip(y / height + noise(height, width, 260, seed, 3, 4) * .04, 0, 1)
    sky = mix(hexa('#0e1a40'), hexa('#31508c'), smooth(0, .42, t)[..., None])
    sheet.lay(mix(sky, hexa('#8fa0c8'), smooth(.36, .72, t)[..., None]), np.ones_like(t))
    rng = np.random.default_rng(seed)
    for _ in range(150):
        r = rng.uniform(.9, 2.6)
        sheet.poly(oval(rng.uniform(0, width), rng.uniform(0, height * .5), r, r, 10), hexa('#fff6dc'))
    # Snowy hills and a village far below.
    for k, (base, dark, light) in enumerate(((.60, '#5a6fa2', '#8ea2cc'), (.67, '#7088b6', '#b2c4e2'))):
        line = height * (base - .020 * np.sin(x[0] / width * (6 + k * 3) + k * 2))
        sheet.lay(mix(hexa(light), hexa(dark), smooth(0, height * .14, y - line)[..., None]), smooth(line - 2, line + 2, y))
    for k in range(22):
        px, py, s = rng.uniform(0, width), height * rng.uniform(.625, .72), rng.uniform(12, 22)
        sheet.poly(box(px - s, py - s, px + s, py), hexa('#3c3a58')), sheet.poly(np.array([(px - s * 1.3, py - s), (px, py - s * 2), (px + s * 1.3, py - s)]), hexa('#e4ecf8'))
        sheet.poly(box(px - s * .3, py - s * .7, px + s * .3, py - s * .2), hexa('#ffd27a'))
    # The wall with three arches.
    wall = np.ones_like(x)
    for cx, half, top in ((.5, .185, .17), (.14, .115, .26), (.86, .115, .26)):
        arch = np.vstack([oval(width * cx, height * top + width * half, width * half, width * half, 50, np.pi, 2 * np.pi), [(width * (cx + half), height * .74), (width * (cx - half), height * .74)]])
        wall = wall * (1 - sheet.mask(arch))
    size = 62
    row = np.floor(y / size)
    off = (row % 2) * 60
    u, v = ((x + off) % 122) / 122, (y % size) / size
    joint = smooth(0, .07, np.minimum(np.minimum(u, 1 - u) * 1.9, np.minimum(v, 1 - v)))
    tint = np.sin(row * 5.3 + np.floor((x + off) / 122) * 2.9) * .05
    shaded(sheet, wall, (.40 + tint) * (.50 + .50 * joint) + .06 * smooth(.2, .7, y / height), STONE, seed + 3, .05, .02)
    for cx, half, top in ((.5, .185, .17), (.14, .115, .26), (.86, .115, .26)):
        arch = np.vstack([[(width * (cx - half), height * .74)], oval(width * cx, height * top + width * half, width * half, width * half, 50, np.pi, 2 * np.pi), [(width * (cx + half), height * .74)]])
        sheet.line(arch, hexa('#2a2a38'), 26), sheet.line(arch, hexa('#8d8c98'), 15), sheet.line(arch - (2, 3), hexa('#c9c6c8'), 4)
        sill = box(width * (cx - half) - 18, height * .735, width * (cx + half) + 18, height * .757)
        shaded(sheet, sheet.mask(sill), .72, STONE, seed + 4)
        snow = curve(np.array([(width * (cx - half) - 8, height * .737), (width * (cx - half * .4), height * .724), (width * (cx + half * .5), height * .727), (width * (cx + half) + 8, height * .737)]), 30)
        sheet.poly(np.vstack([snow, [(width * (cx + half) + 8, height * .741), (width * (cx - half) - 8, height * .741)]]), hexa('#e8f0fb'), False)
    # Beams and the great bells.
    for k, a in enumerate((.02, .315, .685, .98)):
        plank(sheet, box(width * (a - .022), 0, width * (a + .022), height), .36, seed + 10 + k, ('#17100e', '#382419', '#5f402b', '#8a6446', '#b38a66'), along=False)
    for k, py in enumerate((.055, .80)):
        plank(sheet, box(0, height * py, width, height * (py + .035)), .46 - .1 * k, seed + 16 + k, ('#17100e', '#382419', '#5f402b', '#8a6446', '#b38a66'))
    for px, size_, py in ((.5, 330, .085), (.16, 210, .09), (.84, 210, .09)):
        picture, ring = open_bell(size_, BRASS, seed=seed + int(px * 100))
        h, w = picture.shape[:2]
        top, left = int(height * py), int(width * px - ring[0])
        sheet.line([(width * px, height * .06), (width * px, top + 14)], hexa('#2a1a12'), 14)
        sheet.lay(picture[..., :3] * .82, picture[..., 3], np.s_[top:top + h, left:left + w])
        sheet.line([(width * px, top + h - 20), (width * px + 5, height * .86)], hexa('#1c120c'), 8), sheet.line([(width * px, top + h - 20), (width * px + 5, height * .86)], hexa('#a98a5c'), 4)
    for k in range(5):
        plank(sheet, box(0, height * (.92 + .016 * k), width, height * (.936 + .016 * k)), .30 + .02 * k, seed + 30 + k)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.6)
    glow(picture, width * .50, height * .40, width * .40, hexa('#93acff'), .34)
    for px in (.24, .76):
        glow(picture, width * px, height * .56, width * .26, hexa('#ffbe70'), .70), glow(picture, width * px, height * .56, width * .03, hexa('#fff4d8'), 1.2)
    return np.clip(picture, 0, 1) * np.array([.90, .88, .94], np.float32)


def flagstones(width=1024, height=300, seed=291):
    """The floor of the tower: old stones with a little snow blown in; it repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    soft = noise(height, width // 2, 70, seed, 5, 3)
    soft = np.hstack([soft, soft[:, ::-1]])
    rows = np.array([0, 58, 128, 212, 320])
    row = np.searchsorted(rows, y, 'right') - 1
    high = (rows[1:] - rows[:-1])[np.clip(row, 0, 3)]
    u, v = ((x + (row % 2) * 64) % 128) / 128, (y - rows[row]) / high
    joint = smooth(0, .045, np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v) * .5))
    tint = np.sin(row * 3.1 + np.floor(((x + (row % 2) * 64) % width) / 128) * 2.7) * .06
    shaded(sheet, np.ones_like(x), (.62 + tint + soft * .10) * (.45 + .55 * joint) - .34 * y / height, STONE, seed, 0, .02)
    sheet.lay(hexa('#eef4fd'), smooth(.25, .75, soft + .55 - y / 90) * .9)
    return sheet.picture()[..., :3]


# ---- things of the story ------------------------------------------------------------------------

def sheep(size=170, seed=301):
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    dark = ('#1c1410', '#3a2a22', '#5e463a', '#8a6c5a')
    for px in (.30, .40, .62, .71):
        leg = rect(w * (px - .025), w * .66, w * (px + .025), w * .90)
        shaded(sheet, sheet.mask(leg), .5, dark, seed)
    wool = ('#8a8070', '#c4b9a4', '#ece4d2', '#fffdf4')
    rng = np.random.default_rng(seed)
    blobs = [(.5 + .27 * np.cos(a), .52 + .185 * np.sin(a), .115) for a in np.linspace(0, 2 * np.pi, 13)[:-1]] + [(.42, .5, .17), (.58, .52, .17), (.5, .46, .16)]
    for k, (px, py, r) in enumerate(blobs):
        d = np.hypot(x - px * w, y - py * w) / (r * w)
        shaded(sheet, smooth(1.03, .96, d), .76 - .24 * ((x - px * w) + 1.4 * (y - py * w)) / (r * w) - .3 * (py - .45), wool, seed + k, .06)
        for _ in range(2):
            a, q = rng.uniform(0, 6), rng.uniform(.2, .6)
            curl = oval(w * px + np.cos(a) * q * r * w, w * py + np.sin(a) * q * r * w, r * w * .22, r * w * .20, 16, 0, 4.4)
            sheet.line(curl, hexa('#b3a78f'), w * .010)
    head = curve(np.array([(.70, .30), (.82, .28), (.93, .40), (.92, .50), (.84, .53), (.73, .46), (.70, .30)]) * w, 50)
    shaded(sheet, sheet.mask(head), .62 - .5 * (y / w - .4), dark, seed + 20)
    ear = curve(np.array([(.72, .34), (.64, .33), (.60, .41), (.67, .43), (.72, .34)]) * w, 24)
    shaded(sheet, sheet.mask(ear), .44, dark, seed + 21)
    sheet.poly(oval(w * .825, w * .375, w * .022, w * .022, 14), hexa('#fffaf0')), sheet.poly(oval(w * .830, w * .378, w * .012, w * .013, 12), hexa('#120c0a'))
    tuft = np.hypot(x - w * .745, y - w * .275) / (w * .075)
    shaded(sheet, smooth(1.04, .95, tuft), .8 - .3 * (y - w * .28) / (w * .07), wool, seed + 22)
    return sheet.picture()


def glory(size=180, seed=310):
    """Light that breaks out of a cloud."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    c = np.array([w * .5, w * .44])
    for k in range(20):
        a = k * np.pi / 10
        way, long = np.array([np.sin(a), -np.cos(a)]), w * (.43 if k % 2 == 0 else .32)
        flank = np.array([-way[1], way[0]]) * w * (.034 if k % 2 == 0 else .024)
        ray = np.array([c + flank, c + way * long, c - flank])
        shaded(sheet, sheet.mask(ray), .92 - .62 * np.hypot(x - c[0], y - c[1]) / long, ('#c98a2b', '#f3c961', '#fff0b8', '#ffffff'), seed + k, .03)
    d = np.hypot(x - c[0], y - c[1]) / (w * .20)
    shaded(sheet, smooth(1.02, .97, d), 1.1 - .5 * d, ('#e8a22e', '#ffdc70', '#fff6cc', '#ffffff'), seed + 30, .03)
    cloud = ('#6f7ea6', '#a3b0d0', '#d6def0', '#ffffff')
    for k, (px, py, r) in enumerate(((.20, .76, .12), (.36, .70, .14), (.54, .72, .15), (.72, .74, .13), (.84, .79, .09), (.30, .82, .12), (.50, .83, .13), (.68, .83, .11))):
        d = np.hypot(x - px * w, (y - py * w) * 1.1) / (r * w)
        shaded(sheet, smooth(1.03, .96, d), .86 - .36 * (y - py * w) / (r * w) - .1 * (x - px * w) / (r * w), cloud, seed + 40 + k, .05)
    return sheet.picture()


def pearl():
    picture, _, ring = globe(140, PORCELAIN, 'star', '#c98a2b', 320)
    return picture, ring
