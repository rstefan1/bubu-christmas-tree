"""The scenes seen in the story globes. The holy figures follow the icons: calm, dressed as there, with haloes.

  python story.py annunciation journey ...
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

import bells
import gifts
import lamps
import pack
from brush import Sheet, curve, glow, hexa, mix, noise, oval, put, smooth
from ornaments import shaded

SIZE = 720
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
WINE = ('#22070f', '#4c1020', '#7b2234', '#a84a52', '#d08a80')
SKY = ('#0e2240', '#1f4470', '#3f72a3', '#7daccb', '#c5dfe6')
WHITE = ('#6d7f92', '#a3b4c0', '#d5dde0', '#f6f4ea', '#ffffff')
OCHRE = ('#5a2f0c', '#94591c', '#c98c38', '#ebbf6c', '#fbe6ae')
SKIN = ('#7a4526', '#a96b40', '#d49c6b', '#efc598', '#fbe3c0')
HAIR = ('#23120a', '#432413', '#6b3e21', '#94613a')
CLAY = ('#4a3022', '#80573a', '#b58658', '#dcb583', '#f5dcae')


class Figure:
    """A standing figure `tall` pixels high, whose feet are at x, y; it is drawn in eighths of its height."""

    def __init__(self, sheet, x, y, tall, way=1):
        self.sheet, self.x, self.y, self.u, self.way = sheet, x, y, tall / 8, way

    def at(self, points):
        points = np.atleast_2d(np.asarray(points, np.float64))
        return np.stack([self.x + points[:, 0] * self.u * self.way, self.y + points[:, 1] * self.u], 1)

    def cloth(self, points, tones, folds=5, seed=1, lean=0.0, light=.5, edge=None, count=120):
        """A piece of clothing: folds run down it, light comes from the side the figure looks at."""
        shape = curve(self.at(np.vstack([points, points[:1]])), count)
        sheet = self.sheet
        gx, gy = sheet.grid()
        u, v = (gx - self.x) / self.u * self.way, (gy - self.y) / self.u
        low, high = np.min(points, 0), np.max(points, 0)
        across = (u - low[0] - lean * (v - low[1])) / (high[0] - low[0])
        h, w = u.shape
        wave = noise(w, h, 150, seed, 5, 1).T * .035 + noise(h, w, 420, seed + 1, 1, 1) * .05
        fall = smooth(low[1], high[1], v)
        fold = np.cos((across + wave) * np.pi * 2 * folds) * (.05 + .13 * fall) + np.cos((across - wave) * np.pi * 2 * folds * 1.9 + 1) * .04
        shaded(sheet, sheet.mask(shape), light + .20 * across + fold - .08 * fall, tones, seed, .035, .022)
        # A few folds drawn with the brush, from the shoulder to the hem.
        if folds > 2:
            rng = np.random.default_rng(seed)
            inside = sheet.mask(shape)
            lines = Sheet(sheet.width, sheet.height, sheet.fine)
            for k in range(folds * 2):
                place = low[0] + (high[0] - low[0]) * (k + rng.uniform(.2, .8)) / (folds * 2)
                begin = low[1] + (high[1] - low[1]) * rng.uniform(.10, .45)
                drift = lean * (high[1] - begin) + rng.uniform(-.10, .10)
                line = curve(self.at([(place, begin), (place + drift * .4 + rng.uniform(-.05, .05), (begin + high[1]) / 2), (place + drift, high[1])]), 30)
                lines.line(line, hexa(tones[0 if k % 2 else 3]), self.u * .012, self.u * .055)
            sheet.lay(lines.rgb, cv2.GaussianBlur(lines.alpha, (0, 0), 1.6) * inside * .42)
        sheet.line(np.vstack([shape, shape[:1]]), hexa(tones[0]), self.u * .030)
        if edge:
            sheet.line(curve(self.at(edge), 60), hexa('#e8b952'), self.u * .055)

    def oval(self, x, y, rx, ry, tones, light=.7, slope=.3):
        sheet = self.sheet
        gx, gy = sheet.grid()
        px, py = self.at([(x, y)])[0]
        u, v = (gx - px) / (rx * self.u), (gy - py) / (ry * self.u)
        shaded(sheet, smooth(1.03, .97, np.hypot(u, v)), light + slope * (u * self.way * .7 - v * .5) * .6, tones, 3, .02, .015)

    def halo(self, x, y, r=.78):
        sheet = self.sheet
        gx, gy = sheet.grid()
        px, py = self.at([(x, y)])[0]
        d = np.hypot(gx - px, gy - py) / (r * self.u)
        turn = np.arctan2(gy - py, gx - px)
        shaded(sheet, smooth(1.01, .99, d), .78 - .16 * d + .06 * np.cos(turn * 36) * smooth(.5, .9, d), OCHRE, 4, .03)
        sheet.lay(hexa('#8a4a14'), smooth(.035, .015, np.abs(d - .97)) * .9)
        sheet.lay(hexa('#fff0bd'), smooth(.025, .005, np.abs(d - .90)) * .8)

    def face(self, x, y, size=1.0, down=0.0, smile=.5, broad=1.0):
        """A calm face turned a little towards the way the figure looks; `down` lowers the eyes."""
        s, sheet, u = size, self.sheet, self.u
        self.oval(x, y, .315 * s * broad, .42 * s, SKIN, .70, .34)
        turn = .055 * s
        ink = hexa('#3b1c10')

        def line(points, start, end=None, color=ink):
            sheet.line(curve(self.at(np.array(points) * s + (x + turn, y)), 16), color, start * u, None if end is None else end * u)
        for side in (-1, 1):
            cx = side * .125
            line([(cx - .085, -.128), (cx, -.160), (cx + .085, -.128)], .017, .011)
            line([(cx - .075, -.035), (cx, -.075 + down * .03), (cx + .078, -.032)], .026, .016)
            px, py = self.at([(x + turn + (cx + .012) * s, y + (-.036 + .012 * down) * s)])[0]
            if down < .8:
                sheet.poly(oval(px, py, .030 * s * u, .030 * s * u, 16), ink)
                sheet.poly(oval(px + .010 * s * u, py - .011 * s * u, .009 * s * u, .009 * s * u, 10), hexa('#fff6e4'))
            line([(cx - .060, -.012), (cx, .006), (cx + .062, -.010)], .010, .008, hexa('#8a4c2c'))
            bx, by = self.at([(x + turn * .6 + side * .19 * s, y + .10 * s)])[0]
            gx, gy = sheet.grid()
            sheet.lay(hexa('#d9774f'), smooth(1, 0, np.hypot(gx - bx, gy - by) / (.10 * s * u)) * .32)
        line([(.018, -.11), (.036, .02), (.050, .085), (.012, .105)], .014, .014, hexa('#8f5232'))
        line([(-.062, .196), (0, .206 + .012 * smile), (.066, .192)], .024, .014, hexa('#9a3b30'))
        line([(-.030, .246), (.036, .244)], .010, .008, hexa('#a96b40'))

    def hand(self, x, y, angle, size=.30, blessing=False):
        """An open hand; `angle` is where the fingers point, in degrees (0 forward, 90 up)."""
        a = np.radians(angle)
        way, side = np.array([np.cos(a), -np.sin(a)]), np.array([np.sin(a), np.cos(a)])
        base = np.array([x, y])
        palm = [base + side * .10 * k * size / .30 + way * j * size for k, j in ((-1, 0), (-1.1, .42), (-.6, .56), (.6, .56), (1.1, .42), (1, 0))]
        self.sheet.poly(curve(self.at(np.vstack([palm, palm[:1]])), 40), hexa(SKIN[3]), False)
        for k, long in enumerate((.86, 1.0, .96, .80)):
            if blessing and k >= 2:
                long = .62
            foot = base + way * size * .42 + side * (-.082 + .055 * k) * size / .30
            tip = base + way * size * long + side * (-.100 + .066 * k) * size / .30
            self.sheet.line(self.at([foot, tip]), hexa('#8a5232'), .062 * self.u * size / .30, .050 * self.u * size / .30)
            self.sheet.line(self.at([foot, tip]), hexa(SKIN[3]), .046 * self.u * size / .30, .036 * self.u * size / .30)
        thumb = base + way * size * .52 + side * -.19 * size / .30
        self.sheet.line(self.at([base + way * size * .15 + side * -.07, thumb]), hexa(SKIN[2]), .055 * self.u * size / .30, .038 * self.u * size / .30)


def star_mark(figure, x, y, r=.085):
    for k in range(4):
        a = k * np.pi / 4
        way = np.array([np.cos(a), np.sin(a)]) * r
        figure.sheet.line(figure.at([np.array([x, y]) - way, np.array([x, y]) + way]), hexa('#f3cd6c'), figure.u * .024)


def maria(sheet, x, y, tall, way=-1, pose='open', bow=0.0, sits=False):
    """The Mother of God: blue dress, wine red veil with gold edges and the three stars."""
    f = Figure(sheet, x, y, tall, way)
    hx, hy = .10 + .16 * bow, -7.05 + .16 * bow
    f.halo(hx - .02, hy - .04, .80)
    if sits:
        f.cloth([(-.90, -4.7), (.62, -4.7), (1.25, -4.10), (1.90, -3.72), (2.02, -3.20), (1.84, -1.60), (1.98, -.96), (.90, -.88), (-.70, -.96), (-1.06, -2.4)], SKY, 5, 11, light=.42)
    else:
        f.cloth([(-.78, -4.6), (.62, -4.6), (.80, -2.4), (.98, -.10), (.30, .02), (-.50, .02), (-1.02, -.10), (-.92, -2.4)], SKY, 5, 11, light=.42)
    for side in () if sits else (.22, .62):
        sheet.poly(oval(*f.at([(side, .03)])[0], f.u * .20, f.u * .075, 24), hexa('#7a1f22'))
    f.cloth([(hx - .16, hy + .20), (hx + .14, hy + .20), (.34, -6.05), (-.30, -6.05)], SKIN, 1, 12, light=.45)
    veil = [(hx - .06, hy - .66), (hx + .28, hy - .52), (hx + .43, hy - .10), (hx + .42, hy + .36), (.78, -6.10), (1.02, -5.30), (1.12, -4.50), (.86, -4.05), (.55, -4.05),
            (.42, -3.20), (.30, -2.30), (.02, -1.35), (-.40, -.95), (-1.16, -.72), (-1.22, -2.40), (-1.24, -4.20), (-1.12, -5.50), (-.80, -6.20), (hx - .56, hy + .40), (hx - .56, hy - .16), (hx - .38, hy - .54)]
    if sits:
        veil[9:14] = [(.60, -3.90), (.50, -3.30), (.02, -2.60), (-.40, -1.90), (-1.16, -1.40)]
    f.cloth(veil, WINE, 4, 13, lean=.03, light=.40, count=200)
    f.cloth([(-.14, -6.34), (.36, -6.30), (.50, -5.95), (.20, -5.20), (.02, -5.70)], SKY, 2, 14, light=.5, count=60)
    sheet.line(curve(f.at([veil[7]] + veil[8:14]), 80), hexa('#e8b952'), f.u * .055)
    # Around the face: the blue cap, then the veil's gold edge.
    f.oval(hx + .02, hy - .02, .375, .50, SKY, .42, .2)
    f.face(hx + .03, hy + .02, .98, down=.9 if bow else .45)
    around = np.stack([hx + .02 + np.cos(np.linspace(2.45, 6.95, 40)) * .405, hy - .02 + np.sin(np.linspace(2.45, 6.95, 40)) * .535], 1)
    sheet.line(f.at(around), hexa('#e8b952'), f.u * .050)
    star_mark(f, hx - .02, hy - .585)
    star_mark(f, -.66, -5.86), star_mark(f, .80, -5.70)
    if pose == 'open':
        f.cloth([(.52, -4.55), (.92, -4.72), (1.18, -5.20), (1.06, -5.42), (.72, -5.10), (.44, -4.90)], SKY, 2, 16, light=.55, count=60)
        f.hand(1.08, -5.24, 78, .40)
        f.hand(-.02, -4.78, 28, .36)
    elif pose == 'holds':
        pass
    else:
        f.cloth([(-.30, -4.35), (.34, -4.55), (.40, -4.95), (.24, -5.10), (-.34, -4.80)], SKY, 2, 16, light=.5, count=60)
        f.hand(.26, -4.92, 62, .36)
        f.cloth([(.78, -4.40), (.46, -4.50), (.24, -4.72), (.34, -4.94), (.88, -4.80)], SKY, 2, 17, light=.6, count=60)
        f.hand(.36, -4.76, 132, .36)
    return f


def feathers(f, x, y, side, long, spread=(20, 100), seed=31):
    """A wing that grows from x, y; `side` is -1 behind the figure, 1 in front of it."""
    sheet = f.sheet
    gx, gy = sheet.grid()
    for row, (count, share, fat) in enumerate(((10, 1.0, .20), (9, .70, .19), (8, .42, .18))):
        for k in range(count):
            t = k / (count - 1)
            a = np.radians(spread[0] + (spread[1] - spread[0]) * t)
            reach = long * share * (1 - .30 * t)
            way = np.array([side * np.cos(a), np.sin(a)])
            foot = np.array([x, y]) + np.array([side * .28 * t, -.42 + .62 * t])
            flank = np.array([-way[1], way[0]]) * fat
            points = f.at([foot - flank * .4, foot + way * reach * .6 - flank, foot + way * reach, foot + way * reach * .6 + flank, foot + flank * .4, foot - flank * .4])
            shape = curve(points, 44)
            tones = (WHITE, ('#8a6a3a', '#c39a56', '#ecd096', '#fff3cf'), WHITE)[row]
            shaded(sheet, sheet.mask(shape), .52 + .22 * (1 - t) + .10 * row, tones, seed + k + row * 11, .05, .02)
            sheet.line(np.vstack([shape, shape[:1]]), hexa('#a88650'), f.u * .018)


def gavriil(sheet, x, y, tall, way=1, flying=False, mantle=OCHRE):
    """The Archangel Gabriel: white tunic, golden mantle, a ribbon in his hair, a staff, a blessing hand."""
    f = Figure(sheet, x, y, tall, way)
    hx, hy = .14, -7.05
    if flying:
        feathers(f, -.35, -5.75, -1, 4.6, (-48, 42)), feathers(f, .30, -5.80, 1, 3.9, (-66, 6), 71)
    else:
        feathers(f, -.40, -5.70, -1, 4.7, (28, 96)), feathers(f, .34, -5.90, 1, 2.6, (-74, -22), 71)
    f.halo(hx - .02, hy - .04, .80)
    if flying:
        hem = [(-.70, -4.8), (.58, -4.8), (.40, -2.8), (-.30, -1.2), (-1.30, -.10), (-1.75, -.02), (-2.05, -.42), (-1.55, -1.8), (-.98, -3.2)]
    else:
        hem = [(-.72, -4.8), (.58, -4.8), (.82, -2.6), (1.22, -.14), (.62, -.02), (-.18, -.10), (-1.04, -.02), (-1.10, -1.4), (-.92, -3.0)]
    if not flying:
        for side in (.10, .74):
            f.cloth([(side - .16, -.10), (side + .14, -.12), (side + .36, .06), (side + .10, .12), (side - .18, .08)], SKIN, 1, 30, light=.6, count=40)
    f.cloth(hem, WHITE, 6, 21, light=.44, count=160)
    f.cloth([(hx - .16, hy + .20), (hx + .14, hy + .20), (.36, -6.0), (-.32, -6.0)], SKIN, 1, 22, light=.5)
    f.cloth([(-.30, -6.30), (.34, -6.30), (.88, -5.95), (.98, -5.30), (.72, -4.55), (.62, -4.2), (-.74, -4.2), (-.94, -5.10), (-.92, -5.95)], WHITE, 3, 23, light=.5)
    sheet.line(curve(f.at([(-.26, -6.26), (.02, -5.98), (.32, -6.26)]), 24), hexa('#e8b952'), f.u * .09)
    drop = [(-.62, -6.22), (-.20, -6.22), (.30, -5.10), (.74, -4.30), (.70, -3.30), (.36, -2.50), (-.20, -2.0), (-.88, -1.7), (-1.16, -2.4), (-1.12, -4.0), (-1.02, -5.4)]
    if flying:
        drop = [(-.62, -6.22), (-.20, -6.22), (.30, -5.10), (.70, -4.30), (.44, -3.40), (-.20, -2.60), (-1.10, -1.55), (-1.90, -1.35), (-1.50, -2.6), (-1.16, -4.0), (-1.02, -5.4)]
    f.cloth(drop, mantle, 4, 24, lean=-.10, light=.42, count=160)
    # The left hand holds the staff.
    staff = f.at([(-.98, -7.7), (-.62, -.6)] if not flying else [(-1.35, -7.2), (.05, -1.7)])
    sheet.line(staff, hexa('#7a4a14'), f.u * .090), sheet.line(staff, hexa('#f0c763'), f.u * .050)
    sheet.poly(oval(*staff[0], f.u * .11, f.u * .11, 20), hexa('#f6d77e'))
    f.cloth([(-1.02, -5.6), (-.72, -5.5), (-.56, -4.7), (-.74, -4.42), (-1.06, -4.7)], WHITE, 2, 25, light=.5, count=50)
    f.hand(-.86, -4.64, 40, .30)
    # The right hand blesses.
    f.cloth([(.66, -5.95), (.98, -5.60), (1.30, -5.12), (1.66, -5.52), (1.86, -5.34), (1.52, -4.72), (1.10, -4.48), (.62, -4.95)], WHITE, 3, 26, light=.58, count=80)
    f.hand(1.72, -5.42, 62, .44, True)
    # Hair in soft locks, then the face and the ribbon.
    f.oval(hx - .02, hy - .06, .42, .50, HAIR, .55, .4)
    for k in range(9):
        a = np.pi * (.62 + .78 * k / 8)
        f.oval(hx + np.cos(a) * .36 - .02, hy + .02 + np.sin(a) * .42 * -1 * -1, .125, .125, HAIR, .60, .5)
    for px, py in ((-.36, .16), (-.38, .32), (-.30, .44), (.33, .16), (.32, .30)):
        f.oval(hx + px, hy + py, .11, .11, HAIR, .55, .5)
    f.face(hx + .05, hy + .05, .96, down=.2)
    f.oval(hx + .02, hy - .36, .30, .125, HAIR, .62, .4)
    band = np.stack([hx + .01 + np.cos(np.linspace(np.pi * 1.06, np.pi * 1.96, 24)) * .40, hy - .13 + np.sin(np.linspace(np.pi * 1.06, np.pi * 1.96, 24)) * .26], 1)
    sheet.line(f.at(band), hexa('#f3cd6c'), f.u * .055)
    return f


def scene():
    return Sheet(SIZE, SIZE)


def clay_block(sheet, x, y, w, h, deep, seed, lit=.62):
    """One flat-roofed house seen from a corner, standing on y."""
    gx, gy = sheet.grid()
    front = np.array([(x, y - h), (x + w, y - h), (x + w, y), (x, y)])
    side = np.array([(x + w, y - h), (x + w + deep, y - h - deep * .35), (x + w + deep, y - deep * .35), (x + w, y)])
    shaded(sheet, sheet.mask(front), lit - .25 * (gy - y + h) / h, CLAY, seed, .06)
    shaded(sheet, sheet.mask(side), lit - .34, CLAY, seed + 1, .06)
    top = np.array([(x - 4, y - h - 7), (x + w + 2, y - h - 7), (x + w + 2, y - h + 3), (x - 4, y - h + 3)])
    shaded(sheet, sheet.mask(top), lit + .22, CLAY, seed + 2, .04)
    rng = np.random.default_rng(seed)
    for k in range(max(1, int(w / 52))):
        wx, wy, s = x + w * (k + .5) / max(1, int(w / 52)) + rng.uniform(-6, 6), y - h * rng.uniform(.52, .68), w * .055 + 4
        shape = np.vstack([oval(wx, wy, s, s, 16, np.pi, 2 * np.pi), [(wx + s, wy + s * 1.4), (wx - s, wy + s * 1.4)]])
        shaded(sheet, sheet.mask(shape), .8, ('#6b3410', '#d8892e', '#ffd57e', '#fff2c2'), seed + 5, .04)


def night_sky(sheet, seed=1, dawn=.62):
    x, y = sheet.grid()
    t = np.clip(y / SIZE / dawn + noise(*x.shape, 160, seed, 3, 3) * .05, 0, 1)
    sky = mix(hexa('#0f1c44'), hexa('#3d4d86'), smooth(0, .55, t)[..., None])
    sky = mix(sky, hexa('#d79a86'), smooth(.55, 1, t)[..., None])
    sheet.lay(sky, np.ones_like(x))
    rng = np.random.default_rng(seed)
    for _ in range(70):
        r = rng.uniform(.8, 2.1)
        sheet.poly(oval(rng.uniform(0, SIZE), rng.uniform(0, SIZE * .42), r, r, 10), hexa('#fff3d2'))


def nazareth():
    sheet = scene()
    night_sky(sheet, 5)
    x, y = sheet.grid()
    for k, (base, high, near, far) in enumerate(((.60, .055, '#5a4a70', '#8a6a80'), (.70, .05, '#4a3b4c', '#7a5a58'))):
        line = SIZE * (base - high * np.sin(x[0] / SIZE * (5 + k * 2) + k * 2.2))
        sheet.lay(mix(hexa(far), hexa(near), smooth(0, 150, y - line)[..., None]), smooth(line - 1, line + 1, y))
    for bx, by, w, h, d, s in ((60, 520, 110, 74, 34, 1), (430, 505, 120, 84, 38, 2), (590, 530, 90, 66, 30, 3), (230, 540, 130, 92, 40, 4), (20, 610, 140, 96, 42, 5), (400, 600, 150, 104, 46, 6), (570, 640, 150, 100, 44, 7), (200, 660, 170, 112, 50, 8)):
        clay_block(sheet, bx, by, w, h, d, 40 + s * 3, .46 + .02 * s)
    gx, gy = sheet.grid()
    ground = 648 + 8 * np.sin(gx[0] / 60)
    sheet.lay(mix(hexa('#7a5a48'), hexa('#2c1d22'), smooth(640, 720, gy)[..., None]), smooth(ground - 2, ground + 2, gy))
    base = sheet.picture()[..., :3].copy()
    glow(base, 300, 210, 420, hexa('#ffd98a'), .75)
    # The angel comes down in light.
    air = scene()
    gavriil(air, 330, 470, 400, 1, True)
    picture = air.picture()
    base = base * (1 - picture[..., 3:]) + picture[..., :3] * picture[..., 3:]
    glow(base, 345, 130, 150, hexa('#ffe9b0'), .35)
    return base


def house_room(sheet, seed=9):
    """A simple room of clay with an arch, a small window and a lamp."""
    x, y = sheet.grid()
    shaded(sheet, np.ones_like(x), .56 + .20 * smooth(500, 60, np.hypot(x - 250, y - 210)) - .22 * smooth(.55, 1, y / SIZE), CLAY, seed, .06, .02)
    arch = np.vstack([oval(505, 300, 150, 170, 40, np.pi, 2 * np.pi), [(655, 610), (355, 610)]])
    shaded(sheet, sheet.mask(arch), .20 + .10 * smooth(300, 50, np.hypot(x - 505, y - 300)), CLAY, seed + 1, .05, .02)
    hole = np.vstack([oval(115, 190, 46, 52, 30, np.pi, 2 * np.pi), [(161, 262), (69, 262)]])
    sheet.lay(mix(hexa('#22386c'), hexa('#8a86b4'), smooth(130, 262, y)[..., None]), sheet.mask(hole))
    for px, py in ((92, 170), (128, 158), (112, 200), (142, 190)):
        sheet.poly(oval(px, py, 2, 2, 10), hexa('#fff3d2'))
    sheet.line(np.vstack([hole, hole[:1]]), hexa(CLAY[0]), 6)
    floor = np.array([(0, 600), (SIZE, 600), (SIZE, SIZE), (0, SIZE)])
    shaded(sheet, sheet.mask(floor), .40 - .3 * (y - 600) / 120, CLAY, seed + 2, .06)
    for k in range(9):
        sheet.line([(k * 90 - 20, 600), (k * 130 - 200, SIZE)], hexa('#5c3d28'), 2)


def lamp(base, x, y):
    glow(base, x, y - 8, 120, hexa('#ffb860'), .8)
    glow(base, x, y - 8, 22, hexa('#fff6d8'), 1.2)


def at_home():
    sheet = scene()
    house_room(sheet)
    x, y = sheet.grid()
    table = np.array([(470, 500), (640, 500), (640, 520), (470, 520)])
    maria(sheet, 330, 655, 520, 1, 'pray')
    shaded(sheet, sheet.mask(table), .5, ('#2c170c', '#5a3319', '#8a5630', '#b98354'), 60)
    for px in (486, 612):
        shaded(sheet, sheet.mask(np.array([(px, 520), (px + 14, 520), (px + 14, 640), (px, 640)])), .36, ('#2c170c', '#5a3319', '#8a5630', '#b98354'), 61)
    bowl = np.vstack([oval(556, 482, 34, 18, 24, 0, np.pi), [(522, 480), (590, 480)]])
    shaded(sheet, sheet.mask(bowl), .6 - .01 * (x - 556), ('#4a2410', '#8f4c22', '#c97c3e', '#eab078'), 62)
    base = sheet.picture()[..., :3].copy()
    lamp(base, 556, 470)
    return base


def greeting():
    sheet = scene()
    house_room(sheet)
    base = sheet.picture()[..., :3].copy()
    glow(base, 235, 260, 420, hexa('#ffdf96'), .75)
    people = scene()
    gavriil(people, 222, 662, 500, 1)
    maria(people, 540, 660, 480, -1, 'open', .25)
    picture = people.picture()
    base = base * (1 - picture[..., 3:]) + picture[..., :3] * picture[..., 3:]
    glow(base, 245, 215, 130, hexa('#ffedb8'), .22)
    return base


def answer():
    sheet = scene()
    house_room(sheet, 19)
    base = sheet.picture()[..., :3].copy()
    ray = np.zeros((SIZE, SIZE), np.float32)
    cv2.fillPoly(ray, [np.array([(150, 0), (330, 0), (620, 720), (130, 720)])], 1)
    base = 1 - (1 - base) * (1 - cv2.GaussianBlur(ray, (0, 0), 26)[..., None] * hexa('#ffdc92') * .42)
    glow(base, 250, 10, 420, hexa('#fff0c0'), .9)
    people = scene()
    maria(people, 385, 905, 860, -1, 'pray', 1.0)
    picture = people.picture()
    return base * (1 - picture[..., 3:]) + picture[..., :3] * picture[..., 3:]


# ---- the way to Bethlehem ------------------------------------------------------------------------

GREY = ('#4d4740', '#827a70', '#b9b1a4', '#e6e0d4')
BROWN = ('#2e1a10', '#5a3620', '#8b5a36', '#b98a5c', '#e0bd90')
OLIVE = ('#2a2c18', '#50552c', '#7f8648', '#b0b578', '#dcdfae')
RUST = ('#3f1a0e', '#7a3518', '#ab5a2c', '#d58e58', '#f3c698')
SLATE = ('#1e2a38', '#3c5064', '#667f94', '#9db2bf', '#d4dfe2')


def man(sheet, x, y, tall, way=1, robe=SLATE, mantle=BROWN, hair=HAIR, beard=True, hood=False, staff=False, reads=False, seed=200, holy=False, raised=False):
    """A man of that time in a long robe; `holy` gives him a halo."""
    f = Figure(sheet, x, y, tall, way)
    hx, hy = .10, -7.0
    if holy:
        f.halo(hx - .02, hy - .04, .80)
    f.cloth([(-.66, -4.8), (.58, -4.8), (.74, -2.4), (.92, -.10), (.24, .02), (-.50, .02), (-.94, -.10), (-.84, -2.6)], robe, 5, seed, light=.46)
    for side in (.18, .60):
        f.cloth([(side - .20, -.08), (side + .12, -.10), (side + .34, .06), (side + .08, .12), (side - .20, .08)], BROWN, 1, seed + 1, light=.5, count=40)
    f.cloth([(hx - .16, hy + .20), (hx + .14, hy + .20), (.34, -5.95), (-.30, -5.95)], SKIN, 1, seed + 2, light=.45)
    f.cloth([(-.30, -6.20), (.32, -6.20), (.84, -5.85), (.92, -5.20), (.70, -4.50), (.60, -4.1), (-.74, -4.1), (-.92, -5.10), (-.88, -5.85)], robe, 3, seed + 3, light=.52)
    f.cloth([(-.66, -6.14), (-.16, -6.18), (.36, -5.10), (.70, -4.20), (.62, -3.10), (.30, -2.30), (-.30, -1.70), (-1.00, -1.40), (-1.16, -2.4), (-1.10, -4.0), (-1.00, -5.4)], mantle, 4, seed + 4, lean=-.08, light=.46, count=150)
    if staff:
        pole = f.at([(1.30, -6.9), (1.06, .10)])
        sheet.line(pole, hexa('#3a2010'), f.u * .11), sheet.line(pole, hexa('#9a6a3c'), f.u * .070)
        f.cloth([(.58, -5.80), (.92, -5.60), (1.26, -4.92), (1.14, -4.50), (.74, -4.66), (.46, -5.10)], robe, 2, seed + 5, light=.6, count=60)
        f.hand(1.02, -4.74, 30, .30)
    elif raised:
        f.cloth([(.56, -5.86), (.90, -5.70), (1.30, -5.40), (1.78, -5.86), (1.98, -5.66), (1.50, -4.92), (1.06, -4.74), (.52, -5.05)], robe, 3, seed + 5, light=.6, count=70)
        f.hand(1.84, -5.78, 52, .36)
    elif reads:
        for side in (-1, 1):
            f.cloth([(side * .60, -5.80), (side * .92, -5.60), (side * .86 + .3, -4.80), (side * .50 + .3, -4.60), (side * .40, -5.10)], robe, 2, seed + 5, light=.6, count=50)
        page = f.at([(-.50, -5.55), (1.16, -5.55), (1.12, -4.30), (-.46, -4.30)])
        gx, _ = sheet.grid()
        shaded(sheet, sheet.mask(page), .80 - .10 * np.cos((gx - x) / f.u * 5), ('#8a6332', '#cfa765', '#f0d9a2', '#fdf2d0'), seed + 6, .04)
        for k in range(5):
            sheet.line(f.at([(-.28, -5.30 + .19 * k), (.94, -5.30 + .19 * k)]), hexa('#7c4a24'), f.u * .035)
        for py in (-5.58, -4.28):
            sheet.line(f.at([(-.62, py), (1.28, py)]), hexa('#c99a58'), f.u * .16)
        f.hand(-.52, -4.90, 60, .28), f.hand(1.10, -4.90, 100, .28)
    else:
        f.cloth([(.50, -5.70), (.86, -5.50), (.96, -4.80), (.70, -4.44), (.20, -4.50), (.26, -4.86)], robe, 2, seed + 5, light=.58, count=60)
        f.hand(.30, -4.68, 150, .30)
    if hood:
        f.cloth([(hx - .10, hy - .62), (hx + .30, hy - .46), (hx + .42, hy + .02), (hx + .40, hy + .50), (.60, -6.00), (-.80, -5.92), (hx - .50, hy + .40), (hx - .50, hy - .20)], mantle, 2, seed + 7, light=.52, count=90)
    else:
        f.oval(hx - .02, hy - .08, .40, .47, hair, .55, .4)
        for px, py in ((-.34, .10), (-.36, .26), (.31, .10)):
            f.oval(hx + px, hy + py, .12, .14, hair, .55, .5)
    if beard:
        f.oval(hx + .05, hy + .34, .30, .30, hair, .55, .4)
    f.face(hx + .05, hy + .03, .92, down=.3)
    if beard:
        f.cloth([(hx - .24, hy + .16), (hx - .10, hy + .20), (hx + .10, hy + .155), (hx + .28, hy + .20), (hx + .34, hy + .16), (hx + .30, hy + .48), (hx + .08, hy + .74), (hx - .16, hy + .50)], hair, 3, seed + 8, light=.60, count=60)
        sheet.line(curve(f.at([(hx + .02, hy + .25), (hx + .10, hy + .262), (hx + .18, hy + .25)]), 10), hexa('#9a3b30'), f.u * .026)
    if not hood:
        f.oval(hx + .02, hy - .36, .31, .13, hair, .62, .4)
    return f


def iosif(sheet, x, y, tall, way=1, **more):
    """The righteous Joseph, as in the icons: no longer young, in blue and ochre."""
    return man(sheet, x, y, tall, way, SLATE, OCHRE, GREY, holy=True, seed=240, **more)


def people(base, draw):
    """Lays the figures that `draw` paints over a finished background."""
    sheet = scene()
    draw(sheet)
    picture = sheet.picture()
    return base * (1 - picture[..., 3:]) + picture[..., :3] * picture[..., 3:]


def hills(sheet, seed, rows, day=False):
    """Bare hills one behind another: (height of the line, how wavy, colour near, colour far)."""
    x, y = sheet.grid()
    for k, (base, high, near, far) in enumerate(rows):
        line = SIZE * (base - high * np.sin(x[0] / SIZE * (4 + k * 1.7) + seed + k * 2.2) - high * .3 * np.sin(x[0] / SIZE * 13 + k))
        light = noise(*x.shape, 60, seed + k, 3, 3)[..., None] * .05
        sheet.lay(np.clip(mix(hexa(far), hexa(near), smooth(0, 170, y - line)[..., None]) + light, 0, 1), smooth(line - 1, line + 1, y))


def evening_sky(sheet, top, middle, low, seed=3, stars=0):
    x, y = sheet.grid()
    t = np.clip(y / SIZE / .7 + noise(*x.shape, 160, seed, 3.5, 4) * .07, 0, 1)
    sky = mix(hexa(top), hexa(middle), smooth(0, .55, t)[..., None])
    sheet.lay(mix(sky, hexa(low), smooth(.5, 1, t)[..., None]), np.ones_like(x))
    rng = np.random.default_rng(seed)
    for _ in range(stars):
        r = rng.uniform(.8, 2.2)
        sheet.poly(oval(rng.uniform(0, SIZE), rng.uniform(0, SIZE * .45), r, r, 10), hexa('#fff3d2'))


def road(sheet, points, start, end, seed=5):
    """A way that grows narrower as it goes away."""
    line = curve(np.array(points, np.float64), 60)
    half = np.linspace(start, end, 60)[:, None] / 2 * (1, 0)
    shape = np.vstack([line - half, (line + half)[::-1]])
    x, y = sheet.grid()
    shaded(sheet, sheet.mask(shape), .60 + .25 * (y / SIZE - .7), ('#6a4a30', '#a67c52', '#d3aa78', '#f0d3a4'), seed, .10)


def town(sheet, x, y, scale=1.0, lit=.52, seed=60):
    rng = np.random.default_rng(seed)
    for row in range(3):
        for k in range(5 - row):
            w, h = rng.uniform(62, 92) * scale, rng.uniform(52, 76) * scale
            clay_block(sheet, x + (k - (5 - row) / 2) * 86 * scale + rng.uniform(-8, 8), y - (2 - row) * -26 * scale - (2 - row) * 0 - row * 42 * scale + 40 * scale * 0, w, h, 24 * scale, seed + row * 9 + k, lit + .03 * row)


def command():
    """The emperor's command is read in the square."""
    sheet = scene()
    evening_sky(sheet, '#4f86b8', '#a9cbd8', '#f2dcb0', 4)
    hills(sheet, 2, ((.52, .04, '#b59a78', '#cdb796'),))
    for bx, by, w, h, d, s in ((-20, 500, 190, 210, 46, 1), (150, 470, 130, 130, 40, 2), (450, 480, 150, 160, 40, 3), (590, 520, 170, 230, 40, 4)):
        clay_block(sheet, bx, by, w, h, d, 40 + s * 3, .70)
    x, y = sheet.grid()
    shaded(sheet, smooth(488, 494, y), .62 - .22 * (y - 490) / 230, ('#6a4a30', '#a67c52', '#d3aa78', '#f0d3a4'), 7, .08)
    for k in range(3):
        a = np.array([(250 - 26 * k, 520 + 24 * k), (470 + 26 * k, 520 + 24 * k), (470 + 26 * k, 546 + 24 * k), (250 - 26 * k, 546 + 24 * k)])
        shaded(sheet, sheet.mask(a), .74 - .08 * k - .9 * (y - 530 - 24 * k) / 100, CLAY, 80 + k)
    base = sheet.picture()[..., :3].copy()
    glow(base, 560, 60, 420, hexa('#fff0c0'), .55)

    def draw(s):
        man(s, 360, 534, 330, 1, WHITE, ('#3f0d14', '#7c1a24', '#b23a3c', '#dd7a68'), beard=False, reads=True, seed=300)
        man(s, 118, 690, 390, 1, OLIVE, RUST, seed=310)
        man(s, 612, 690, 385, -1, SLATE, OLIVE, GREY, seed=330)
        man(s, 226, 716, 350, 1, RUST, SLATE, hood=True, beard=False, seed=320)
        man(s, 508, 716, 350, -1, OCHRE, BROWN, hood=True, beard=False, seed=340)
    return people(base, draw)


