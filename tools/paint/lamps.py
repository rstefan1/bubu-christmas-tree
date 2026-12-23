"""The sixth tree: large coloured lamps and paper stars, on a terrace under the night sky."""
import cv2
import numpy as np

from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from ornaments import GOLD, GOLD_TONES, loop, outline, rect, shaded
from rooms import box

GLASS = {
    'red': (('#23060c', '#4c0d18', '#7d1a26', '#b04048', '#ecb0a8'), ('#9a1018', '#e0302c', '#ff6a50', '#ffc49c', '#fffbe8')),
    'amber': (('#2c1606', '#5c340c', '#925a18', '#c08a3e', '#f0d8a4'), ('#a4540a', '#ee9a24', '#ffc850', '#ffeda8', '#ffffff')),
    'green': (('#061c14', '#0e3c2a', '#1c6446', '#4a9470', '#b8e0c8'), ('#0c6a44', '#26b472', '#6ce8a0', '#d0ffd8', '#ffffff')),
    'blue': (('#08142e', '#122c5a', '#1f4c8c', '#4c80ba', '#b8d8f0'), ('#1a4ca0', '#3088e0', '#74c0fc', '#d4f0ff', '#ffffff')),
}
SOCKET = ('#0c1016', '#1e262e', '#3c4852', '#74808a', '#c4ccd0')
PAPER = (('#3c3a58', '#6a6888', '#9c9ab4', '#cccad8', '#f0eef4'), ('#c07a2c', '#f0b050', '#ffd98a', '#fff2c8', '#ffffff'))
NIGHT = ('#0b1230', '#18224c', '#2c3a72', '#4d5e9c', '#8896c8')


def lamp(tone='red', lit=False, height=300, seed=401):
    """A large lamp of ribbed glass that hangs from its socket."""
    h = height
    sheet = Sheet(h * .76, h * 1.06)
    cx = h * .38
    x, y = sheet.grid()
    loop(sheet, cx, h * .060, h * .052, h * .018)
    drop = curve(np.array([(-.15, .29), (-.27, .42), (-.315, .57), (-.25, .76), (-.12, .92), (0, 1.02), (.12, .92), (.25, .76), (.315, .57), (.27, .42), (.15, .29), (0, .27), (-.15, .29)]) * h + (cx, 0), 120)
    v = y / h
    half = np.interp(v, (.27, .42, .57, .76, .92, 1.02), (.15, .27, .315, .25, .12, .01)) * h
    a = np.clip((x - cx) / half, -1, 1)
    ribs = .09 * np.cos(np.arcsin(a) * 11)
    d = np.hypot(a * .9, (v - .60) / .40)
    light = (1.10 - .72 * d + ribs) if lit else (.36 - .22 * a - .22 * (v - .6) + ribs * 1.3 + .22 * smooth(.6, 1, a) * smooth(.4, .8, v))
    tones = GLASS[tone][1 if lit else 0]
    inside = sheet.mask(drop)
    shaded(sheet, inside, light, tones, seed, .04)
    if lit:
        sheet.lay(hexa('#fffef4'), smooth(1.1, .2, np.hypot((x - cx) / (h * .10), (v - .57) / .17)) * .85 * inside)
    sheet.lay(hexa('#ffffff'), smooth(1.1, .6, np.hypot((x - cx + h * .13) / (h * .035), (v - .47) / .085)) * (.8 if lit else .55) * inside)
    outline(sheet, drop, tones[0], h * .009)
    socket = np.array([(-.13, .115), (.13, .115), (.165, .155), (.165, .29), (.15, .325), (-.15, .325), (-.165, .29), (-.165, .155)]) * h + (cx, 0)
    shaded(sheet, sheet.mask(socket), .58 - 1.5 * (x - cx) / h + .16 * np.cos(v * 150), SOCKET, seed + 1, .04)
    outline(sheet, socket, SOCKET[0], h * .008)
    return sheet.picture(), (cx, h * .012)


