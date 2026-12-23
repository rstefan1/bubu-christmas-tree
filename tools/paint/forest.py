"""The second tree: a fir in the snowy forest, with icicles, cones, robins and mittens."""
import cv2
import numpy as np

import fir
from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from ornaments import GOLD, GOLD_TONES, globe, loop, outline, rect, shaded

ICE = ('#17345c', '#3a6b9c', '#79aed0', '#c0e2ee', '#ffffff')
SNOW = ('#6f8fb4', '#a5bfd8', '#d8e6f0', '#f6fbff', '#ffffff')
BARK = ('#1c100b', '#3f2619', '#6b4429', '#9a6b43', '#c99a68')
WOOL = ('#3f0a16', '#8a1826', '#c12c35', '#e35a50', '#ff9f8a')


def heap(sheet, points, seed=1, light=.72):
    """A heap of snow: flat below, round and bluish at its foot."""
    points = np.asarray(points, np.float64)
    x, y = sheet.grid()
    top, low = points[:, 1].min(), points[:, 1].max()
    shaded(sheet, sheet.mask(points), light + .30 * smooth(low, top, y) - .22 * smooth(top + (low - top) * .5, low, y), SNOW, seed, .06, .02)


def cap(sheet, cx, y, half, high, seed=1, drips=5):
    """Snow lying on something round, with a few drips over the edge."""
    t = np.linspace(-1, 1, 40)
    upper = np.stack([cx + half * t, y - high * np.sqrt(np.clip(1 - t ** 2, 0, 1)) + high * .5 * np.abs(t) ** 2.2], 1)
    lower = np.stack([cx + half * t[::-1], y + high * (.42 * np.abs(t[::-1]) ** 2 + .16 * np.cos(t[::-1] * np.pi * drips) + .20)], 1)
    heap(sheet, np.vstack([upper, lower]), seed)


def frost(radius=146):
    picture, middle, ring = globe(radius, ICE, 'star', '#ffffff', 21)
    h, w = picture.shape[:2]
    sheet = Sheet(w, h)
    big = cv2.resize(np.dstack([picture[..., :3] * picture[..., 3:], picture[..., 3]]), (sheet.width * 2, sheet.height * 2), interpolation=cv2.INTER_CUBIC)
    sheet.alpha = np.clip(big[..., 3], 0, 1)
    sheet.rgb = np.clip(big[..., :3] / np.maximum(sheet.alpha[..., None], 1e-3), 0, 1)
    for side in (-1, 1):
        t = np.linspace(.16, .74, 24)
        a = -np.pi / 2 + side * t
        outer = np.stack([middle[0] + np.cos(a) * radius * 1.035, middle[1] + np.sin(a) * radius * 1.035], 1)
        deep = 1 - (.13 * np.sin(np.pi * (t - .16) / .58) ** .6 + .02 * np.cos(t * 26))
        inner = np.stack([middle[0] + np.cos(a) * radius * deep, middle[1] + np.sin(a) * radius * deep], 1)
        heap(sheet, np.vstack([outer, inner[::-1]]), 5 + side)
    return sheet.picture(), ring