def everybody_leaves():
    """Everybody goes to his own city."""
    sheet = scene()
    evening_sky(sheet, '#5b8fbc', '#b5cfd6', '#f6d9a4', 6)
    hills(sheet, 1, ((.50, .05, '#a98f8a', '#c9b2a4'), (.60, .05, '#a88a60', '#cdb084'), (.72, .04, '#8d7a48', '#b9a468')))
    town(sheet, 585, 372, .62, .66, 63), town(sheet, 120, 402, .50, .66, 64)
    road(sheet, [(330, 730), (420, 640), (300, 560), (430, 480), (560, 420)], 330, 22)
    road(sheet, [(290, 566), (200, 500), (130, 440)], 60, 16, 6)
    base = sheet.picture()[..., :3].copy()
    glow(base, 380, 250, 420, hexa('#ffe9b0'), .45)

    def draw(s):
        man(s, 520, 452, 74, 1, OLIVE, RUST, staff=True, seed=350), man(s, 548, 448, 66, 1, RUST, SLATE, hood=True, beard=False, seed=351)
        man(s, 178, 494, 86, -1, SLATE, BROWN, staff=True, seed=352)
        man(s, 372, 560, 170, 1, RUST, OLIVE, GREY, staff=True, seed=353), man(s, 318, 572, 150, 1, SLATE, WINE, hood=True, beard=False, seed=354)
        man(s, 460, 704, 330, 1, OLIVE, BROWN, staff=True, seed=355), man(s, 330, 712, 300, 1, OCHRE, RUST, hood=True, beard=False, seed=356), man(s, 226, 712, 200, 1, SLATE, OLIVE, beard=False, seed=357)
    return people(base, draw)