def paper_star(lit=False, size=270, seed=411):
    """A star of folded paper with little windows; two of its points look up."""
    s = size
    sheet = Sheet(s * 1.08, s * 1.20)
    cx, cy = s * .54, s * .66
    x, y = sheet.grid()
    loop(sheet, cx, s * .060, s * .050, s * .018)
    turns = np.arange(16) * np.pi / 8 - np.pi / 2
    far = np.where(np.arange(16) % 2, .50, .29) * s
    points = np.stack([cx + np.cos(turns) * far, cy + np.sin(turns) * far], 1)
    sheet.line([(cx, s * .11), (cx, cy - s * .29)], hexa(GOLD['mid']), s * .014)
    turn = (np.arctan2(y - cy, x - cx) + np.pi / 2 + np.pi / 8) % (np.pi / 4)
    facet = np.where(turn < np.pi / 8, .12, -.10)
    d = np.hypot(x - cx, y - cy) / s
    tones = PAPER[1 if lit else 0]
    light = (.92 - .95 * d + facet) if lit else (.52 + facet - .4 * ((x - cx) + (y - cy)) / s)
    inside = sheet.mask(points)
    shaded(sheet, inside, light, tones, seed, .05)
    window = hexa('#fffdf0') if lit else hexa('#23264a')
    for k in range(8):
        a = k * np.pi / 4 + np.pi / 8 - np.pi / 2
        for reach, r in ((.15, .030), (.235, .036), (.325, .026)):
            px, py = cx + np.cos(a) * reach * s, cy + np.sin(a) * reach * s
            sheet.poly(np.array([(px, py - r * s), (px + r * s * .72, py), (px, py + r * s), (px - r * s * .72, py)]), window)
    ring = oval(cx, cy, s * .072, s * .072, 24)
    sheet.poly(ring, window)
    outline(sheet, points, tones[0] if not lit else '#a8641c', s * .010)
    return sheet.picture(), (cx, s * .012)


def moon(lit=False, width=280, seed=421):
    """A paper moon that lies like a boat; Bubu stands in its curve."""
    w = width
    sheet = Sheet(w * 1.08, w * .98)
    cx = w * .54
    x, y = sheet.grid()
    loop(sheet, cx, w * .055, w * .046, w * .017)
    a = np.linspace(np.radians(-16), np.radians(196), 60)
    outer = np.stack([cx + np.cos(a) * w * .48, w * .44 + np.sin(a) * w * .48], 1)
    b = np.linspace(np.radians(188), np.radians(-8), 60)
    inner = np.stack([cx + np.cos(b) * w * .455, w * .355 + np.sin(b) * w * .33], 1)
    shape = np.vstack([outer, inner])
    tips = (outer[0], outer[-1])
    for tip in tips:
        sheet.line([(cx, w * .10), tip + (0, w * .02)], hexa('#8a6a3a'), w * .013), sheet.line([(cx, w * .10), tip + (0, w * .02)], hexa('#ecd296'), w * .007)
    tones = PAPER[1 if lit else 0]
    d = np.hypot(x - cx, (y - w * .72)) / w
    light = (1.0 - 1.1 * d) if lit else (.60 - .7 * (y / w - .6) - .3 * (x - cx) / w)
    shaded(sheet, sheet.mask(shape), light, tones, seed, .06)
    window = hexa('#fffdf0') if lit else hexa('#23264a')
    for k in range(5):
        t = np.pi * (.5 + (k - 2) * .125)
        px, py, r = cx + np.cos(t) * w * .47 * .85, w * .42 + np.sin(t) * w * .45 * .87, w * (.040 - .006 * abs(k - 2))
        five = np.arange(10) * np.pi / 5 - np.pi / 2
        sheet.poly(np.stack([px + np.cos(five) * np.where(np.arange(10) % 2, .42, 1) * r, py + np.sin(five) * np.where(np.arange(10) % 2, .42, 1) * r], 1), window, False)
    outline(sheet, shape, tones[0] if not lit else '#a8641c', w * .010)
    return sheet.picture(), (cx, w * .012)