def pinecone(width=196, seed=22):
    w = width
    sheet = Sheet(w * 1.16, w * 1.72)
    cx, top, low = w * .58, w * .34, w * 1.66
    x, y = sheet.grid()
    loop(sheet, cx, w * .115, w * .085, w * .026)
    sheet.line([(cx, w * .19), (cx, top)], hexa(GOLD['mid']), w * .03)
    body = curve(np.array([(0, .28), (.34, .36), (.47, .62), (.44, .95), (.30, 1.34), (0, 1.64), (-.30, 1.34), (-.44, .95), (-.47, .62), (-.34, .36), (0, .28)]) * w + (cx, 0), 90)
    shaded(sheet, sheet.mask(body), .10 + 0 * x, BARK, seed)
    rows = 10
    for r in range(rows - 1, -1, -1):
        t = (r + .3) / rows
        py = top + (low - top) * t * .93
        half = w * .46 * np.sin(np.pi * (.18 + .80 * t ** .82)) ** .72
        count = 5 if r % 2 else 4
        for k in np.argsort(-np.abs(np.arange(count) - (count - 1) / 2)):
            u = (k - (count - 1) / 2) / ((count - 1) / 2 + .35)
            px = cx + half * np.sin(u * 1.25)
            s = w * .165 * (1 - .28 * abs(u)) * (1 - .30 * t)
            lean = u * .55
            scale = np.array([(-.95, -.55), (-1.0, .10), (-.45, .72), (0, .95), (.45, .72), (1.0, .10), (.95, -.55)]) * s
            c, d = np.cos(lean), -np.sin(lean)
            shape = curve(np.vstack([scale, scale[:1]]) @ np.array([[c, d], [-d, c]]).T + (px, py), 34)
            shaded(sheet, sheet.mask(shape), .66 - .26 * u - 1.0 * (y - py) / (w * .5) + .22 * smooth(py + s * .45, py + s * .9, y), BARK, seed + r * 7 + int(k), .10)
            outline(sheet, shape, '#170c08', w * .010)
            if r < 6:
                sheet.line(shape[9:26] - (0, s * .10), hexa('#e8f3fb'), s * (.20 - .02 * r), s * (.20 - .02 * r))
    cap(sheet, cx, w * .40, w * .40, w * .15, seed, 5)
    return sheet.picture(), (cx, w * .03)


def robin(width=250, seed=23):
    """A plump robin; Bubu stands on its back."""
    w = width
    sheet = Sheet(w * 1.16, w * 1.12)
    cx, cy = w * .56, w * .66
    x, y = sheet.grid()
    loop(sheet, cx, w * .085, w * .065, w * .022)
    sheet.line([(cx, w * .15), (cx, w * .32)], hexa(GOLD['mid']), w * .022)
    back = ('#2b1a12', '#58402c', '#8d6f50', '#b99c78', '#e2cba6')
    tail = curve(np.array([(-.28, .02), (-.50, -.04), (-.55, .06), (-.46, .12), (-.26, .16), (-.28, .02)]) * w + (cx, cy), 40)
    shaded(sheet, sheet.mask(tail), .42 - 1.4 * (y - cy) / w, back, seed)
    outline(sheet, tail, back[0], w * .007)
    body = curve(np.array([(-.34, -.02), (-.24, -.24), (-.04, -.34), (.16, -.33), (.32, -.22), (.37, -.04), (.33, .16), (.18, .31), (-.02, .35), (-.22, .26), (-.34, .10), (-.34, -.02)]) * w + (cx, cy), 120)
    inside = sheet.mask(body)
    light = .72 - .45 * (y - cy) / w - .22 * np.abs(x - cx - .08 * w) / w
    shaded(sheet, inside, light, back, seed + 1, .10)
    belly = curve(np.array([(.02, .36), (-.20, .24), (-.12, .10), (.06, .12), (.20, .14), (.34, .10), (.30, .22), (.18, .33), (.02, .36)]) * w + (cx, cy), 60)
    shaded(sheet, sheet.mask(belly) * inside, light + .10, ('#7a6a5a', '#b8a892', '#e6dcc8', '#fffaf0'), seed + 2, .10)
    breast = curve(np.array([(.16, -.24), (.30, -.26), (.42, -.06), (.36, .12), (.20, .19), (.04, .14), (.02, -.02), (.08, -.14), (.16, -.24)]) * w + (cx, cy), 70)
    shaded(sheet, sheet.mask(breast) * inside, light + .06, ('#6d1d0c', '#b63a16', '#e86a2a', '#ffa35a', '#ffd3a0'), seed + 3, .12)
    rng = np.random.default_rng(seed)
    for _ in range(150):
        a, r = rng.uniform(0, 6.28), rng.uniform(.1, .9) ** .5
        px, py = cx + np.cos(a) * r * w * .33, cy + np.sin(a) * r * w * .32
        sheet.line([(px, py), (px - w * .016, py + w * .020)], hexa('#fff3dc') if rng.random() < .5 else hexa('#3a2014'), w * .004, w * .002)
    wing = curve(np.array([(.06, -.10), (-.10, -.16), (-.30, -.04), (-.44, .10), (-.24, .13), (-.04, .12), (.07, .02), (.06, -.10)]) * w + (cx, cy), 60)
    shaded(sheet, sheet.mask(wing), .52 - 1.0 * (y - cy) / w, back, seed + 4, .08)
    outline(sheet, wing, back[0], w * .008)
    for k in range(4):
        t = k / 3
        sheet.line(curve(np.array([(-.02 - .05 * t, -.02 + .05 * t), (-.16, .03 + .03 * t), (-.36 + .06 * t, .09 + .02 * t)]) * w + (cx, cy), 16), hexa('#f0dcb6'), w * .008, w * .004)
    ex, ey = cx + w * .215, cy - w * .165
    sheet.poly(oval(ex, ey, w * .032, w * .035, 24), hexa('#120b08'))
    sheet.poly(oval(ex + w * .010, ey - w * .012, w * .010, w * .010, 12), hexa('#ffffff'))
    beak = np.array([(.315, -.17), (.44, -.125), (.32, -.095)]) * w + (cx, cy)
    shaded(sheet, sheet.mask(beak), .6 - 3 * (y - cy + .13 * w) / w, GOLD_TONES, seed + 5)
    cap(sheet, cx - w * .01, cy - w * .305, w * .20, w * .075, seed, 3)
    return sheet.picture(), (cx, w * .02)