def on_the_way():
    """Joseph and Mary on the way."""
    sheet = scene()
    evening_sky(sheet, '#2f4a86', '#8f86ad', '#f0a878', 8, 26)
    hills(sheet, 3, ((.56, .05, '#5d5480', '#93789a'), (.66, .05, '#5b4a5c', '#8f6e6c'), (.80, .03, '#4a3a34', '#8a684c')))
    road(sheet, [(360, 740), (380, 660), (520, 600), (470, 540), (600, 476)], 640, 20)
    base = sheet.picture()[..., :3].copy()
    glow(base, 600, 420, 420, hexa('#ffb878'), .60)

    def draw(s):
        maria(s, 262, 664, 470, 1, 'pray')
        iosif(s, 470, 672, 500, 1, staff=True)
        f = Figure(s, 470, 672, 500, 1)
        bag = curve(f.at([(-1.02, -5.0), (-.62, -5.1), (-.42, -4.5), (-.52, -3.8), (-1.0, -3.6), (-1.38, -4.0), (-1.36, -4.7), (-1.02, -5.0)]), 60)
        gx, gy = s.grid()
        shaded(s, s.mask(bag), .66 - .5 * (gy - 420) / 100, ('#3a2a18', '#7d5c34', '#b8935a', '#e6c88e'), 77, .08)
        s.line(np.vstack([bag, bag[:1]]), hexa('#3a2412'), 2.4)
        s.line(curve(f.at([(-.90, -5.0), (-.40, -5.8), (.20, -6.1)]), 16), hexa('#3a2412'), 5)
    return people(base, draw)