def beacon(lit=False, width=230, seed=431):
    """A round paper lantern with ribs and golden caps: it throws Bubu up."""
    w = width
    sheet = Sheet(w * 1.10, w * 1.32)
    cx, cy = w * .55, w * .64
    x, y = sheet.grid()
    loop(sheet, cx, w * .070, w * .058, w * .021)
    u, v = (x - cx) / (w * .50), (y - cy) / (w * .44)
    far = np.hypot(u, v)
    ribs = .07 * np.cos(v * 26)
    tones = (('#1c1840', '#3a3068', '#64568e', '#9c8ab4', '#e0d0dc'), ('#b0481c', '#f08a2c', '#ffc45c', '#ffeeb4', '#ffffff'))[1 if lit else 0]
    light = (1.10 - .74 * far + ribs) if lit else (.46 - .22 * u - .24 * v + ribs * 1.3)
    ball = smooth(1.01, .99, far)
    shaded(sheet, ball, light, tones, seed, .05)
    five = np.arange(16) * np.pi / 8 - np.pi / 2
    reach = np.where(np.arange(16) % 2, .07, np.where(np.arange(16) % 4, .13, .23)) * w
    sheet.lay(hexa('#fffdf0') if lit else hexa('#e0b75e'), sheet.mask(np.stack([cx + np.cos(five) * reach, cy + np.sin(five) * reach], 1)) * .92)
    outline(sheet, oval(cx, cy, w * .50, w * .44), tones[0], w * .011)
    for y0, y1, half in ((.13, .23, .20), (1.045, 1.12, .17)):
        cap = np.array([(-half * .8, y0), (half * .8, y0), (half, y1), (-half, y1)]) * w + (cx, 0)
        shaded(sheet, sheet.mask(cap), .66 - 1.3 * (x - cx) / w, GOLD_TONES, seed + 2, .04)
        outline(sheet, cap, GOLD['dark'], w * .009)
    for k in range(-2, 3):
        sheet.line([(cx + k * w * .055, w * 1.12), (cx + k * w * .060, w * 1.28)], hexa('#8a5a1c'), w * .026), sheet.line([(cx + k * w * .055, w * 1.12), (cx + k * w * .060, w * 1.27)], hexa('#f0c763'), w * .014)
    return sheet.picture(), (cx, w * .014)


def glim(width=230, seed=441):
    """A step of light: a small cloud of stars. Anchored in the middle of its upper edge."""
    w = width
    sheet = Sheet(w * 1.10, w * .46)
    cx, cy = w * .55, w * .19
    x, y = sheet.grid()
    d = np.hypot((x - cx) / (w * .52), (y - cy) / (w * .15))
    soft = noise(*x.shape, 26, seed, 3, 3)
    sheet.lay(mix(hexa('#8fb4ff'), hexa('#fffbe0'), smooth(1.0, .15, d)[..., None]), smooth(1.0, .55, d + soft * .10) * .94)
    rng = np.random.default_rng(seed)
    for k in range(15):
        px, py, r = cx + rng.uniform(-.45, .45) * w, cy + rng.uniform(-.05, .19) * w, rng.uniform(.016, .042) * w
        four = np.arange(8) * np.pi / 4 - np.pi / 2
        sheet.poly(np.stack([px + np.cos(four) * np.where(np.arange(8) % 2, .3, 1.2) * r, py + np.sin(four) * np.where(np.arange(8) % 2, .3, 1.2) * r], 1), hexa(('#ffffff', '#ffe9a0', '#cfe2ff')[k % 3]), False)
    return sheet.picture(), (cx, w * .115)


def guide(size=210, seed=451):
    """The star that goes ahead."""
    s = size
    sheet = Sheet(s, s)
    c = s / 2
    x, y = sheet.grid()
    turns = np.arange(16) * np.pi / 8 - np.pi / 2
    far = np.where(np.arange(16) % 2, .11, np.where(np.arange(16) % 4, .25, .48)) * s
    points = np.stack([c + np.cos(turns) * far, c + np.sin(turns) * far], 1)
    d = np.hypot(x - c, y - c) / s
    turn = (np.arctan2(y - c, x - c) + np.pi / 2) % (np.pi / 4)
    shaded(sheet, sheet.mask(points), 1.12 - 1.5 * d + np.where(turn < np.pi / 8, .06, -.06), ('#86a8e8', '#d8e6ff', '#fff6d0', '#ffffff'), seed, .02)
    return sheet.picture()


