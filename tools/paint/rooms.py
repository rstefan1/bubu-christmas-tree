"""The rooms and places behind the trees, painted softer and calmer than the tree."""
import cv2
import numpy as np

from brush import Sheet, curve, glow, grain, hexa, mix, noise, oval, smooth
from ornaments import shaded

WOOD = ('#1d120d', '#38241a', '#573a28', '#7a5639', '#9c754f')


def plank(sheet, points, light, seed, tones=WOOD, along=True):
    """A piece of wood with its grain along x (or along y)."""
    low, high = np.floor(points.min(0) * sheet.fine).astype(int), np.ceil(points.max(0) * sheet.fine).astype(int) + 1
    low, high = np.maximum(low, 0), np.minimum(high, sheet.alpha.shape[::-1])
    w, h = high - low
    veins = np.zeros(sheet.alpha.shape, np.float32)
    veins[low[1]:high[1], low[0]:high[0]] = noise(h, w, 9, seed, 14, 3) if along else noise(w, h, 9, seed, 14, 3).T
    shaded(sheet, sheet.mask(points), light + veins * .10, tones, seed + 1, .08, .02)
    sheet.line(np.vstack([points, points[:1]]), hexa(tones[0]), 2.2)


def box(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float64)


def evening_view(width, height, seed=3):
    """Snowy hills and a few houses, at dusk, for the window."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    t = np.clip(y / height + noise(height, width, 60, seed, 4, 3) * .05, 0, 1)
    sky = mix(hexa('#2c3c66'), hexa('#7d6f93'), smooth(0, .42, t)[..., None])
    sky = mix(sky, hexa('#e9a987'), smooth(.34, .66, t)[..., None])
    sheet.lay(sky, np.ones_like(t))
    rng = np.random.default_rng(seed)
    for _ in range(46):
        sx, sy = rng.uniform(0, width), rng.uniform(0, height * .36)
        sheet.poly(oval(sx, sy, *(rng.uniform(.7, 1.7),) * 2, 10), hexa('#f4ead8'))
    for k, (base, high, near, far) in enumerate(((.60, .07, '#7f7ba0', '#a58fa6'), (.70, .06, '#8f96ba', '#c9b6c4'), (.82, .05, '#a9b7d6', '#e6dbe4'))):
        line = height * (base - high * (np.sin(x[0] / width * (4.2 + k) + k * 2.1) * .6 + noise(2, width, 70, seed + k, 1, 3)[0] * .5))
        land = smooth(line - 1, line + 1, y)
        sheet.lay(mix(hexa(far), hexa(near), smooth(0, height * .22, y - line)[..., None]), land)
        for _ in range(16 - 4 * k):
            tx = rng.uniform(0, width)
            ground, size = line[int(min(tx, width - 1))] + 3, height * (.035 + .03 * k) * rng.uniform(.7, 1.3)
            for level in range(3):
                top = ground - size * (1.5 - level * .42)
                sheet.poly([(tx, top), (tx + size * (.18 + .09 * level), top + size * .62), (tx - size * (.18 + .09 * level), top + size * .62)], mix(hexa('#39445f'), hexa('#27384a'), k / 2))
    for hx, size in ((.30, .10), (.70, .13)):
        cx, foot, s = width * hx, height * .83, height * size
        sheet.poly(box(cx - s * .7, foot - s * .8, cx + s * .7, foot), hexa('#4a3a40'))
        sheet.poly([(cx - s, foot - s * .72), (cx - s * .45, foot - s * 1.5), (cx + s * .45, foot - s * 1.5), (cx + s, foot - s * .72)], hexa('#dfe1ee'))
        for wx in (-.35, .3):
            sheet.poly(box(cx + s * (wx - .15), foot - s * .56, cx + s * (wx + .15), foot - s * .2), hexa('#ffd27a'))
    picture = sheet.picture()[..., :3].copy()
    for hx, size in ((.30, .10), (.70, .13)):
        glow(picture, width * hx, height * .80, height * .20, hexa('#ff9d45'), .8)
    return picture


def window(sheet, x, y, w, h, seed=3):
    """A wooden window with six panes, a sill with snow outside and an embroidered curtain."""
    view = evening_view(int(w), int(h), seed)
    f = sheet.fine
    big = cv2.resize(view, (int(w) * f, int(h) * f), interpolation=cv2.INTER_CUBIC)
    place = np.zeros_like(sheet.rgb)
    top, left = int(y) * f, int(x) * f
    place[top:top + big.shape[0], left:left + big.shape[1]] = big
    sheet.lay(place, sheet.mask(box(x, y, x + w - 1, y + h - 1)))
    bar = w * .035
    for k in (1, 2):
        plank(sheet, box(x, y + h * k / 3 - bar / 2, x + w, y + h * k / 3 + bar / 2), .42, seed + k)
    plank(sheet, box(x + w / 2 - bar * .8, y, x + w / 2 + bar * .8, y + h), .46, seed + 4, along=False)
    edge = w * .085
    for k, side in enumerate((box(x - edge, y - edge, x, y + h + edge), box(x + w, y - edge, x + w + edge, y + h + edge))):
        plank(sheet, side, .55 - .12 * k, seed + 5 + k, along=False)
    plank(sheet, box(x - edge * 1.5, y - edge * 1.1, x + w + edge * 1.5, y), .60, seed + 8)
    plank(sheet, box(x - edge * 1.7, y + h, x + w + edge * 1.7, y + h + edge * .9), .66, seed + 9)
    # The curtain: white linen with a red border, only at the top.
    gx, gy = sheet.grid()
    low = [(x + w * t, y + h * (.17 + .014 * np.cos(t * np.pi * 14))) for t in np.linspace(1, 0, 70)]
    cloth = np.vstack([[(x - edge * .4, y - edge * .3), (x + w + edge * .4, y - edge * .3)], low])
    folds = .16 * np.cos(gx / w * 58 + np.sin(gy / h * 9) * .6)
    shaded(sheet, sheet.mask(cloth), .56 + folds, ('#5b4a48', '#8f7a72', '#bfa794', '#e6d3b8'), seed + 12, .06)
    border = np.array(low)
    for lift, thick in ((h * .022, h * .013), (h * .050, h * .005)):
        sheet.line(border - (0, lift), hexa('#92303a'), thick)
    for k in range(4, 68, 5):
        cx, cy = border[k] - (0, h * .075)
        s = h * .013
        sheet.poly([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], hexa('#92303a'))


def stove(sheet, x, y, w, h, seed=20):
    """A stove of green tiles with a fire behind its small door."""
    clay = ('#16261f', '#274438', '#42695a', '#6f9480', '#a7bea0')
    gx, gy = sheet.grid()
    rows, columns = 6, 3
    shaded(sheet, sheet.mask(box(x, y, x + w, y + h)), .3 + 0 * gx, clay, seed)
    for r in range(rows):
        for c in range(columns):
            tx, ty, tw, th = x + w * c / columns, y + h * r / rows, w / columns, h / rows
            u, v = (gx - tx - tw / 2) / tw * 2, (gy - ty - th / 2) / th * 2
            lit = .46 - .16 * u * smooth(.6, .95, np.abs(u)) - .30 * v * smooth(.6, .95, np.abs(v)) + .18 * smooth(.62, .54, np.abs(u) + np.abs(v)) - .10 * (c - 1)
            shaded(sheet, sheet.mask(box(tx + 3, ty + 3, tx + tw - 3, ty + th - 3)), lit, clay, seed + r * 3 + c, .08)
    plank(sheet, box(x - w * .07, y - h * .05, x + w * 1.07, y), .62, seed + 40, clay)
    dx, dy, dw, dh = x + w * .27, y + h * .69, w * .46, h * .20
    sheet.poly(box(dx - 9, dy - 9, dx + dw + 9, dy + dh + 9), hexa('#17120f'))
    heat = np.hypot((gx - dx - dw / 2) / (dw * .62), (gy - dy - dh * .85) / (dh * .9))
    shaded(sheet, sheet.mask(box(dx, dy, dx + dw, dy + dh)), 1.05 - .85 * heat, ('#3a0f06', '#a8380e', '#f08a26', '#ffd773', '#fff4c4'), seed + 50, .22)
    for k in range(1, 5):
        sheet.line([(dx + dw * k / 5, dy), (dx + dw * k / 5, dy + dh)], hexa('#17120f'), 5)


def plates(sheet, x, y, w, seed=60):
    """A shelf with painted plates and jugs."""
    size = w * .105
    for k, paint in enumerate(('#9c3b34', '#3f6a78', '#4f7a4e', '#a9772f')):
        cx, cy = x + w * (.13 + .245 * k), y - size * 1.02
        gx, gy = sheet.grid()
        d = np.hypot(gx - cx, gy - cy) / size
        shaded(sheet, smooth(1.02, .98, d), .72 - .22 * ((gx - cx) + (gy - cy)) / size - .15 * smooth(.62, .7, d), ('#54433a', '#8f7a66', '#c6b193', '#e8d8b8'), seed + k, .06)
        sheet.lay(hexa(paint), smooth(.06, .03, np.abs(d - .82)) * .9)
        a = np.arctan2(gy - cy, gx - cx)
        sheet.lay(hexa(paint), smooth(.05, -.02, d - .30 - .24 * np.abs(np.cos(a * 3))) * .85)
        sheet.lay(hexa('#d9a748'), smooth(.16, .11, d))
    plank(sheet, box(x, y, x + w, y + w * .035), .62, seed + 9)
    for px in (.04, .93):
        plank(sheet, np.array([(x + w * px, y + w * .035), (x + w * (px + .03), y + w * .035), (x + w * (px + .03), y + w * .11), (x + w * px, y + w * .11)]), .4, seed + 10, along=False)


def cottage(width=1920, height=1080, seed=1):
    """The grandparents' room, in the evening."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    wall = .50 + noise(height, width, 260, seed, 1.4, 5) * .045 - .22 * smooth(.45, 0, y / height) + .10 * smooth(.5, 0, np.hypot(x / width - .82, y / height - .8))
    shaded(sheet, np.ones_like(x), wall, ('#2f211d', '#54402f', '#7c6048', '#a5835f', '#c9a77c'), seed, .05, .02)
    window(sheet, width * .085, height * .30, width * .20, height * .52)
    stove(sheet, width * .80, height * .40, width * .165, height * .70)
    plates(sheet, width * .47, height * .56, width * .22)
    ceiling = height * .15
    plank(sheet, box(0, 0, width, ceiling), .20, seed + 70)
    for k in range(1, 4):
        sheet.line([(0, ceiling * k / 4), (width, ceiling * k / 4)], hexa(WOOD[0]), 3)
    for k, (top, low) in enumerate(((.10, .02), (.36, .31), (.63, .68), (.89, .97))):
        half = width * .021
        plank(sheet, np.array([(width * top - half * .7, 0), (width * top + half * .7, 0), (width * low + half, ceiling * 1.14), (width * low - half, ceiling * 1.14)]), .46 - .05 * k, seed + 80 + k, along=False)
    plank(sheet, box(0, ceiling, width, ceiling + height * .038), .40, seed + 90)
    picture = sheet.picture()[..., :3].copy()
    glow(picture, width * .882, height * .95, width * .20, hexa('#ff8a30'), .55)
    glow(picture, width * .185, height * .58, width * .24, hexa('#7f86c4'), .30)
    return picture