def bethlehem():
    """The city of David on its hill, in the evening."""
    sheet = scene()
    night_sky(sheet, 9, .80)
    hills(sheet, 5, ((.62, .04, '#40406c', '#665c88'),))
    x, y = sheet.grid()
    mound = 430 + 190 * ((x[0] - 400) / 420) ** 2
    shaded(sheet, smooth(mound - 2, mound + 2, y), .52 - .34 * (y - 430) / 290, ('#1c1a30', '#3c3450', '#6c5868', '#a38474'), 11, .10)
    town(sheet, 395, 450, 1.12, .50, 66)
    road(sheet, [(300, 740), (340, 650), (470, 590), (400, 520), (410, 470)], 210, 30, 12)
    base = sheet.picture()[..., :3].copy()
    glow(base, 400, 400, 330, hexa('#ffc878'), .55)
    return people(base, lambda s: (iosif(s, 322, 694, 150, 1, staff=True), maria(s, 262, 692, 142, 1, 'pray')))


# ---- no room ----------------------------------------------------------------------------------------

def stone_wall(sheet, area, seed, light=.5):
    """Large hewn stones."""
    x, y = sheet.grid()
    low, high = area.min(0), area.max(0)
    inside = sheet.mask(area)
    size = 46
    row = np.floor((y - low[1]) / size)
    u, v = ((x - low[0] + (row % 2) * 40) % 84) / 84, ((y - low[1]) % size) / size
    joint = smooth(0, .07, np.minimum(np.minimum(u, 1 - u) * 1.8, np.minimum(v, 1 - v)))
    tint = np.sin(row * 5.3 + np.floor((x - low[0] + (row % 2) * 40) / 84) * 2.9) * .07
    shaded(sheet, inside, (light + tint) * (.55 + .45 * joint) - .12 * (y - low[1]) / (high[1] - low[1]), CLAY, seed, .07, .03)


def at_the_gate():
    sheet = scene()
    night_sky(sheet, 13, .95)
    town(sheet, 380, 300, .92, .44, 71)
    stone_wall(sheet, np.array([(0, 260), (SIZE, 260), (SIZE, 640), (0, 640)]), 21, .48)
    for side in (120, 520):
        tower = np.array([(side - 8, 150)] + [(side - 8 + 96 * k / 8, 150 if k % 2 else 126) for k in range(9)] + [(side + 88, 650), (side - 8, 650)])
        stone_wall(sheet, tower, 22 + side, .60)
    x, y = sheet.grid()
    arch = np.vstack([oval(364, 400, 118, 130, 40, np.pi, 2 * np.pi), [(482, 642), (246, 642)]])
    shaded(sheet, sheet.mask(arch), .92 - .0030 * np.hypot(x - 364, y - 560), ('#2a1c30', '#7d4a30', '#e09a48', '#ffdc92'), 24, .05)
    sheet.line(arch[:40], hexa('#4a3020'), 9)
    shaded(sheet, smooth(634, 640, y), .46 - .3 * (y - 640) / 80 + .3 * smooth(200, 0, np.abs(x - 364)), CLAY, 25, .08)
    base = sheet.picture()[..., :3].copy()
    glow(base, 364, 560, 300, hexa('#ffb860'), .5)
    return people(base, lambda s: (maria(s, 268, 694, 390, 1, 'pray'), iosif(s, 428, 700, 420, 1, staff=True)))


def the_time():
    """The time has come: the two of them under the stars, seen from near."""
    sheet = scene()
    night_sky(sheet, 17, 1.15)
    town(sheet, 120, 560, 1.15, .40, 73), town(sheet, 640, 560, 1.15, .40, 74)
    x, y = sheet.grid()
    shaded(sheet, smooth(600, 606, y), .34 - .2 * (y - 600) / 120, CLAY, 27, .08)
    base = sheet.picture()[..., :3].copy()
    glow(base, 320, 200, 420, hexa('#ffdf9c'), .42)
    return people(base, lambda s: (iosif(s, 470, 860, 740, -1), maria(s, 262, 880, 730, 1, 'pray', .8)))


def no_room():
    """A closed door."""
    sheet = scene()
    night_sky(sheet, 19, .95)
    stone_wall(sheet, np.array([(330, 110), (SIZE, 110), (SIZE, 640), (330, 640)]), 31, .56)
    x, y = sheet.grid()
    shaded(sheet, sheet.mask(np.array([(312, 92), (SIZE, 92), (SIZE, 122), (312, 122)])), .74, CLAY, 32)
    for px in (396, 640):
        a = np.vstack([oval(px, 218, 28, 32, 24, np.pi, 2 * np.pi), [(px + 28, 268), (px - 28, 268)]])
        shaded(sheet, sheet.mask(a), .92 - .006 * np.hypot(x - px, y - 240), ('#6b3410', '#d8892e', '#ffd57e', '#fff2c2'), 33, .04)
        sheet.line(np.vstack([a, a[:1]]), hexa('#4a3020'), 5)
    door = np.vstack([oval(560, 400, 82, 86, 40, np.pi, 2 * np.pi), [(642, 636), (478, 636)]])
    shaded(sheet, sheet.mask(door), .50 - .0022 * (x - 560) + .10 * np.cos(x / 5.2), ('#22110a', '#4a2816', '#7a4a2c', '#a87448'), 34, .08)
    for k in range(1, 5):
        px = 478 + 164 * k / 5
        sheet.line([(px, 400 - 86 * np.sqrt(1 - ((px - 560) / 82) ** 2)), (px, 636)], hexa('#1a0c06'), 3)
    for py in (440, 570):
        sheet.line([(480, py), (640, py)], hexa('#17151a'), 13), sheet.line([(480, py - 3), (640, py - 3)], hexa('#565a64'), 3)
    sheet.line(np.vstack([door, door[:1]]), hexa('#4a3020'), 8)
    ring = oval(502, 510, 11, 13, 30)
    sheet.line(np.vstack([ring, ring[:1]]), hexa('#c9a050'), 4)
    shaded(sheet, smooth(632, 638, y), .40 - .25 * (y - 636) / 84, CLAY, 35, .08)
    base = sheet.picture()[..., :3].copy()
    glow(base, 396, 240, 130, hexa('#ffb860'), .45), glow(base, 640, 240, 130, hexa('#ffb860'), .45)
    return people(base, lambda s: (maria(s, 176, 690, 440, 1, 'pray', .3), iosif(s, 368, 694, 470, 1, raised=True)))


# ---- the birth of the Lord ----------------------------------------------------------------------------

def straw(sheet, x, y, w, h, seed, count=260):
    rng = np.random.default_rng(seed)
    for _ in range(count):
        px, py = x + rng.uniform(0, w), y + rng.uniform(0, h)
        a = rng.uniform(-1.3, 1.3)
        long = rng.uniform(.35, 1) * min(w, 90) * .4
        color = hexa(('#8a5c18', '#c98f2c', '#eec25c', '#fff0b4')[rng.integers(4)])
        sheet.line([(px, py), (px + long * np.sin(a), py - long * abs(np.cos(a)) * .55)], color, 3.2, 1.2)


def child(sheet, x, y, long, way=1):
    """The Child, wrapped in bands of linen, with the halo that has a cross. He lies with His head at x, y."""
    u = long / 4
    f = Figure(sheet, x, y, u * 8, way)
    r = .92
    f.halo(0, 0, r)
    for a in (-np.pi / 2, 0, np.pi):
        way_ = np.array([np.cos(a), np.sin(a)])
        side = np.array([-way_[1], way_[0]])
        arm = f.at([way_ * .42 - side * .085, way_ * r * .97 - side * .15, way_ * r * .97 + side * .15, way_ * .42 + side * .085])
        sheet.poly(arm, hexa('#a3262a'))
    shape = [(.10, -.40), (.70, -.56), (1.70, -.60), (2.80, -.44), (3.35, -.18), (3.40, .16), (2.80, .38), (1.70, .54), (.70, .52), (.10, .42), (-.10, .05)]
    f.cloth(shape, WHITE, 1, 400, light=.62, count=120)
    for k in range(6):
        px = .62 + .46 * k
        for lean in (-1, 1):
            high = .53 - .025 * (k - 1) ** 2 * .55
            line = curve(f.at([(px - lean * .20, -high), (px + .05, 0), (px + lean * .20, high * .92)]), 14)
            sheet.line(line, hexa('#8fa0ac'), u * .055), sheet.line(line - (0, u * .02), hexa('#ffffff'), u * .025)
    f.oval(0, 0, .50, .50, WHITE, .72, .2)
    # The face looks up, turned a little to whoever sees Him.
    f.face(.02, .06, .92, down=.25, broad=1.36)
    return f


def crib(sheet, x, y, w, h, seed=410):
    """The manger: hewn like a small stone trough, as in the icons."""
    gx, gy = sheet.grid()
    front = np.array([(x, y), (x + w, y), (x + w * .95, y + h), (x + w * .05, y + h)])
    shaded(sheet, sheet.mask(front), .62 - .30 * (gx - x) / w - .25 * (gy - y) / h, CLAY, seed, .08)
    for k in range(5):
        cx = x + w * (.14 + .18 * k)
        arch = np.vstack([oval(cx, y + h * .52, w * .055, h * .20, 18, np.pi, 2 * np.pi), [(cx + w * .055, y + h * .82), (cx - w * .055, y + h * .82)]])
        shaded(sheet, sheet.mask(arch), .24, CLAY, seed + 1)
    lip = np.array([(x - w * .02, y - h * .10), (x + w * 1.02, y - h * .10), (x + w * 1.02, y + h * .08), (x - w * .02, y + h * .08)])
    shaded(sheet, sheet.mask(lip), .84 - .3 * (gx - x) / w, CLAY, seed + 2, .06)


def cave(sheet, seed=420):
    """The rocks and the dark cave of the icon of the Nativity."""
    night_sky(sheet, seed % 50, 1.0)
    x, y = sheet.grid()
    rng = np.random.default_rng(seed)
    peak = SIZE * (.10 + .55 * np.abs(x[0] / SIZE - .5) ** 1.15 * 1.6) + 16 * np.sin(x[0] / 34) + 8 * np.sin(x[0] / 13)
    facet = noise(*x.shape, 90, seed, .7, 2)
    steps = .10 * np.round(facet * 5) / 2
    shaded(sheet, smooth(peak - 2, peak + 2, y), .50 + steps - .16 * (y / SIZE - .4) + .10 * smooth(60, 0, y - peak), ('#33262e', '#66504c', '#9f8064', '#d2b085', '#f2dcae'), seed, .05)
    # Ledges, bright above and dark below, as the icon painters make them.
    for _ in range(34):
        px, py = rng.uniform(0, SIZE), rng.uniform(130, SIZE)
        if py < np.interp(px, x[0], peak) + 24:
            continue
        w = rng.uniform(26, 70)
        lean = rng.uniform(-10, 10)
        ledge = np.array([(px, py), (px + w * .5, py - 12 + lean * .4), (px + w, py + lean), (px + w * .8, py + 20), (px + w * .2, py + 18)])
        shaded(sheet, sheet.mask(ledge), .84 - .03 * (y - py), ('#66504c', '#9f8064', '#d2b085', '#f8e8c0'), seed + 3, .05)
    hole = curve(np.array([(96, 700), (90, 500), (150, 330), (290, 236), (440, 232), (580, 320), (640, 490), (640, 700), (360, 740), (96, 700)]), 120)
    deep = np.hypot((x - 365) / 300, (y - 500) / 270)
    shaded(sheet, sheet.mask(hole), .10 + .20 * smooth(1, .2, deep), ('#0c0a16', '#1c1628', '#3a2a38', '#6b4a42'), seed + 4, .05)
    sheet.line(np.vstack([hole, hole[:1]]), hexa('#2a1e26'), 7)