def icicle(width=196, seed=24):
    """Icicles under a silver cap covered with snow."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.62)
    cx = w * .56
    x, y = sheet.grid()
    loop(sheet, cx, w * .11, w * .085, w * .026, dict(dark='#33465e', mid='#7b93aa', light='#c4d6e2', shine='#ffffff'))
    for off, long, fat in ((-.33, .62, .085), (.33, .70, .085), (-.17, .92, .105), (.18, .86, .10), (0, 1.22, .125)):
        px, foot = cx + off * w, w * .36
        t = np.linspace(0, 1, 26)
        half = w * fat * (1 - t) ** .75 * (1 + .10 * np.sin(t * 19 + off * 9))
        shape = np.vstack([np.stack([px - half, foot + t * long * w], 1), np.stack([px + half, foot + t * long * w], 1)[::-1]])
        across = (x - px) / (w * fat)
        shaded(sheet, sheet.mask(shape), .56 - .34 * across + .22 * np.cos(across * 5) + .10 * np.sin(y / w * 16), ICE, seed + int(off * 30) + 20, .06)
        sheet.line(np.stack([px - half * .45, foot + t * long * w], 1)[1:20], hexa('#ffffff'), w * .020, w * .004)
        outline(sheet, shape, '#3b6b98', w * .008)
    plate = curve(np.array([(-.44, .34), (-.36, .25), (0, .21), (.36, .25), (.44, .34), (.30, .42), (0, .45), (-.30, .42), (-.44, .34)]) * w + (cx, 0), 60)
    shaded(sheet, sheet.mask(plate), .6 - .6 * (x - cx) / w, ('#2b3d55', '#6c859e', '#b8ccda', '#ffffff'), seed, .04)
    cap(sheet, cx, w * .30, w * .43, w * .11, seed, 7)
    return sheet.picture(), (cx, w * .03)


def mitten(width=210, seed=25):
    """A knitted mitten with a white border; the snow lies in its cuff."""
    w = width
    sheet = Sheet(w * 1.20, w * 1.52)
    cx = w * .54
    x, y = sheet.grid()
    loop(sheet, cx, w * .10, w * .075, w * .024)
    sheet.line([(cx, w * .17), (cx, w * .30)], hexa('#e8dcc8'), w * .022)
    hand = curve(np.array([(-.33, .46), (.33, .46), (.37, .74), (.40, .80), (.52, .70), (.62, .74), (.62, .88), (.50, 1.06), (.38, 1.12), (.34, 1.30), (.18, 1.46), (-.08, 1.48), (-.30, 1.36), (-.40, 1.10), (-.38, .80), (-.33, .46)]) * w + (cx, 0), 150)
    inside = sheet.mask(hand)
    light = .66 - .38 * (x - cx) / w - .22 * np.abs(y / w - .9)
    stitch = .10 * np.cos(x / w * 2 * np.pi * 17) + .06 * np.cos((y / w + .018 * np.cos(x / w * 2 * np.pi * 17)) * 2 * np.pi * 24)
    shaded(sheet, inside, light + stitch, WOOL, seed, .04)
    pattern = Sheet(sheet.width, sheet.height)
    for row, py in enumerate((.60, 1.20)):
        for k in range(9):
            px = cx + w * (-.40 + .10 * k)
            s = w * .034
            pattern.poly([(px, w * py - s), (px + s, w * py), (px, w * py + s), (px - s, w * py)], hexa('#fff4e2'))
    fx, fy = cx - w * .02, w * .90
    for k in range(8):
        a = k * np.pi / 4
        way, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        pattern.poly([np.array([fx, fy]), np.array([fx, fy]) + (way * .11 + side * .045) * w, np.array([fx, fy]) + way * w * .19, np.array([fx, fy]) + (way * .11 - side * .045) * w], hexa('#fff4e2'))
    sheet.lay(pattern.rgb * (.72 + .4 * np.clip(light + stitch, 0, 1))[..., None], pattern.alpha * inside * .95)
    outline(sheet, hand, WOOL[0], w * .010)
    rng = np.random.default_rng(seed)
    for k in range(230):
        t = rng.uniform(-1, 1)
        px, py = cx + w * .385 * t, w * (.40 + rng.uniform(-.075, .075))
        d = w * rng.uniform(.030, .050)
        shaded_color = mix(hexa('#9db4cc'), hexa('#ffffff'), np.clip(.75 - (py / w - .40) * 5 - .25 * t + rng.uniform(-.15, .15), 0, 1))
        sheet.poly(oval(px, py, d, d * .8, 14), shaded_color)
    cap(sheet, cx, w * .345, w * .33, w * .07, seed, 4)
    return sheet.picture(), (cx, w * .03)


def stump(width, seed=26, logs=1):
    """A sawn stump under snow: the first step from the ground."""
    w = width
    sheet = Sheet(w * 1.16, w * 1.0)
    cx, lid, low = w * .58, w * .26, w * .96
    x, y = sheet.grid()
    body = curve(np.array([(-.40, .26), (-.41, .60), (-.44, .84), (-.54, .95), (.54, .95), (.44, .84), (.41, .60), (.40, .26)]) * w + (cx, 0), 80)
    bark = noise(sheet.alpha.shape[1], sheet.alpha.shape[0], 22, seed, 7, 3).T * .34
    shaded(sheet, sheet.mask(body), .52 - .5 * (x - cx) / w + bark, BARK, seed, .05)
    outline(sheet, body, BARK[0], w * .008)
    if logs:
        d = np.hypot((x - cx - w * .05) / (w * .13), (y - w * .62) / (w * .15))
        shaded(sheet, smooth(1.04, .96, d), .75 + .16 * np.cos(d * 17), ('#6b4429', '#b88a58', '#e0bc88', '#f6dfb4'), seed + 1, .04)
    cap(sheet, cx, lid + w * .07, w * .46, w * .20, seed, 5)
    for k, px in enumerate((-.46, .44)):
        cap(sheet, cx + px * w, low - w * .01, w * .14, w * .08, seed + k + 3, 2)
    return sheet.picture(), (cx, lid - w * .02)


def snowball(width, seed=27):
    w = width
    sheet = Sheet(w * 1.1, w * .84)
    x, y = sheet.grid()
    for px, py, r in ((.28, .56, .24), (.80, .58, .22), (.55, .42, .34)):
        d = np.hypot(x - px * w, y - py * w) / (r * w)
        shaded(sheet, smooth(1.02, .98, d), .80 - .32 * ((x - px * w) + 1.4 * (y - py * w)) / (r * w) * .8, SNOW, seed, .08)
    return sheet.picture(), (w * .55, w * .09)


def gust(width=300):
    """A soft white stroke with a curl at its end: the wind."""
    sheet = Sheet(width, width * .34)
    w = width
    t = np.linspace(0, 1, 90)
    line = np.stack([w * (.03 + .72 * t), w * (.24 + .035 * np.sin(t * 5))], 1)
    a = np.linspace(np.pi / 2, -np.pi * 1.15, 50)
    r = np.linspace(.092, .040, 50)
    curl = np.stack([w * (.75 + .11 * 0 + r * np.cos(a)), w * (.24 - .035 - .070 + r * np.sin(a) + .010)], 1)
    for path, a0, a1 in ((line, .004, .026), (curl, .026, .006)):
        sheet.line(path, hexa('#f4fbff'), w * a0, w * a1)
    sheet.line(np.stack([w * (.16 + .42 * t), w * (.30 + .02 * np.sin(t * 5 + 1))], 1), hexa('#e2f2ff'), w * .003, w * .014)
    picture = sheet.picture()
    picture[..., 3] = cv2.GaussianBlur(picture[..., 3], (0, 0), 1.1) * .8
    picture[..., :3] = hexa('#f2faff')
    return picture, (w / 2, w * .2)


def squirrel(size=190, seed=28):
    """A red squirrel in the middle of a leap."""
    s = size
    sheet = Sheet(s * 1.3, s)
    x, y = sheet.grid()
    fur = ('#4a1c0a', '#8d3d14', '#c96a28', '#ee9c50', '#ffd09a')
    o = np.array([s * .62, s * .56])

    def part(points, light, k, tones=fur):
        shape = curve(np.vstack([points, points[:1]]) * s + o, 60)
        shaded(sheet, sheet.mask(shape), light - .5 * (y - o[1]) / s, tones, seed + k, .12)
        outline(sheet, shape, tones[0], s * .008)
    part(np.array([(-.18, .06), (-.34, .10), (-.52, -.04), (-.58, -.28), (-.44, -.42), (-.32, -.34), (-.40, -.20), (-.32, -.06), (-.18, -.08)]), .62, 1)
    part(np.array([(-.24, .00), (-.10, -.13), (.14, -.12), (.26, -.02), (.18, .10), (-.06, .15), (-.24, .12)]), .66, 2)
    part(np.array([(-.22, .06), (-.10, .10), (-.18, .22), (-.38, .30), (-.42, .26), (-.28, .16)]), .5, 3)
    part(np.array([(.16, .04), (.24, .02), (.42, .14), (.44, .18), (.38, .18), (.18, .12)]), .55, 4)
    part(np.array([(.22, -.20), (.20, -.33), (.28, -.26)]), .5, 5)
    part(np.array([(.16, -.06), (.20, -.20), (.34, -.24), (.46, -.12), (.44, -.05), (.32, .02), (.20, .02)]), .68, 6)
    part(np.array([(.02, .10), (.18, .06), (.14, .12), (-.02, .14)]), .8, 7, ('#a88a6a', '#e0cdb0', '#fff4e0', '#ffffff'))
    e = o + (s * .34, -s * .13)
    sheet.poly(oval(*e, s * .024, s * .026, 18), hexa('#120b08'))
    sheet.poly(oval(e[0] + s * .007, e[1] - s * .008, s * .008, s * .008, 10), hexa('#ffffff'))
    sheet.poly(oval(o[0] + s * .455, o[1] - s * .085, s * .014, s * .012, 10), hexa('#2a120a'))
    return sheet.picture()


# ---- branches under snow ------------------------------------------------------------------------

SNOWBLUE = dict(fir.BLUE, tip='#c2dbe6', light='#6f9db3')
SNOWGREEN = dict(fir.GREEN, mid='#2d5a5a', light='#5e8f8c', tip='#c6dcd8')


def snowy_bough(*words):
    """A branch of fir with snow on the twigs that look up."""
    picture, foot = fir.bough(*words)
    h, w = picture.shape[:2]
    seed = words[3]
    cover = picture[..., 3]
    # How far below the upper edge of the branch every place is.
    solid = cv2.GaussianBlur(cover, (0, 0), 3) > .45
    above = np.maximum.accumulate(solid, 0)
    depth = np.cumsum(above, 0).astype(np.float32)
    first = np.where(solid.any(0), solid.argmax(0), h).astype(np.float32)
    first = cv2.GaussianBlur(first[None], (0, 0), 11)[0]
    steep = np.abs(np.gradient(first))
    y = np.mgrid[0:h, 0:w][0].astype(np.float32)
    down = y - first[None]
    thick = 15 + 13 * noise(2, w, 46, seed, 1, 3)[0]
    x = np.linspace(0, 1, w)
    thick = np.clip(thick, 0, 40) * smooth(0, .10, x) * smooth(1, .90, x) * smooth(2.2, .9, steep)
    snow = smooth(thick + 1.5, thick - 1.5, down) * smooth(-9, -5, down) * smooth(.2, .6, cv2.GaussianBlur(cover, (0, 0), 4))
    # Smaller heaps on the twigs inside.
    lumps = smooth(.30, .52, noise(h, w, 30, seed + 5, 2.6, 3)) * smooth(.75, 1, cv2.GaussianBlur(cover, (0, 0), 2)) * smooth(h * .75, h * .25, y)
    whole = np.clip(np.maximum(snow, lumps * .42), 0, 1)
    raised = np.clip((cv2.GaussianBlur(whole, (0, 0), 2) - np.roll(cv2.GaussianBlur(whole, (0, 0), 2), 5, 0)) * 1.6, -.5, .5)
    color = mix(hexa('#8fb0cf'), hexa('#ffffff'), np.clip(.70 + raised + noise(h, w, 9, seed + 7, 2, 2) * .10, 0, 1)[..., None])
    out = picture.copy()
    alpha = whole + cover * (1 - whole)
    out[..., :3] = np.where(alpha[..., None] > 1e-3, (color * whole[..., None] + picture[..., :3] * (cover * (1 - whole))[..., None]) / np.maximum(alpha, 1e-3)[..., None], 0)
    out[..., 3] = alpha
    return np.clip(out, 0, 1).astype(np.float32), foot


def snowy_limb(*words):
    picture, top = fir.limb(*words)
    h, w = picture.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    half = words[0] / 2
    t = (x - top[0]) / half
    line = top[1] + 26 * np.abs(t) ** 6 + 3 * np.sin(x / 60)
    edge = noise(2, w, 34, words[2] + 3, 1, 2)[0]
    low, high = line + 13 + 9 * edge[None], line - 9 - 3 * np.cos(t * 5)
    snow = smooth(low + 1.2, low - 1.2, y) * smooth(high - 1.2, high + 1.2, y) * smooth(1.01, .97, np.abs(t))
    color = mix(hexa('#8fb0cf'), hexa('#ffffff'), smooth(low, high + 3, y)[..., None])
    alpha = snow + picture[..., 3] * (1 - snow)
    rgb = (color * snow[..., None] + picture[..., :3] * (picture[..., 3] * (1 - snow))[..., None]) / np.maximum(alpha, 1e-3)[..., None]
    return np.clip(np.dstack([rgb, alpha]), 0, 1).astype(np.float32), top


# ---- the forest behind the tree -------------------------------------------------------------------

def far_fir(sheet, x, ground, high, dark, snow, rng):
    """A fir seen from far away: tiers with a little snow on them."""
    tiers = 7
    for k in range(tiers):
        t = k / tiers
        top, half = ground - high * (1 - t * .86), high * (.05 + .235 * (t + .14))
        low = top + high * .24
        n = 9
        edge = [(x + half * (1 - 2 * j / n) + rng.uniform(-2, 2), low + (high * .022 if j % 2 else -high * .012)) for j in range(n + 1)]
        sheet.poly([(x, top)] + edge, mix(dark, dark * .72, t), False)
        for side in (-1, 1):
            sheet.poly([(x, top + 1), (x + side * half * .80, low - high * .030), (x + side * half * .52, low - high * .052), (x + side * half * .30, low - high * .080)], snow, False)


def wood(width=1300, height=1500, seed=41):
    """A clearing in the snowy forest, under the moon."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    t = np.clip(y / height + noise(height, width, 240, seed, 3, 4) * .05, 0, 1)
    sky = mix(hexa('#101b3f'), hexa('#2b4378'), smooth(0, .40, t)[..., None])
    sky = mix(sky, hexa('#7f93bd'), smooth(.34, .70, t)[..., None])
    sheet.lay(sky, np.ones_like(t))
    rng = np.random.default_rng(seed)
    for _ in range(170):
        r = rng.uniform(.8, 2.4)
        sheet.poly(oval(rng.uniform(0, width), rng.uniform(0, height * .46), r, r, 10), hexa('#fdf5e0'))
    for k, (base, size, dark, snow, land) in enumerate(((.66, .22, '#48639a', '#7f98c4', '#8ea6ce'), (.75, .32, '#2d4676', '#8aa5d0', '#a3bade'), (.87, .47, '#172a4c', '#9fb9de', '#c3d6ee'))):
        line = height * (base - .022 * np.sin(x[0] / width * (5 + k * 2) + k * 2))
        places = np.linspace(-.02, 1.02, 15 - k * 4) + rng.normal(0, .018, 15 - k * 4)
        for px in places:
            far_fir(sheet, px * width, line[int(np.clip(px * width, 0, width - 1))] + 12, height * size * rng.uniform(.72, 1.08), hexa(dark), mix(hexa(dark), hexa(snow), .55), rng)
        ground = smooth(line - 2, line + 2, y + noise(height, width, 90, seed + k, 3, 2) * 5)
        sheet.lay(mix(hexa(land), hexa(land) * .70, smooth(0, height * .20, y - line)[..., None]), ground)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.5)
    mx, my = width * .76, height * .17
    glow(picture, mx, my, width * .42, hexa('#9fb8ff'), .55)
    d = np.hypot(x - mx, y - my) / 62
    moon = mix(hexa('#fff7de'), hexa('#d9d2c0'), smooth(.1, .5, noise(height, width, 34, seed + 9, 1, 3))[..., None])
    disc = smooth(1.02, .97, d)[..., None]
    picture = picture * (1 - disc) + moon * disc
    glow(picture, width * .22, height * .60, width * .30, hexa('#a9b8ff'), .16)
    return np.clip(picture, 0, 1) * np.array([.92, .92, .96], np.float32)