def chest(sheet, x, y, w, h, seed=110):
    """A painted dowry chest."""
    tones = ('#2a1310', '#56261d', '#83402c', '#a9603f')
    plank(sheet, box(x, y + h * .16, x + w, y + h), .52, seed, tones)
    plank(sheet, box(x - w * .03, y, x + w * 1.03, y + h * .18), .66, seed + 1, tones)
    for k in range(3):
        cx, cy, r = x + w * (.18 + .32 * k), y + h * .58, h * .24
        for turn in range(8):
            a = turn * np.pi / 4
            tip = np.array([cx + np.cos(a) * r, cy + np.sin(a) * r])
            side = np.array([-np.sin(a), np.cos(a)]) * r * .20
            half = np.array([cx + np.cos(a) * r * .5, cy + np.sin(a) * r * .5])
            sheet.poly([(cx, cy), half + side, tip, half - side], hexa('#d8b270' if turn % 2 else '#c9543f'))
        sheet.poly(oval(cx, cy, r * .16, r * .16, 16), hexa('#f0dcae'))


def tall_room(width=1300, height=1500, seed=1):
    """The whole room, from the floor to the beams: Bubu passes it all while she climbs."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    wall = .48 + noise(height, width, 220, seed, 1.4, 5) * .05 - .24 * smooth(.42, .05, y / height) + .10 * smooth(.45, 0, np.hypot(x / width - .82, y / height - .74))
    shaded(sheet, np.ones_like(x), wall, ('#2f211d', '#54402f', '#7c6048', '#a5835f', '#c9a77c'), seed, .05, .02)
    window(sheet, width * .10, height * .27, width * .23, height * .29)
    window(sheet, width * .655, height * .22, width * .20, height * .25, 9)
    stove(sheet, width * .72, height * .56, width * .22, height * .40)
    plates(sheet, width * .385, height * .47, width * .22)
    chest(sheet, width * .12, height * .74, width * .30, height * .15)
    ceiling = height * .13
    plank(sheet, box(0, 0, width, ceiling), .20, seed + 70)
    for k in range(1, 4):
        sheet.line([(0, ceiling * k / 4), (width, ceiling * k / 4)], hexa(WOOD[0]), 3)
    for k, (top, low) in enumerate(((.10, .02), (.36, .31), (.63, .68), (.89, .97))):
        half = width * .024
        plank(sheet, np.array([(width * top - half * .7, 0), (width * top + half * .7, 0), (width * low + half, ceiling * 1.12), (width * low - half, ceiling * 1.12)]), .46 - .05 * k, seed + 80 + k, along=False)
    plank(sheet, box(0, ceiling, width, ceiling + height * .030), .40, seed + 90)
    for k in range(5):
        plank(sheet, box(0, height * (.90 + .02 * k), width, height * (.92 + .02 * k)), .30 + .03 * k, seed + 100 + k)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.7)
    glow(picture, width * .83, height * .90, width * .30, hexa('#ff8a30'), .6)
    glow(picture, width * .215, height * .42, width * .30, hexa('#7f86c4'), .28)
    glow(picture, width * .755, height * .34, width * .26, hexa('#7f86c4'), .24)
    wire = curve([(-20, height * .20), (width * .2, height * .235), (width * .42, height * .185), (width * .65, height * .23), (width * .86, height * .185), (width + 20, height * .22)], 120)
    for k in range(4, 118, 5):
        glow(picture, *wire[k], width * .032, hexa('#ffb866'), .85)
        glow(picture, *wire[k], width * .008, hexa('#fff4d8'), 1.2)
    return picture * np.array([.90, .85, .88], np.float32)


def floor(width=1024, height=300, seed=130):
    """Boards and a woven rug; the picture repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    tones = ('#1d120d', '#3d281c', '#5e4130', '#83603f')
    veins = noise(height, width // 2, 8, seed, 12, 3)
    veins = np.hstack([veins, veins[:, ::-1]])
    shaded(sheet, np.ones_like(x), .52 + veins * .10 - .35 * y / height, tones, seed, 0, .02)
    for k, py in enumerate((0, 92, 190)):
        sheet.line([(0, py), (width, py)], hexa('#170d09'), 3)
    top, low = 16, 176
    rows = (('#7c2a2c', 0, .16), ('#d9c49a', .16, .20), ('#2d4a4a', .20, .34), ('#d9c49a', .34, .37), ('#7c2a2c', .37, .63), ('#d9c49a', .63, .66), ('#2d4a4a', .66, .80), ('#d9c49a', .80, .84), ('#7c2a2c', .84, 1))
    weave = .90 + .10 * np.sin(x * 2 * np.pi / 4) * np.sin(y * 1.9)
    for color, a, b in rows:
        band = smooth(top + (low - top) * a - .5, top + (low - top) * a + .5, y) * smooth(top + (low - top) * b + .5, top + (low - top) * b - .5, y)
        sheet.lay(hexa(color) * (weave * (1.02 - .3 * y / height))[..., None], band)
    step = 64
    for k in range(width // step):
        cx, cy = (k + .5) * step, top + (low - top) * .5
        for size, color in ((22, '#d9c49a'), (15, '#2d4a4a'), (8, '#d9a748')):
            sheet.poly([(cx, cy - size * .86), (cx + size, cy), (cx, cy + size * .86), (cx - size, cy)], hexa(color))
        for row in (.27, .73):
            py = top + (low - top) * row
            sheet.poly([(cx - 12, py + 7), (cx, py - 7), (cx + 12, py + 7)], hexa('#d9a748'))
    return sheet.picture()[..., :3]


def nook(width=960, height=600, seed=7):
    """The little room inside the house that hangs in the tree."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    wall = .62 + noise(height, width, 160, seed, 1.4, 4) * .05 - .20 * smooth(.35, 0, y / height)
    shaded(sheet, np.ones_like(x), wall, ('#3a2a26', '#6b5140', '#a08263', '#d0b083', '#ecd3a4'), seed, .05, .02)
    window(sheet, width * .09, height * .24, width * .20, height * .36)
    plates(sheet, width * .375, height * .40, width * .27)
    stove(sheet, width * .74, height * .20, width * .20, height * .60)
    chest(sheet, width * .36, height * .60, width * .28, height * .20)
    plank(sheet, box(0, 0, width, height * .10), .36, seed + 70)
    for k in range(5):
        plank(sheet, box(width * (.03 + .22 * k), 0, width * (.07 + .22 * k), height * .13), .48, seed + 80 + k, along=False)
    for k in range(4):
        plank(sheet, box(0, height * (.80 + .05 * k), width, height * (.85 + .05 * k)), .38 + .03 * k, seed + 100 + k)
    picture = sheet.picture()[..., :3].copy()
    glow(picture, width * .84, height * .72, width * .34, hexa('#ff9438'), .55)
    glow(picture, width * .19, height * .45, width * .26, hexa('#7f86c4'), .22)
    glow(picture, width * .50, height * .10, width * .42, hexa('#ffce80'), .45)
    return picture