def light_from_above(base, x, to, strength=.5):
    """The ray that comes down on the Child."""
    ray = np.zeros((SIZE, SIZE), np.float32)
    for off, share in ((0, 1), (-26, .55), (26, .55)):
        one = np.zeros_like(ray)
        cv2.fillPoly(one, [np.array([(x - 5, 0), (x + 5, 0), (to[0] + 15 + off, to[1]), (to[0] - 15 + off, to[1])], np.int32)], 1.0)
        ray = np.maximum(ray, cv2.GaussianBlur(one, (0, 0), 4) * share)
    base = 1 - (1 - np.clip(base, 0, 1)) * (1 - ray[..., None] * hexa('#ffe6a8') * strength)
    glow(base, x, 10, 250, hexa('#fff0c0'), .85)
    glow(base, x, 6, 60, hexa('#ffffff'), 1.0)
    return base


def reclining(sheet, x, y, long, way=1):
    """The Mother of God lying on her red bed next to the Child."""
    f = Figure(sheet, x, y, long * 8 / 6.6, way)
    f.cloth([(-3.5, -1.5), (-2.6, -2.2), (-1.0, -1.7), (1.6, -.95), (3.6, -.70), (3.75, .10), (2.4, .50), (0, .60), (-2.4, .42), (-3.6, -.1)], ('#4a0c10', '#8d1c1e', '#c4392f', '#e77a56', '#ffc09a'), 5, 430, light=.46, count=160)
    f.halo(-2.30, -2.92, .86)
    f.cloth([(-2.6, -1.9), (-1.2, -1.9), (.6, -1.25), (2.4, -.85), (3.35, -.72), (3.40, -.18), (2.3, .06), (.2, .02), (-1.8, -.35), (-2.7, -1.0)], SKY, 3, 431, light=.46, count=160)
    veil = [(-2.42, -3.62), (-2.02, -3.52), (-1.80, -3.10), (-1.72, -2.60), (-1.10, -2.32), (-.30, -1.95), (.70, -1.45), (1.90, -1.08), (2.52, -.86), (2.10, -.40), (.90, -.34), (-.50, -.42), (-1.70, -.62), (-2.70, -1.02), (-3.10, -1.72), (-3.02, -2.44), (-2.86, -3.10), (-2.70, -3.48)]
    f.cloth(veil, WINE, 5, 432, light=.42, count=200)
    sheet.line(curve(f.at([(2.52, -.86), (2.10, -.40), (.90, -.34), (-.50, -.42), (-1.70, -.62)]), 60), hexa('#e8b952'), f.u * .06)
    f.oval(-2.22, -2.92, .39, .52, SKY, .42, .2)
    f.face(-2.20, -2.88, 1.0, down=.7)
    around = np.stack([-2.22 + np.cos(np.linspace(2.45, 6.95, 40)) * .42, -2.94 + np.sin(np.linspace(2.45, 6.95, 40)) * .55], 1)
    sheet.line(f.at(around), hexa('#e8b952'), f.u * .055)
    star_mark(f, -2.26, -3.50), star_mark(f, -2.62, -1.98), star_mark(f, -1.28, -2.06)
    f.cloth([(-1.90, -1.75), (-1.30, -1.50), (-.62, -1.72), (-.20, -2.06), (-.02, -1.86), (-.46, -1.32), (-1.30, -1.06), (-1.96, -1.30)], SKY, 2, 433, light=.6, count=60)
    f.hand(-.14, -1.98, 42, .38)
    f.cloth([(-2.30, -1.50), (-1.60, -1.22), (-1.10, -1.16), (-1.06, -.90), (-1.60, -.84), (-2.32, -1.08)], SKY, 2, 434, light=.52, count=50)
    f.hand(-1.12, -1.02, 8, .34)
    return f


def nativity():
    """The Birth: the Mother of God and the Child in the cave."""
    sheet = scene()
    cave(sheet)
    base = sheet.picture()[..., :3].copy()
    glow(base, 440, 420, 260, hexa('#ffd890'), .70)
    base = light_from_above(base, 400, (440, 400))

    def draw(s):
        crib(s, 330, 440, 230, 74)
        straw(s, 338, 418, 214, 26, 41)
        child(s, 384, 408, 172)
        straw(s, 380, 440, 170, 10, 42, 60)
        reclining(s, 330, 640, 430)
    base = people(base, draw)
    glow(base, 400, 404, 110, hexa('#fff0c0'), .28)
    return base


def in_the_manger():
    """The Child in the manger, seen from near."""
    sheet = scene()
    x, y = sheet.grid()
    shaded(sheet, np.ones_like(x), .16 + .30 * smooth(520, 60, np.hypot(x - 330, y - 300)), ('#0c0a16', '#2a1e2c', '#5c4244', '#9a7458', '#d8b27c'), 51, .10)
    base = sheet.picture()[..., :3].copy()
    base = light_from_above(base, 320, (300, 330), .55)
    glow(base, 300, 330, 380, hexa('#ffdc98'), .80)

    def draw(s):
        straw(s, 60, 400, 600, 60, 53, 420)
        child(s, 212, 356, 500)
        straw(s, 90, 470, 540, 30, 54, 260)
        crib(s, 50, 480, 620, 200, 411)
        straw(s, 60, 476, 600, 14, 55, 150)
    base = people(base, draw)
    glow(base, 230, 340, 220, hexa('#fff0c0'), .22)
    return base


def god_with_us():
    """The whole icon: the cave, the Child, His Mother and the righteous Joseph."""
    sheet = scene()
    cave(sheet, 422)
    base = sheet.picture()[..., :3].copy()
    glow(base, 400, 400, 240, hexa('#ffd890'), .70)
    base = light_from_above(base, 360, (400, 370), .62)

    def draw(s):
        crib(s, 316, 404, 186, 60)
        straw(s, 322, 386, 174, 22, 43)
        child(s, 360, 378, 140)
        reclining(s, 296, 516, 310)
        # Joseph sits apart and thinks, as in the icon.
        f = Figure(s, 492, 664, 296, -1)
        rock = f.at([(-1.5, -1.5), (.4, -1.7), (1.2, -1.2), (1.6, .1), (-1.8, .1)])
        gx, gy = s.grid()
        shaded(s, s.mask(rock), .60 - .004 * (gy - 620), ('#33262e', '#66504c', '#9f8064', '#d2b085'), 44, .08)
        f.halo(.22, -4.86, .80)
        f.cloth([(-.60, -3.9), (.60, -3.9), (.95, -2.5), (1.95, -2.1), (2.05, -1.5), (1.75, -.05), (1.0, .05), (.90, -1.2), (-.30, -1.0), (-1.05, -1.3), (-.95, -2.8)], SLATE, 4, 440, light=.50, count=150)
        f.cloth([(-.62, -4.02), (-.10, -4.05), (.30, -3.2), (.62, -2.3), (1.80, -2.05), (1.70, -1.3), (.70, -1.05), (.20, -.45), (-.80, -.40), (-1.30, -1.2), (-1.15, -3.0)], OCHRE, 4, 441, light=.46, count=150)
        f.cloth([(.36, -3.7), (.72, -3.5), (1.12, -2.55), (.84, -4.05), (.62, -4.25), (.40, -4.0), (.66, -2.9), (.30, -3.2)], SLATE, 1, 442, light=.62, count=60)
        hx, hy = .22, -4.82
        f.cloth([(hx - .18, hy + .20), (hx + .14, hy + .20), (.36, -3.85), (-.30, -3.85)], SKIN, 1, 443, light=.45)
        f.oval(hx - .02, hy - .08, .40, .47, GREY, .55, .4)
        for px, py in ((-.34, .10), (-.36, .26), (.31, .10)):
            f.oval(hx + px, hy + py, .12, .14, GREY, .55, .5)
        f.oval(hx + .05, hy + .34, .30, .30, GREY, .55, .4)
        f.face(hx + .05, hy + .03, .92, down=.6)
        f.cloth([(hx - .24, hy + .16), (hx - .10, hy + .20), (hx + .10, hy + .155), (hx + .28, hy + .20), (hx + .34, hy + .16), (hx + .30, hy + .48), (hx + .08, hy + .74), (hx - .16, hy + .50)], GREY, 3, 444, light=.60, count=60)
        s.line(curve(f.at([(hx + .02, hy + .25), (hx + .10, hy + .262), (hx + .18, hy + .25)]), 10), hexa('#9a3b30'), f.u * .026)
        f.oval(hx + .02, hy - .36, .31, .13, GREY, .62, .4)
        f.hand(.70, -3.98, 100, .32)
    base = people(base, draw)
    glow(base, 372, 376, 100, hexa('#fff0c0'), .28)
    return base


# ---- angels and shepherds -----------------------------------------------------------------------------

def flock(base, places):
    """Sheep of different sizes: (x, y of the feet, width, looks left)."""
    base = base.astype(np.float32)
    for x, y, wide, left in places:
        put(base, bells.sheep(170), x, y, wide / 170, 0, (85, 153), left, (.86, .86, .96))
    return base


def field(seed=61, dawn=.95):
    """The field at night, with Bethlehem far away on its hill."""
    sheet = scene()
    night_sky(sheet, seed, dawn)
    hills(sheet, 4, ((.60, .03, '#38406a', '#5c6490'),))
    town(sheet, 520, 420, .50, .40, 66)
    hills(sheet, 7, ((.68, .03, '#2c3a4e', '#4c5f74'), (.80, .025, '#243226', '#4c6244')))
    x, y = sheet.grid()
    rng = np.random.default_rng(seed)
    for _ in range(420):
        px, py = rng.uniform(0, SIZE), rng.uniform(560, SIZE)
        sheet.line([(px, py), (px + rng.uniform(-5, 5), py - rng.uniform(6, 15))], hexa(('#3b5238', '#5d7850', '#7d9464')[rng.integers(3)]), 2.6, .8)
    return sheet


def watch():
    """Shepherds keep watch over their flock."""
    base = field().picture()[..., :3].copy()
    glow(base, 352, 610, 330, hexa('#ff9a40'), .70)
    base = flock(base, ((520, 560, 84, True), (606, 584, 96, True), (600, 520, 60, False), (150, 548, 76, False), (470, 530, 56, False)))

    def draw(s):
        man(s, 206, 668, 330, 1, RUST, BROWN, staff=True, seed=501)
        man(s, 500, 668, 318, -1, OLIVE, GREY, GREY, staff=True, seed=503)
        for k, (a, b) in enumerate((((310, 652), (392, 632)), ((316, 634), (396, 654)), ((330, 656), (372, 626)))):
            s.line([a, b], hexa('#2a160c'), 15), s.line([a, b], hexa('#6e4526'), 9)
        x, y = s.grid()
        for k, (dx, high, tones) in enumerate(((0, 92, '#e8641c'), (-13, 62, '#f59a2e'), (12, 66, '#f59a2e'), (0, 46, '#ffe08a'))):
            fire = curve(np.array([(0, -high), (17, -high * .45), (15, -8), (0, 0), (-15, -8), (-17, -high * .42), (0, -high)]) + (352 + dx, 640), 40)
            s.lay(hexa(tones), s.mask(fire))
    base = people(base, draw)
    base = flock(base, ((276, 700, 112, False), (440, 704, 118, True)))
    glow(base, 352, 600, 120, hexa('#ffd080'), .55)
    return base


def glory_shone():
    """The angel of the Lord stands before the shepherds."""
    base = field(63).picture()[..., :3].copy()
    glow(base, 372, 230, 560, hexa('#ffd98a'), .95), glow(base, 372, 230, 260, hexa('#fff4cc'), .60)
    base = flock(base, ((560, 590, 90, True), (112, 580, 84, False)))

    def draw(s):
        gavriil(s, 386, 452, 390, -1, True)
        man(s, 176, 688, 300, 1, RUST, BROWN, raised=True, seed=505)
        man(s, 562, 692, 300, -1, OLIVE, GREY, GREY, raised=True, seed=507)
        man(s, 300, 706, 236, 1, SLATE, OCHRE, beard=False, seed=509)
    base = people(base, draw)
    base = flock(base, ((420, 706, 104, True),))
    glow(base, 372, 150, 170, hexa('#ffedb8'), .22)
    return base