def snow_ground(width=1024, height=300, seed=43):
    """Deep snow with small shadows; it repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    turn = x / width * 2 * np.pi
    line = 26 + 7 * np.sin(turn * 2) + 5 * np.sin(turn * 5 + 1)
    wave = noise(height, width // 2, 60, seed, 5, 3)
    wave = np.hstack([wave, wave[:, ::-1]])
    depth = (y - line) / (height - 26)
    shaded(sheet, np.ones_like(x), .82 - .62 * np.clip(depth, 0, 1) + wave * .09 + .10 * smooth(.10, 0, depth), ('#4a6796', '#7d9ac4', '#b3c9e4', '#e6f0fa', '#ffffff'), seed, 0, .02)
    rng = np.random.default_rng(seed)
    for _ in range(90):
        sheet.poly(oval(rng.uniform(4, width - 4), rng.uniform(50, height), 1.5, 1.2, 8), hexa('#ffffff'))
    return sheet.picture()[..., :3]


# ---- things of the story ----------------------------------------------------------------------------

def order(size=150, seed=45):
    """The command of the emperor: a rolled letter with a red seal."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    paper = ('#8a6332', '#cfa765', '#f0d9a2', '#fdf2d0')
    a = np.radians(-24)
    u, v = ((x - w / 2) * np.cos(a) + (y - w / 2) * np.sin(a)) / w, (-(x - w / 2) * np.sin(a) + (y - w / 2) * np.cos(a)) / w

    def turned(points):
        p = np.asarray(points, np.float64)
        return np.stack([p[:, 0] * np.cos(a) - p[:, 1] * np.sin(a), p[:, 0] * np.sin(a) + p[:, 1] * np.cos(a)], 1) * w + w / 2
    roll = turned(rect(-.42, -.16, .42, .16))
    shaded(sheet, sheet.mask(roll), .72 - 2.2 * v, paper, seed)
    outline(sheet, roll, paper[0], w * .010)
    for side in (-1, 1):
        shaded(sheet, sheet.mask(turned(oval(side * .42, 0, .055, .16, 30))), .55 + .18 * np.cos(np.hypot(u - side * .42, v * .4) * 120), paper, seed + 1)
    shaded(sheet, sheet.mask(turned(rect(-.045, -.17, .045, .17))), .6 - 2.4 * v, ('#4a0810', '#a01420', '#dc332f', '#ff8a70'), seed + 2)
    d = np.hypot(u, v - .03) / .125
    shaded(sheet, smooth(1.03, .97, d + .05 * np.cos(np.arctan2(v - .03, u) * 9)), .62 - 1.6 * (u + v) + .16 * smooth(.7, .62, d), ('#4a0810', '#97121e', '#cf2a2a', '#ff8a70'), seed + 3)
    return sheet.picture()