def crate(width=230, seed=461):
    """A box of lamps: the first step."""
    w = width
    sheet = Sheet(w * 1.10, w * .92)
    cx = w * .55
    x, y = sheet.grid()
    wood = ('#1c1a2c', '#3c3650', '#645a76', '#94889e', '#c8bcc4')
    for k, tone in enumerate(('red', 'amber', 'green', 'blue', 'amber')):
        px = cx + (k - 2) * w * .185
        d = np.hypot((x - px) / (w * .085), (y - w * .15) / (w * .12))
        shaded(sheet, smooth(1.03, .96, d), .80 - .5 * d, GLASS[tone][1], seed + k, .04)
    for k in range(4):
        y0 = .20 + .17 * k
        board = rect(cx - w * .48, w * y0, cx + w * .48, w * (y0 + .155))
        shaded(sheet, sheet.mask(board), .62 - .4 * (x - cx) / w - .05 * k, wood, seed + 6 + k, .08)
        outline(sheet, board, wood[0], w * .007)
    for side in (-1, 1):
        post = rect(cx + side * w * .43 - w * .045, w * .17, cx + side * w * .43 + w * .045, w * .87)
        shaded(sheet, sheet.mask(post), .70 - .2 * side, wood, seed + 12, .08)
        outline(sheet, post, wood[0], w * .008)
    turns = np.arange(16) * np.pi / 8 - np.pi / 2
    reach = np.where(np.arange(16) % 2, .05, np.where(np.arange(16) % 4, .10, .17)) * w
    sheet.poly(np.stack([cx + np.cos(turns) * reach, w * .53 + np.sin(turns) * reach], 1), hexa('#e8c063'), False)
    return sheet.picture(), (cx, w * .19)


def books(width=230, seed=471):
    """Old books about the stars, one on another."""
    w = width
    sheet = Sheet(w * 1.10, w * .74)
    cx = w * .55
    x, y = sheet.grid()
    for k, (y0, y1, a, b, tones) in enumerate(((.50, .70, -.48, .47, GLASS['red'][0]), (.29, .50, -.42, .49, GLASS['blue'][0]), (.10, .29, -.46, .40, GLASS['green'][0]))):
        pages = rect(cx + a * w + w * .03, w * (y0 + .025), cx + b * w - w * .012, w * (y1 - .025))
        shaded(sheet, sheet.mask(pages), .72 + .14 * np.cos(y * 2.2), ('#8a7450', '#c8b48a', '#efe2c0', '#fffaf0'), seed + k, .03)
        for edge in (y0, y1 - .028):
            cover = rect(cx + a * w, w * edge, cx + b * w, w * (edge + .028))
            shaded(sheet, sheet.mask(cover), .74 - .4 * (x - cx) / w, tones, seed + 4 + k)
        spine = curve(np.array([(a + .05, y0), (a - .012, (y0 + y1) / 2), (a + .05, y1), (a + .09, y1), (a + .09, y0), (a + .05, y0)]) * w + (cx, 0), 40)
        shaded(sheet, sheet.mask(spine), .66, tones, seed + 8 + k)
        for t in (.25, .75):
            sheet.line([(cx + (a + .005) * w, w * (y0 + (y1 - y0) * t)), (cx + (a + .09) * w, w * (y0 + (y1 - y0) * t))], hexa('#e8c063'), w * .010)
    return sheet.picture(), (cx, w * .10)