def host():
    """A multitude of angels praise God above Bethlehem."""
    sheet = scene()
    night_sky(sheet, 65, 1.05)
    hills(sheet, 4, ((.76, .03, '#38406a', '#5c6490'),))
    town(sheet, 370, 590, .92, .46, 66)
    hills(sheet, 7, ((.88, .025, '#243226', '#4c6244'),))
    base = sheet.picture()[..., :3].copy()
    glow(base, 360, 150, 620, hexa('#ffd98a'), 1.0), glow(base, 360, 130, 300, hexa('#fff6d8'), .8)
    rose, sky, leaf = ('#5a1f34', '#99475c', '#cf8088', '#f0bcb4', '#ffe6da'), SKY, ('#27432e', '#4f7a50', '#8bb27a', '#c6dcaa', '#eef5d6')
    small = ((120, 330, 190, 1, sky), (610, 330, 190, -1, rose), (250, 250, 170, 1, leaf), (478, 250, 170, -1, OCHRE), (364, 200, 160, 1, rose))
    base = people(base, lambda s: [gavriil(s, x, y, tall, way, True, tones) for x, y, tall, way, tones in small])
    base = 1 - (1 - np.clip(base, 0, 1)) * (1 - .16 * hexa('#ffe6a8'))
    large = ((236, 470, 290, 1, OCHRE), (496, 470, 290, -1, sky))
    return people(base, lambda s: [gavriil(s, x, y, tall, way, True, tones) for x, y, tall, way, tones in large])


def they_found_him():
    """The shepherds find Mary, Joseph and the Child in the manger."""
    sheet = scene()
    cave(sheet, 424)
    base = sheet.picture()[..., :3].copy()
    glow(base, 430, 420, 260, hexa('#ffd890'), .75)
    base = light_from_above(base, 420, (452, 412), .55)

    def draw(s):
        maria(s, 330, 640, 330, 1, 'pray', .8)
        iosif(s, 610, 650, 345, -1)
        crib(s, 382, 470, 176, 70)
        straw(s, 388, 450, 164, 24, 45)
        child(s, 424, 440, 132)
        man(s, 130, 668, 330, 1, RUST, BROWN, seed=511), man(s, 226, 700, 312, 1, OLIVE, GREY, GREY, staff=True, seed=513)
    base = people(base, draw)
    base = flock(base, ((330, 704, 120, False), (520, 700, 110, True)))
    glow(base, 436, 440, 110, hexa('#fff0c0'), .28)
    return base


# ---- the magi ---------------------------------------------------------------------------------------

PURPLE = ('#1f1030', '#432456', '#704484', '#a47ab4', '#dcc0e4')
CRIMSON = ('#3f0d14', '#7c1a24', '#b23a3c', '#dd7a68', '#f8c4ac')
TEAL = ('#08262a', '#13494c', '#2c7674', '#6caea2', '#c0e2d4')


def pointed_cap(f, hx, hy, tones):
    sheet = f.sheet
    f.cloth([(hx - .44, hy - .20), (hx - .46, hy - .46), (hx - .30, hy - .86), (hx + .02, hy - 1.16), (hx + .34, hy - 1.10), (hx + .36, hy - .92), (hx + .40, hy - .50), (hx + .40, hy - .20), (hx, hy - .30)], tones, 2, 520, light=.56, count=70)
    band = curve(f.at([(hx - .45, hy - .22), (hx - .02, hy - .33), (hx + .41, hy - .22)]), 20)
    sheet.line(band, hexa('#a86f1e'), f.u * .15), sheet.line(band, hexa('#f3cd6c'), f.u * .10)
    for k in (-.26, 0, .26):
        px, py = f.at([(hx + k, hy - .28)])[0]
        sheet.poly(oval(px, py, f.u * .035, f.u * .035, 10), hexa('#c4392f' if k else '#3f72a3'))


def magus(sheet, x, y, tall, way, robe, mantle, cap=CRIMSON, gift=None, **more):
    """One of the wise men from the East, in a rich robe and the pointed cap of the icons."""
    f = man(sheet, x, y, tall, way, robe, mantle, **more)
    pointed_cap(f, .10, -7.0, cap)
    hem = curve(f.at([(-.92, -.16), (-.30, -.06), (.30, -.08), (.90, -.18)]), 24)
    sheet.line(hem, hexa('#e8b952'), f.u * .11)
    if gift:
        gift(f)
    return f


def star_of_the_magi(base, x, y, size=1.0):
    """The star they saw."""
    glow(base, x, y, 300 * size, hexa('#cfe0ff'), .75), glow(base, x, y, 110 * size, hexa('#fffbe0'), .9)
    picture = lamps.guide(int(210 * size))
    base = base.astype(np.float32)
    put(base, picture, x, y, 1, 0, (picture.shape[1] / 2, picture.shape[0] / 2))
    return base


def saw_the_star():
    """The magi see the star, in the East."""
    sheet = scene()
    night_sky(sheet, 71, 1.0)
    hills(sheet, 6, ((.66, .05, '#3d3a68', '#5f5a88'), (.78, .04, '#5a4256', '#8a6a72'), (.90, .03, '#6b4a3c', '#a8805c')))
    base = star_of_the_magi(sheet.picture()[..., :3].copy(), 492, 178, 1.05)

    def draw(s):
        magus(s, 610, 640, 250, -1, OLIVE, CRIMSON, TEAL, hair=HAIR, seed=527), magus(s, 128, 632, 262, 1, CRIMSON, TEAL, OCHRE, seed=529, hair=GREY)
        magus(s, 226, 676, 330, 1, TEAL, OCHRE, CRIMSON, raised=True, seed=521)
        magus(s, 520, 690, 316, -1, PURPLE, RUST, OCHRE, staff=True, beard=False, seed=525)
        magus(s, 392, 700, 340, 1, SLATE, PURPLE, TEAL, hair=GREY, seed=523)
    return people(base, draw)


def in_jerusalem():
    """In Jerusalem they ask about the King who was born."""
    sheet = scene()
    evening_sky(sheet, '#4a6fa8', '#c9a8a0', '#f6cf94', 14)
    x, y = sheet.grid()
    hills(sheet, 2, ((.52, .03, '#8d7a80', '#b59a90'),))
    town(sheet, 560, 380, .82, .60, 77), town(sheet, 150, 390, .72, .60, 78)
    # The great house on the hill.
    for a, lit in ((np.array([(262, 170), (462, 170), (462, 400), (262, 400)]), .72), (np.array([(246, 146), (478, 146), (478, 176), (246, 176)]), .92)):
        shaded(sheet, sheet.mask(a), lit - .0012 * (x - 262), CLAY, 81, .05)
    for k in range(4):
        shaded(sheet, sheet.mask(np.array([(280 + 46 * k, 182), (302 + 46 * k, 182), (302 + 46 * k, 400), (280 + 46 * k, 400)])), .92 - .02 * k - .010 * (x - 280 - 46 * k), CLAY, 82, .04)
    shaded(sheet, sheet.mask(np.array([(334, 250), (390, 250), (390, 400), (334, 400)])), .9, ('#7a4a16', '#c98a2b', '#f3c961', '#fff0b8'), 83, .05)
    stone_wall(sheet, np.array([(0, 388), (SIZE, 388), (SIZE, 560), (0, 560)]), 84, .56)
    for k in range(10):
        stone_wall(sheet, np.array([(k * 76, 362), (k * 76 + 42, 362), (k * 76 + 42, 392), (k * 76, 392)]), 85, .66)
    shaded(sheet, smooth(554, 560, y), .62 - .22 * (y - 560) / 160, ('#6a4a30', '#a67c52', '#d3aa78', '#f0d3a4'), 7, .08)
    base = sheet.picture()[..., :3].copy()
    glow(base, 362, 200, 420, hexa('#ffdca0'), .35)

    def draw(s):
        man(s, 600, 668, 300, -1, OLIVE, BROWN, GREY, raised=True, seed=541), man(s, 508, 640, 270, -1, SLATE, OLIVE, seed=543)
        magus(s, 236, 622, 238, 1, SLATE, PURPLE, TEAL, hair=GREY, seed=523), magus(s, 342, 626, 236, 1, OLIVE, CRIMSON, TEAL, seed=527)
        magus(s, 92, 640, 268, 1, CRIMSON, TEAL, OCHRE, seed=529, hair=GREY)
        magus(s, 176, 664, 300, 1, PURPLE, RUST, OCHRE, beard=False, staff=True, seed=525)
        magus(s, 280, 690, 330, 1, TEAL, OCHRE, CRIMSON, raised=True, seed=521)
    return people(base, draw)


def written():
    """The scribes read what the prophet wrote about Bethlehem."""
    sheet = scene()
    x, y = sheet.grid()
    shaded(sheet, np.ones_like(x), .50 + .22 * smooth(480, 60, np.hypot(x - 360, y - 250)) - .24 * smooth(.6, 1, y / SIZE), CLAY, 91, .06, .02)
    for k, cx in enumerate((96, 624)):
        shaded(sheet, sheet.mask(np.array([(cx - 34, 90), (cx + 34, 90), (cx + 34, 610), (cx - 34, 610)])), .76 - .012 * np.abs(x - cx + 8) + .06 * np.cos((x - cx) / 4), CLAY, 92 + k, .04)
        for py in (72, 596):
            shaded(sheet, sheet.mask(np.array([(cx - 48, py), (cx + 48, py), (cx + 44, py + 26), (cx - 44, py + 26)])), .84, CLAY, 94)
    shaded(sheet, sheet.mask(np.array([(0, 40), (SIZE, 40), (SIZE, 78), (0, 78)])), .70, CLAY, 95)
    for r in range(3):
        shelf = np.array([(200, 190 + 74 * r), (520, 190 + 74 * r), (520, 200 + 74 * r), (200, 200 + 74 * r)])
        for k in range(9):
            cx, cy = 222 + 35 * k, 176 + 74 * r
            d = np.hypot(x - cx, y - cy) / 15
            shaded(sheet, smooth(1.03, .95, d), .84 - .4 * d + .12 * np.cos(d * 16), ('#6a4a24', '#b8904e', '#ecd39a', '#fdf2d0'), 96 + k, .04)
        shaded(sheet, sheet.mask(shelf), .6, ('#2c170c', '#5a3319', '#8a5630', '#b98354'), 97)
    shaded(sheet, smooth(612, 616, y), .40 - .3 * (y - 616) / 104, CLAY, 98, .06)
    base = sheet.picture()[..., :3].copy()
    glow(base, 360, 330, 330, hexa('#ffc878'), .40)

    def draw(s):
        man(s, 360, 720, 470, 1, WHITE, SLATE, GREY, hood=True, reads=True, seed=551)
        man(s, 164, 700, 400, 1, OCHRE, BROWN, seed=553), man(s, 566, 700, 400, -1, RUST, OLIVE, GREY, raised=True, seed=555)
    return people(base, draw)


def star_goes_ahead():
    """The star goes before the magi, to Bethlehem."""
    sheet = scene()
    night_sky(sheet, 73, .92)
    hills(sheet, 5, ((.62, .04, '#40406c', '#665c88'),))
    town(sheet, 520, 418, .62, .52, 66)
    hills(sheet, 9, ((.74, .03, '#4a3a50', '#7c6272'), (.88, .03, '#5a4038', '#94705a')))
    road(sheet, [(180, 740), (300, 650), (470, 600), (440, 530), (520, 450)], 330, 18, 14)
    base = sheet.picture()[..., :3].copy()
    ray = np.zeros((SIZE, SIZE), np.float32)
    cv2.fillPoly(ray, [np.array([(514, 150), (526, 150), (580, 440), (460, 440)])], 1)
    base = 1 - (1 - np.clip(base, 0, 1)) * (1 - cv2.GaussianBlur(ray, (0, 0), 12)[..., None] * hexa('#dfe8ff') * .38)
    base = star_of_the_magi(base, 520, 150, .95)

    def draw(s):
        magus(s, 452, 590, 132, 1, OLIVE, CRIMSON, TEAL, staff=True, seed=527), magus(s, 402, 610, 160, 1, CRIMSON, TEAL, OCHRE, seed=529, hair=GREY)
        magus(s, 352, 656, 260, 1, PURPLE, RUST, OCHRE, beard=False, staff=True, seed=525)
        magus(s, 254, 676, 300, 1, SLATE, PURPLE, TEAL, hair=GREY, seed=523), magus(s, 146, 690, 330, 1, TEAL, OCHRE, CRIMSON, raised=True, seed=521)
    return people(base, draw)


# ---- the gifts, the way to Egypt and home ---------------------------------------------------------

LINEN = ('#5c4a30', '#978058', '#cdb588', '#f0e0b8', '#fffaf0')


def turned(sheet, draw, x, y, angle):
    """Paints with `draw` and lays the picture turned around x, y; the angle is in degrees, clockwise."""
    other = scene()
    draw(other)
    h, w = other.alpha.shape
    by = cv2.getRotationMatrix2D((x * w / SIZE, y * h / SIZE), -angle, 1)
    alpha = cv2.warpAffine(other.alpha, by, (w, h), flags=cv2.INTER_LINEAR)
    color = cv2.warpAffine(other.rgb * other.alpha[..., None], by, (w, h), flags=cv2.INTER_LINEAR)
    sheet.lay(color / np.maximum(alpha, 1e-4)[..., None], alpha)