def travel(size=160, seed=46):
    """A walking staff with a bundle."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    staff = np.array([(.20, .97), (.78, .06)]) * w
    sheet.line(staff, hexa('#3b2013'), w * .055), sheet.line(staff, hexa('#94663a'), w * .036), sheet.line(staff - (w * .006, w * .004), hexa('#d1a06a'), w * .010)
    bag = curve(np.array([(.42, .34), (.62, .30), (.84, .44), (.92, .66), (.78, .86), (.54, .88), (.36, .74), (.34, .52), (.42, .34)]) * w, 80)
    shaded(sheet, sheet.mask(bag), .74 - .8 * (y / w - .55) - .5 * (x / w - .62) + .12 * np.cos(x / w * 40 + y / w * 14), ('#3a2a18', '#7d5c34', '#b8935a', '#e6c88e'), seed, .08)
    outline(sheet, bag, '#3a2412', w * .012)
    knot = curve(np.array([(.40, .30), (.52, .20), (.64, .26), (.62, .36), (.48, .40), (.40, .30)]) * w, 40)
    shaded(sheet, sheet.mask(knot), .7 - 1.4 * (y / w - .3), ('#4a1a14', '#8d3428', '#c65a42', '#f09a78'), seed + 1)
    outline(sheet, knot, '#3a1410', w * .010)
    return sheet.picture()


def city(size=170, seed=47):
    """Bethlehem: houses behind a wall with a gate."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    clay = ('#5f3d24', '#a07040', '#d6a669', '#f8dda8')
    for k, (px, py, half, high) in enumerate(((.24, .50, .13, .26), (.52, .44, .15, .32), (.78, .52, .12, .26), (.38, .58, .13, .22), (.66, .60, .12, .20))):
        a = rect(w * (px - half), w * (py - high * .6), w * (px + half), w * .74)
        shaded(sheet, sheet.mask(a), .78 - 1.2 * (x / w - px) - .3 * (y / w - py), clay, seed + k)
        outline(sheet, a, '#54331d', w * .008)
        s = .028
        shaded(sheet, sheet.mask(rect(w * (px - s), w * (py - .06), w * (px + s), w * (py + .02))), .8, ('#5a2c12', '#e09a3c', '#ffe08e'), seed + 9)
    wall = np.array([(.06, .64)] + [(.06 + .88 * j / 22, .64 - (.045 if (j // 2) % 2 else 0)) for j in range(23)] + [(.94, .90), (.06, .90)]) * w
    shaded(sheet, sheet.mask(wall), .70 - .4 * (x / w - .4) - .5 * (y / w - .74), clay, seed + 10)
    outline(sheet, wall, '#54331d', w * .010)
    gate = np.vstack([oval(w * .5, w * .76, w * .095, w * .095, 24, np.pi, 2 * np.pi), [(w * .595, w * .90), (w * .405, w * .90)]])
    shaded(sheet, sheet.mask(gate), .20 + .5 * smooth(.09, 0, np.hypot(x / w - .5, y / w - .84)), ('#2a150c', '#7a3f18', '#ffc862'), seed + 11)
    outline(sheet, gate, '#3a2010', w * .012)
    return sheet.picture()