def terrace(width=1300, height=1500, seed=481):
    """A terrace of stone under a sky full of stars."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    t = np.clip(y / height + noise(height, width, 300, seed, 2.5, 4) * .05, 0, 1)
    sky = mix(hexa('#070c24'), hexa('#152457'), smooth(0, .45, t)[..., None])
    sky = mix(sky, hexa('#4a4f8c'), smooth(.40, .74, t)[..., None])
    # The Milky Way.
    across = (y - height * (.62 - .52 * x / width)) / height
    mist = smooth(.17, 0, np.abs(across + noise(height, width, 200, seed + 1, 1, 4) * .06)) * (.55 + .45 * noise(height, width, 90, seed + 2, 1.5, 4))
    sheet.lay(np.clip(sky + np.clip(mist, 0, 1)[..., None] * hexa('#5a5fa8') * .85, 0, 1), np.ones_like(t))
    rng = np.random.default_rng(seed)
    for k in range(620):
        px, py = rng.uniform(0, width), rng.uniform(0, height * .66)
        near = abs(py - height * (.62 - .52 * px / width)) < height * .11
        r = rng.uniform(.7, 2.0) * (1.25 if near else 1)
        if k % 40 == 0:
            r = 4.2
            for a, b in (((-9, 0), (9, 0)), ((0, -9), (0, 9))):
                sheet.line(np.array([a, b]) * 1.6 + (px, py), hexa('#dfe8ff'), 1.6)
        sheet.poly(oval(px, py, r, r, 10), hexa(('#ffffff', '#ffeec4', '#cfdcff')[k % 3]))
    for k, (base, near, far) in enumerate(((.66, '#232a5c', '#3c447c'), (.72, '#1a2048', '#2c3466'))):
        line = height * (base - .022 * np.sin(x[0] / width * (5 + k * 3) + k * 2 + 1))
        sheet.lay(mix(hexa(far), hexa(near), smooth(0, height * .12, y - line)[..., None]), smooth(line - 2, line + 2, y))
    # Pillars, arch and balustrade.
    stone = ('#141a38', '#2a3258', '#48527e', '#7480a8', '#b0bad4')
    arch = np.vstack([[(0, 0), (width, 0), (width, height * .30)], np.stack([width * .5 + np.cos(np.linspace(0, -np.pi, 60)) * width * .44, height * .30 + np.sin(np.linspace(0, -np.pi, 60)) * height * .22], 1), [(0, height * .30)]])
    shaded(sheet, sheet.mask(arch), .34 + .10 * y / height, stone, seed + 3, .06)
    rim = np.stack([width * .5 + np.cos(np.linspace(0, -np.pi, 60)) * width * .44, height * .30 + np.sin(np.linspace(0, -np.pi, 60)) * height * .22], 1)
    sheet.line(rim, hexa(stone[0]), 26), sheet.line(rim, hexa(stone[2]), 15), sheet.line(rim - (0, 3), hexa(stone[4]), 4)
    for side in (.035, .965):
        pillar = box(width * (side - .040), height * .29, width * (side + .040), height * .93)
        shaded(sheet, sheet.mask(pillar), .52 + .10 * np.cos((x - width * side) / 6.5) - 3.2 * np.abs(x / width - side + .012), stone, seed + 4, .05)
        for py, half in ((.285, .056), (.90, .056)):
            shaded(sheet, sheet.mask(box(width * (side - half), height * py, width * (side + half), height * (py + .024))), .64, stone, seed + 5)
    for k in range(15):
        px = width * (.10 + .8 * k / 14)
        shape = np.array([(-.012, .775), (.012, .775), (.009, .80), (.020, .845), (.017, .875), (.009, .892), (.013, .905), (-.013, .905), (-.009, .892), (-.017, .875), (-.020, .845), (-.009, .80)]) * (width, height) + (px, 0)
        shaded(sheet, sheet.mask(shape), .56 - 10 * (x - px) / width, stone, seed + 8, .04)
    for y0, y1, lit in ((.755, .778, .70), (.902, .93, .50)):
        shaded(sheet, sheet.mask(box(width * .06, height * y0, width * .94, height * y1)), lit, stone, seed + 9)
    shaded(sheet, smooth(height * .928, height * .930, y), .40 - .8 * (y / height - .93), stone, seed + 10)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.3)
    glow(picture, width * .5, height * .66, width * .5, hexa('#6f7ae0'), .30)
    return np.clip(picture, 0, 1)


def mosaic(width=1024, height=300, seed=495):
    """The floor of the terrace: dark tiles with golden stars; it repeats sideways."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    soft = noise(height, width // 2, 60, seed, 5, 3)
    soft = np.hstack([soft, soft[:, ::-1]])
    rows = np.array([0, 30, 96, 180, 330])
    row = np.searchsorted(rows, y, 'right') - 1
    v = (y - rows[row]) / (rows[1:] - rows[:-1])[np.clip(row, 0, 3)]
    u = ((x + (row % 2) * 64) % 128) / 128
    joint = smooth(0, .04, np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v) * .6))
    shaded(sheet, np.ones_like(x), (np.where(row == 0, .74, .50) + soft * .12) * (.55 + .45 * joint) - .22 * y / height, NIGHT, seed, 0, .02)
    for r in (1, 2, 3):
        for k in range(8):
            cx, cy = k * 128 + (0 if r % 2 else 64), (rows[r] + min(rows[r + 1], 300)) / 2
            size = (rows[r + 1] - rows[r]) * .34
            turns = np.arange(16) * np.pi / 8 - np.pi / 2
            reach = np.where(np.arange(16) % 2, .22, np.where(np.arange(16) % 4, .5, 1)) * size
            for move in (0, width):
                sheet.poly(np.stack([cx + move + np.cos(turns) * reach * 1.5, cy + np.sin(turns) * reach * .8], 1), hexa('#b48a45'), False)
    return sheet.picture()[..., :3]


# ---- things of the story ------------------------------------------------------------------------