def little(sheet, x, y, tall, way=1, robe=WHITE, mantle=OCHRE, raised=True):
    """The Child, no longer in bands: in a bright robe, with the halo that has a cross."""
    f = Figure(sheet, x, y, tall * 8 / 6.2, way)
    hy, r = -4.75, 1.08
    f.halo(.02, hy, r)
    for a in (-np.pi / 2, 0, np.pi):
        way_ = np.array([np.cos(a), np.sin(a)])
        side = np.array([-way_[1], way_[0]])
        sheet.poly(f.at([way_ * .50 - side * .09 + (.02, hy), way_ * r * .97 - side * .16 + (.02, hy), way_ * r * .97 + side * .16 + (.02, hy), way_ * .50 + side * .09 + (.02, hy)]), hexa('#a3262a'))
    for side in (-.32, .30):
        f.oval(side + .08, -.02, .26, .12, SKIN, .6)
    f.cloth([(-.46, -4.02), (.46, -4.02), (.84, -2.4), (.98, -.10), (.20, .0), (-.98, -.10), (-.86, -2.4)], robe, 4, 610, light=.62)
    f.cloth([(-.56, -3.96), (-.10, -4.04), (.46, -2.90), (.92, -1.90), (.70, -1.10), (-.20, -.86), (-1.00, -1.10), (-.92, -2.8)], mantle, 3, 611, light=.56)
    if raised:
        f.cloth([(.36, -3.80), (.70, -3.66), (1.10, -3.60), (1.34, -3.92), (1.50, -3.74), (1.18, -3.10), (.70, -3.02), (.36, -3.20)], robe, 2, 612, light=.66, count=60)
        f.hand(1.38, -3.84, 70, .36, True)
    f.cloth([(-.66, -3.70), (-.30, -3.60), (-.10, -2.80), (.14, -2.50), (-.02, -2.24), (-.50, -2.36), (-.86, -2.90)], robe, 2, 613, light=.6, count=60)
    f.hand(.04, -2.40, 10, .32)
    f.oval(.0, hy - .08, .52, .54, HAIR, .6, .4)
    for side in (-1, 1):
        f.oval(side * .42, hy + .20, .13, .20, HAIR, .55, .4)
    f.face(.06, hy + .06, 1.06, down=.2, broad=1.26)
    f.oval(.02, hy - .40, .38, .15, HAIR, .66, .4)
    return f


def mother_and_child(sheet, x, y, tall, way=1, sits=False):
    """The Mother of God with the Child in her arms, or on her knees."""
    f = maria(sheet, x, y, tall, way, 'holds', .5, sits)
    if sits:
        cx, cy = f.at([(1.02, -3.55)])[0]
        little(sheet, cx, cy, tall * .37, way)
        f.cloth([(.10, -5.20), (.48, -5.00), (.62, -4.50), (.70, -4.14), (.40, -4.00), (.04, -4.40)], SKY, 2, 16, light=.55, count=60)
        f.hand(.52, -4.18, 8, .36)
        return f
    cx, cy = f.at([(.62, -5.02)])[0]
    turned(sheet, lambda s: child(s, cx, cy, tall * .27, -way), cx, cy, 24 * way)
    f.cloth([(.96, -4.90), (1.16, -4.50), (.80, -4.02), (.10, -3.86), (-.40, -4.00), (-.36, -4.34), (.20, -4.30), (.72, -4.52)], SKY, 2, 16, light=.55, count=70)
    f.hand(-.16, -4.14, 168, .36)
    return f


def kneeling(sheet, x, y, tall, way, robe, mantle, cap=CRIMSON, hair=HAIR, beard=True, seed=620):
    """One of the magi on his knees, his hands stretched out."""
    f = Figure(sheet, x, y, tall, way)
    hx, hy = .62, -4.70
    f.cloth([(-1.9, .02), (-2.0, -.50), (-1.45, -1.30), (-1.00, -2.60), (-.55, -3.70), (.10, -3.98), (.80, -3.76), (.92, -2.60), (1.02, -1.20), (1.20, .02), (-.30, .06)], robe, 5, seed, light=.48)
    f.cloth([(hx - .20, hy + .20), (hx + .12, hy + .20), (.72, -3.62), (.10, -3.70)], SKIN, 1, seed + 1, light=.45)
    f.cloth([(-.50, -3.76), (.02, -4.00), (.46, -3.20), (.40, -2.10), (-.10, -1.10), (-.90, -.50), (-2.06, -.24), (-1.84, -1.20), (-1.20, -2.40)], mantle, 4, seed + 2, light=.48, count=150)
    f.cloth([(.30, -3.66), (.80, -3.60), (1.30, -3.10), (1.86, -2.98), (1.84, -2.62), (1.10, -2.50), (.40, -2.80)], robe, 2, seed + 3, light=.62, count=70)
    f.hand(1.80, -2.80, 14, .40)
    f.oval(hx - .02, hy - .08, .40, .47, hair, .55, .4)
    for px, py in ((-.34, .10), (-.36, .26)):
        f.oval(hx + px, hy + py, .12, .14, hair, .55, .5)
    if beard:
        f.oval(hx + .05, hy + .34, .30, .30, hair, .55, .4)
    f.face(hx + .05, hy + .03, .92, down=.8)
    if beard:
        f.cloth([(hx - .24, hy + .16), (hx - .10, hy + .20), (hx + .10, hy + .155), (hx + .28, hy + .20), (hx + .34, hy + .16), (hx + .30, hy + .48), (hx + .08, hy + .74), (hx - .16, hy + .50)], hair, 3, seed + 4, light=.60, count=60)
        sheet.line(curve(f.at([(hx + .02, hy + .25), (hx + .10, hy + .262), (hx + .18, hy + .25)]), 10), hexa('#9a3b30'), f.u * .026)
    pointed_cap(f, hx, hy, cap)
    return f


def asleep(sheet, x, y, long, blanket=RUST):
    """The righteous Joseph sleeps on a mat, his head at x, y."""
    u = long / 8
    f = Figure(sheet, x, y, long)
    f.cloth([(-1.1, .50), (7.4, .74), (7.5, 1.16), (-1.2, 1.10)], ('#5a3c1c', '#94692f', '#c79a54', '#ecca8c'), 1, 630, light=.56)
    f.cloth([(-1.0, -.10), (-.2, -.26), (.8, .06), (.9, .62), (-.9, .70), (-1.15, .30)], LINEN, 1, 631, light=.62)
    turned(sheet, lambda s: iosif(s, x + u * .1, y + u * 7.0, long), x, y, -90)
    f.cloth([(1.5, -.60), (2.7, -1.12), (4.6, -.94), (6.3, -.72), (7.3, -.58), (7.5, .50), (7.3, .90), (4.4, .92), (1.6, .84), (1.25, .10)], blanket, 6, 632, light=.52, count=160)
    return f


def palm(sheet, x, y, tall, lean=.12, seed=640):
    """A date palm."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, 40)
    trunk = np.stack([x + lean * tall * t ** 1.6, y - tall * t], 1)
    sheet.line(trunk, hexa('#3f2614'), tall * .085, tall * .055), sheet.line(trunk - (tall * .006, 0), hexa('#8f6236'), tall * .066, tall * .040)
    for k in range(1, 18):
        cx, cy = trunk[k * 2]
        w = tall * (.034 - .0008 * k)
        sheet.line(curve(np.array([(cx - w, cy - w * .4), (cx, cy + w * .3), (cx + w, cy - w * .4)]), 8), hexa('#5a3a1e'), tall * .010)
    top = trunk[-1]
    for k in range(13):
        a = np.radians(200 - 220 * k / 12) if k % 2 else np.radians(188 - 196 * k / 12)
        long = tall * rng.uniform(.42, .54)
        tip = top + np.array([np.cos(a) * long, -np.sin(a) * long * .62 + long * .30])
        rib = curve(np.array([top, top + (np.cos(a) * long * .55, -np.sin(a) * long * .72), tip]), 26)
        tone = ('#1f4a24', '#3a7434', '#62994a', '#8fb866')[int(rng.integers(4))]
        for i in range(2, 26):
            way = rib[i] - rib[i - 1]
            way = way / (np.hypot(*way) + 1e-6)
            leaf = tall * .115 * np.sin(np.pi * (i / 26) ** .8) + 2
            for side in (-1, 1):
                sheet.line([rib[i], rib[i] + way * leaf * .7 + np.array([-way[1], way[0]]) * side * leaf + (0, leaf * .25)], hexa(tone), tall * .012, tall * .003)
        sheet.line(rib, hexa('#2c4a1c'), tall * .012, tall * .004)
    for k in range(9):
        d = top + rng.uniform(-1, 1, 2) * tall * .038 + (0, tall * .035)
        sheet.poly(oval(d[0], d[1], tall * .014, tall * .018, 12), hexa('#a8541c' if k % 2 else '#d07a2c'))


def egypt(sheet, evening=False):
    """The land of Egypt: sand, palms, a wide river and pyramids far away."""
    x, y = sheet.grid()
    evening_sky(sheet, *(('#3d5a94', '#b88aa0', '#f6b878') if evening else ('#4f8fc4', '#a8d0dc', '#fbe6b4')), 17)
    for cx, half, top in ((170, 118, 262), (300, 78, 306)):
        low = 398
        a, b = np.array([(cx, top), (cx - half, low), (cx + half * .25, low)]), np.array([(cx, top), (cx + half * .25, low), (cx + half, low)])
        shaded(sheet, sheet.mask(a), .80 - .0006 * (y - top), CLAY, 650, .05), shaded(sheet, sheet.mask(b), .46, CLAY, 651, .05)
    hills(sheet, 12, ((.55, .02, '#d8b070', '#f0d49a'),))
    water = np.array([(0, 430), (SIZE, 418), (SIZE, 470), (0, 486)])
    shaded(sheet, sheet.mask(water), .56 + .12 * np.sin(y * .7 + np.sin(x * .02) * 3), ('#1d4a6a', '#3f7c9c', '#7cb4c4', '#c8e4dc'), 652, .05)
    hills(sheet, 15, ((.65, .02, '#c08a4c', '#e4b878'), (.80, .02, '#a87440', '#d8a468')))


def came_to_the_house():
    """The star stands above the house where the Child is."""
    sheet = scene()
    night_sky(sheet, 75, .92)
    hills(sheet, 7, ((.60, .04, '#40406c', '#665c88'),))
    town(sheet, 150, 420, .62, .46, 67)
    hills(sheet, 11, ((.72, .02, '#574058', '#8a6a70'), (.86, .02, '#5f443a', '#9a745a')))
    clay_block(sheet, 388, 572, 236, 214, 60, 660, .60)
    x, y = sheet.grid()
    door = np.vstack([oval(506, 470, 40, 46, 30, np.pi, 2 * np.pi), [(546, 572), (466, 572)]])
    shaded(sheet, sheet.mask(door), .92 - .4 * np.hypot(x - 506, y - 520) / 100, ('#8a5a1e', '#d89a3c', '#f8d47c', '#fff6cc'), 661, .02)
    base = sheet.picture()[..., :3].copy()
    ray = np.zeros((SIZE, SIZE), np.float32)
    cv2.fillPoly(ray, [np.array([(500, 150), (512, 150), (584, 420), (428, 420)])], 1)
    base = 1 - (1 - np.clip(base, 0, 1)) * (1 - cv2.GaussianBlur(ray, (0, 0), 12)[..., None] * hexa('#dfe8ff') * .42)
    base = star_of_the_magi(base, 506, 164, .95)
    glow(base, 506, 530, 170, hexa('#ffc870'), .6)

    def draw(s):
        magus(s, 372, 628, 196, 1, SLATE, PURPLE, TEAL, hair=GREY, seed=523), magus(s, 96, 632, 236, 1, OLIVE, CRIMSON, TEAL, seed=527)
        magus(s, 300, 656, 250, 1, PURPLE, RUST, OCHRE, beard=False, staff=True, seed=525)
        magus(s, 196, 690, 300, 1, TEAL, OCHRE, CRIMSON, raised=True, seed=521)
    return people(base, draw)


def worship():
    """The magi bow down before the Child, with Mary, His mother."""
    sheet = scene()
    house_room(sheet, 670)
    x, y = sheet.grid()
    seat = np.array([(486, 380), (640, 380), (640, 640), (486, 640)])
    shaded(sheet, sheet.mask(seat), .66 - .0016 * (x - 486), ('#2c170c', '#5a3319', '#8a5630', '#b98354'), 671, .05)
    sheet.line([(480, 380), (646, 380)], hexa('#c9883c'), 10)
    base = sheet.picture()[..., :3].copy()
    glow(base, 480, 400, 300, hexa('#ffd890'), .70)

    def draw(s):
        magus(s, 74, 640, 290, 1, OLIVE, CRIMSON, TEAL, seed=527)
        magus(s, 160, 650, 320, 1, SLATE, PURPLE, TEAL, hair=GREY, seed=523)
        mother_and_child(s, 548, 690, 420, -1, True)
        kneeling(s, 250, 690, 350, 1, TEAL, OCHRE, CRIMSON)
    base = people(base, draw).astype(np.float32)
    glow(base, 482, 452, 90, hexa('#fff0c0'), .22)
    return base


def the_gifts():
    """Gold, incense and myrrh, close by."""
    sheet = scene()
    house_room(sheet, 675)
    x, y = sheet.grid()
    cloth = np.array([(20, 470), (700, 470), (SIZE, 640), (SIZE, SIZE), (0, SIZE), (0, 640)])
    shaded(sheet, sheet.mask(cloth), .52 + .10 * np.cos(x / 26 + np.sin(y / 60) * 1.6) - .25 * (y - 470) / 250, CRIMSON, 676, .06)
    for py in (486, 496):
        sheet.line([(16, py), (704, py)], hexa('#e8b952'), 4)
    for k in range(12):
        sheet.poly(gifts.star(30 + 60 * k, 660, 15, 8, .42), hexa('#e8b952'), False)
    base = sheet.picture()[..., :3].copy().astype(np.float32)
    glow(base, 360, 420, 420, hexa('#ffd080'), .55)
    dark = np.zeros((SIZE, SIZE), np.float32)
    for cx, cy, rx in ((172, 602, 106), (548, 602, 90), (360, 628, 84)):
        cv2.ellipse(dark, (cx, cy), (rx, 20), 0, 0, 360, 1, -1)
    base *= 1 - cv2.GaussianBlur(dark, (0, 0), 9)[..., None] * .5
    for paint, cx, cy, size in ((gifts.gold, 172, 510, 236), (gifts.myrrh, 548, 496, 236), (gifts.incense, 360, 486, 300)):
        picture = paint(size)
        put(base, picture, cx, cy, 1, 0, (picture.shape[1] / 2, picture.shape[0] / 2))
    glow(base, 172, 470, 130, hexa('#ffe08a'), .30)
    return base


def another_way():
    """The magi go home by another way."""
    sheet = scene()
    evening_sky(sheet, '#5a7ab4', '#e0b0a8', '#ffe0a0', 19)
    hills(sheet, 13, ((.52, .05, '#8a7a98', '#b8a0a8'), (.62, .05, '#8a8060', '#b8a878')))
    town(sheet, 590, 392, .50, .66, 69)
    hills(sheet, 21, ((.74, .05, '#7a7a48', '#b0a868'), (.90, .03, '#8a6a40', '#c49a60')))
    road(sheet, [(560, 402), (470, 470), (520, 560), (430, 640), (300, 760)], 16, 200, 14)
    road(sheet, [(470, 566), (300, 560), (170, 480), (120, 420), (40, 392)], 70, 12, 15)
    base = sheet.picture()[..., :3].copy()
    glow(base, 90, 330, 260, hexa('#ffe6a0'), .6)

    def draw(s):
        magus(s, 146, 500, 92, -1, OLIVE, CRIMSON, TEAL, seed=527), magus(s, 196, 536, 130, -1, SLATE, PURPLE, TEAL, hair=GREY, seed=523)
        magus(s, 272, 590, 190, -1, PURPLE, RUST, OCHRE, beard=False, staff=True, seed=525)
        magus(s, 372, 640, 250, -1, TEAL, OCHRE, CRIMSON, seed=521), magus(s, 484, 690, 300, -1, CRIMSON, TEAL, OCHRE, hair=GREY, staff=True, seed=529)
    return people(base, draw)


def dream(seed, day):
    """The angel of the Lord speaks to Joseph in a dream."""
    sheet = scene()
    house_room(sheet, seed)
    base = sheet.picture()[..., :3].copy() * (np.array([.86, .84, .80], np.float32) if day else np.array([.50, .56, .82], np.float32))
    glow(base, 440, 250, 330, hexa('#ffe6b0'), .85)
    glow(base, 440, 250, 150, hexa('#fffbe6'), .6)

    def draw(s):
        gavriil(s, 470, 470, 330, -1, True, mantle=CRIMSON if day else TEAL)
        asleep(s, 130, 590, 430, OLIVE if day else RUST)
    return people(base, draw)


def told_to_flee():
    return dream(680, False)


def left_at_night():
    """In the night Joseph takes the Child and His mother and sets out."""
    sheet = scene()
    night_sky(sheet, 77, .90)
    hills(sheet, 8, ((.58, .05, '#3a3a68', '#5c5684'),))
    town(sheet, 160, 408, .74, .42, 71)
    hills(sheet, 23, ((.72, .03, '#4a3c58', '#786074'), (.88, .02, '#54403c', '#8c6a56')))
    road(sheet, [(180, 410), (260, 480), (230, 560), (400, 640), (560, 760)], 16, 240, 16)
    base = sheet.picture()[..., :3].copy()
    glow(base, 560, 130, 170, hexa('#cfdcff'), .5)
    cv2.circle(base, (560, 130), 40, tuple(float(c) for c in hexa('#fff6d8')), -1, cv2.LINE_AA)

    def draw(s):
        mother_and_child(s, 330, 650, 330, 1)
        f = iosif(s, 510, 676, 370, 1, staff=True)
        f.cloth([(-1.0, -5.9), (-.50, -6.1), (-.40, -5.0), (-.70, -4.3), (-1.36, -4.4), (-1.5, -5.2)], LINEN, 2, 690, light=.55, count=70)
        sheet_line = curve(f.at([(-.8, -6.0), (.1, -5.6), (.6, -4.9)]), 20)
        s.line(sheet_line, hexa('#6a4a24'), f.u * .10)
    base = people(base, draw).astype(np.float32)
    glow(base, 346, 440, 170, hexa('#ffe0a0'), .35)
    return base


def on_the_way_to_egypt():
    """The road through the sand, towards Egypt."""
    sheet = scene()
    egypt(sheet)
    road(sheet, [(420, 470), (520, 520), (420, 590), (300, 640), (200, 760)], 12, 230, 18)
    palm(sheet, 604, 560, 330, .10, 641), palm(sheet, 678, 590, 250, -.10, 642), palm(sheet, 60, 520, 170, -.12, 643)
    base = sheet.picture()[..., :3].copy()
    glow(base, 360, 110, 260, hexa('#fff2c0'), .6)

    def draw(s):
        iosif(s, 450, 640, 330, 1, staff=True), mother_and_child(s, 288, 676, 340, 1)
    return people(base, draw)


def in_egypt():
    """The holy family stays in Egypt."""
    sheet = scene()
    egypt(sheet, True)
    clay_block(sheet, 440, 592, 230, 260, 50, 695, .62)
    x, y = sheet.grid()
    door = np.vstack([oval(560, 460, 38, 44, 30, np.pi, 2 * np.pi), [(598, 592), (522, 592)]])
    shaded(sheet, sheet.mask(door), .80 - .4 * np.hypot(x - 560, y - 520) / 110, ('#7a4a16', '#c98a2b', '#f3c961', '#fff0b8'), 696, .02)
    palm(sheet, 96, 600, 400, .10, 644)
    stone_wall(sheet, np.array([(232, 590), (386, 590), (386, 664), (232, 664)]), 697, .66)
    base = sheet.picture()[..., :3].copy()
    glow(base, 560, 530, 150, hexa('#ffc870'), .5)

    def draw(s):
        iosif(s, 500, 676, 350, -1), mother_and_child(s, 330, 706, 390, 1, True)
    return people(base, draw)


def told_to_return():
    return dream(700, True)


def going_home():
    """Joseph takes the Child and His mother and comes to the land of Israel."""
    sheet = scene()
    evening_sky(sheet, '#5a9ad0', '#b8dce4', '#fff0c4', 23)
    hills(sheet, 25, ((.50, .05, '#7a94a0', '#a8bcb8'), (.60, .05, '#7a9860', '#a8c07c'), (.74, .04, '#6a8a44', '#a0b464'), (.90, .02, '#8a7a40', '#c4aa64')))
    town(sheet, 560, 398, .50, .74, 73)
    road(sheet, [(556, 412), (470, 470), (520, 540), (420, 620), (330, 760)], 14, 240, 20)
    base = sheet.picture()[..., :3].copy()
    glow(base, 150, 110, 260, hexa('#fff6d0'), .7)

    def draw(s):
        for px, py, r in ((60, 560, 40), (668, 600, 46), (120, 640, 34)):
            for k in range(9):
                a = k * 2.4
                s.poly(oval(px + np.cos(a) * r * .7, py + np.sin(a) * r * .4, r * .5, r * .42, 16), hexa(('#4f7a34', '#6a9640', '#85ac52')[k % 3]))
        iosif(s, 470, 650, 340, 1, staff=True), maria(s, 246, 670, 340, 1, 'open', .5), little(s, 362, 676, 176, 1)
    return people(base, draw)


def home_in_nazareth():
    """The holy family lives in Nazareth."""
    sheet = scene()
    evening_sky(sheet, '#5a8ac4', '#bcd4dc', '#ffe8b8', 27)
    hills(sheet, 29, ((.50, .06, '#7a9a78', '#a8bc90'), (.62, .04, '#6a8a4c', '#9cb068')))
    town(sheet, 170, 420, .66, .76, 79)
    hills(sheet, 31, ((.76, .02, '#9a8050', '#ccac74'),))
    clay_block(sheet, 420, 592, 244, 270, 50, 710, .72)
    x, y = sheet.grid()
    door = np.vstack([oval(560, 450, 42, 48, 30, np.pi, 2 * np.pi), [(602, 592), (518, 592)]])
    shaded(sheet, sheet.mask(door), .24, CLAY, 711, .03)
    # A vine over the door, and a jar.
    vine = curve(np.array([(410, 470), (440, 400), (500, 372), (570, 384), (640, 366)]), 50)
    sheet.line(vine, hexa('#5a3a1e'), 7)
    for k, (px, py) in enumerate(vine[::3]):
        sheet.poly(oval(px + 6 * np.sin(k * 2.1), py + 10 * np.cos(k * 1.7), 15, 12, 14), hexa(('#4f7a34', '#6a9640', '#85ac52')[k % 3]))
    jar = curve(np.array([(-14, -58), (-30, -36), (-26, -6), (0, 0), (26, -6), (30, -36), (14, -58), (-14, -58)]) + (634, 640), 40)
    shaded(sheet, sheet.mask(jar), .7 - .012 * (x - 626), ('#4a2410', '#8f4c22', '#c97c3e', '#eab078'), 712)
    base = sheet.picture()[..., :3].copy()

    def draw(s):
        iosif(s, 480, 672, 350, -1), maria(s, 206, 676, 340, 1, 'open', .5), little(s, 340, 684, 190, 1)
    return people(base, draw)


def the_child_grew():
    """The Child grew, and the grace of God was upon Him."""
    sheet = scene()
    house_room(sheet, 720)
    x, y = sheet.grid()
    wood = ('#2c170c', '#5a3319', '#8a5630', '#b98354')
    shaded(sheet, sheet.mask(np.array([(480, 512), (690, 512), (690, 534), (480, 534)])), .62, wood, 721)
    for px in (500, 656):
        shaded(sheet, sheet.mask(np.array([(px, 534), (px + 16, 534), (px + 16, 650), (px, 650)])), .40, wood, 722)
    base = sheet.picture()[..., :3].copy() * 1.06
    base = light_from_above(base, 350, (350, 520), .50)
    glow(base, 350, 470, 230, hexa('#ffe0a0'), .55)

    def draw(s):
        maria(s, 176, 672, 390, 1, 'pray', .7), iosif(s, 566, 676, 400, -1), little(s, 350, 680, 268, 1)
    return people(base, draw)


STORIES = {
    'annunciation': (1, [nazareth, at_home, greeting, answer]),
    'journey': (2, [command, everybody_leaves, on_the_way, bethlehem]),
    'no-room': (3, [at_the_gate, the_time, no_room]),
    'nativity': (4, [nativity, in_the_manger, god_with_us]),
    'shepherds': (5, [watch, glory_shone, host, they_found_him]),
    'magi': (6, [saw_the_star, in_jerusalem, written, star_goes_ahead]),
    'gifts': (7, [came_to_the_house, worship, the_gifts, another_way]),
    'egypt': (8, [told_to_flee, left_at_night, on_the_way_to_egypt, in_egypt]),
    'home': (9, [told_to_return, going_home, home_in_nazareth, the_child_grew]),
}


def run(work):
    cv2.setNumThreads(1)
    picture = np.clip(work(), 0, 1)
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    edge = smooth(.80, 1.05, np.hypot(x / SIZE - .5, y / SIZE - .5) * 2)[..., None]
    return picture * (1 - edge * .30)


if __name__ == '__main__':
    jobs = [(STORIES[name][0], number + 1, work) for name in sys.argv[1:] or STORIES for number, work in enumerate(STORIES[name][1])]
    with ProcessPoolExecutor(5) as pool:
        for (tree, number, _), picture in zip(jobs, pool.map(run, [job[2] for job in jobs])):
            pack.write(os.path.join(ASSETS, 'tree-%d' % tree), 'story-%d' % number, picture, 84)