def sky_star(size=170, seed=501):
    """The star seen in the East: over dark hills."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    disc = smooth(1.01, .98, np.hypot(x - w * .5, y - w * .5) / (w * .47))
    sheet.lay(mix(hexa('#0c1640'), hexa('#5a6cb0'), smooth(.1, .9, y / w)[..., None]), disc)
    rng = np.random.default_rng(seed)
    for _ in range(16):
        a, r = rng.uniform(np.pi, 2 * np.pi), rng.uniform(.18, .42) * w
        sheet.poly(oval(w * .5 + np.cos(a) * r, w * .5 + np.sin(a) * r, 1.6, 1.6, 8), hexa('#ffffff'))
    for base, tone in ((.72, '#26305c'), (.80, '#161c3c')):
        line = w * (base - .05 * np.sin(x[0] / w * 6 + base * 20))
        sheet.lay(hexa(tone), disc * smooth(line - 1, line + 1, y))
    picture = guide(int(w * .84), seed)
    big = cv2.resize(picture, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    top, left = int(w * .02 * 2), int(w * .08 * 2)
    sheet.lay(big[..., :3], big[..., 3], np.s_[top:top + big.shape[0], left:left + big.shape[1]])
    ring = oval(w * .5, w * .5, w * .47, w * .47)
    sheet.line(np.vstack([ring, ring[:1]]), hexa('#8a5a1c'), w * .035), sheet.line(np.vstack([ring, ring[:1]]), hexa('#f0c763'), w * .018)
    return sheet.picture()


def jerusalem(size=180, seed=511):
    """A great city with walls and towers."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    clay = ('#4a3022', '#80573a', '#b58658', '#dcb583', '#f5dcae')

    def block(x0, y0, x1, y1, lit, k):
        a = rect(w * x0, w * y0, w * x1, w * y1)
        shaded(sheet, sheet.mask(a), lit - .5 * (x / w - x0), clay, seed + k, .06)
        outline(sheet, a, clay[0], w * .008)
    block(.36, .16, .64, .52, .80, 1), block(.32, .13, .68, .19, .92, 2)
    for k in range(4):
        block(.385 + .062 * k, .24, .410 + .062 * k, .50, .95, 3)
    gate = np.array([(.46, .50), (.46, .34), (.50, .30), (.54, .34), (.54, .50)]) * w
    sheet.poly(gate, hexa('#e8b04a'))
    block(.10, .40, .30, .70, .66, 4), block(.70, .38, .90, .70, .60, 5), block(.26, .48, .74, .72, .72, 6)
    for px in (.17, .24, .76, .83, .35, .65):
        sheet.poly(oval(w * px, w * .55, w * .018, w * .026, 14), hexa('#ffd57e'))
    block(.05, .66, .95, .88, .60, 7)
    for k in range(9):
        block(.05 + .105 * k, .61, .11 + .105 * k, .67, .72, 8)
    door = np.vstack([oval(w * .5, w * .77, w * .075, w * .075, 24, np.pi, 2 * np.pi), [(w * .575, w * .88), (w * .425, w * .88)]])
    sheet.poly(door, hexa('#3a2114')), sheet.line(door, hexa('#f5dcae'), w * .012)
    return sheet.picture()


def writing(size=170, seed=521):
    """The book of the prophet: an open scroll on its two rods."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    paper = ('#8a6332', '#cfa765', '#f0d9a2', '#fdf2d0')
    for side in (-1, 1):
        page = curve(np.array([(0, .24), (side * .20, .20), (side * .37, .25), (side * .36, .50), (side * .37, .78), (side * .20, .74), (0, .78), (0, .24)]) * w + (w * .5, 0), 70)
        shaded(sheet, sheet.mask(page), .86 - .7 * np.abs(x / w - .5 - side * .2), paper, seed, .05)
        for k in range(6):
            t = np.linspace(.06, .31, 20)
            sheet.line(np.stack([(.5 + side * t) * w, (.31 + .070 * k - .02 * np.sin(t * 9)) * w], 1), hexa('#7c4a24'), w * .014)
        rod = rect(w * (.5 + side * .40 - .040), w * .13, w * (.5 + side * .40 + .040), w * .88)
        shaded(sheet, sheet.mask(rod), .80 - 7 * np.abs(x / w - .5 - side * .40), ('#3a1c0c', '#7a4320', '#b5753c', '#e6b277'), seed + 1)
        for py in (.10, .91):
            d = np.hypot(x / w - .5 - side * .40, y / w - py) / .045
            shaded(sheet, smooth(1.04, .96, d), .7 - .3 * (x / w - .5 - side * .40) / .045, GOLD_TONES, seed + 2)
    return sheet.picture()
