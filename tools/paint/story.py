"""The scenes seen in the story globes. The holy figures follow the icons: calm, dressed as there, with haloes.

  python story.py annunciation
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

import pack
from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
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

    def face(self, x, y, size=1.0, down=0.0, smile=.5):
        """A calm face turned a little towards the way the figure looks; `down` lowers the eyes."""
        s, sheet, u = size, self.sheet, self.u
        self.oval(x, y, .315 * s, .42 * s, SKIN, .70, .34)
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


def maria(sheet, x, y, tall, way=-1, pose='open', bow=0.0):
    """The Mother of God: blue dress, wine red veil with gold edges and the three stars."""
    f = Figure(sheet, x, y, tall, way)
    hx, hy = .10 + .16 * bow, -7.05 + .16 * bow
    f.halo(hx - .02, hy - .04, .80)
    f.cloth([(-.78, -4.6), (.62, -4.6), (.80, -2.4), (.98, -.10), (.30, .02), (-.50, .02), (-1.02, -.10), (-.92, -2.4)], SKY, 5, 11, light=.42)
    for side in (.22, .62):
        sheet.poly(oval(*f.at([(side, .03)])[0], f.u * .20, f.u * .075, 24), hexa('#7a1f22'))
    f.cloth([(hx - .16, hy + .20), (hx + .14, hy + .20), (.34, -6.05), (-.30, -6.05)], SKIN, 1, 12, light=.45)
    veil = [(hx - .06, hy - .66), (hx + .28, hy - .52), (hx + .43, hy - .10), (hx + .42, hy + .36), (.78, -6.10), (1.02, -5.30), (1.12, -4.50), (.86, -4.05), (.55, -4.05),
            (.42, -3.20), (.30, -2.30), (.02, -1.35), (-.40, -.95), (-1.16, -.72), (-1.22, -2.40), (-1.24, -4.20), (-1.12, -5.50), (-.80, -6.20), (hx - .56, hy + .40), (hx - .56, hy - .16), (hx - .38, hy - .54)]
    f.cloth(veil, WINE, 4, 13, lean=.03, light=.40, count=200)
    f.cloth([(-.14, -6.34), (.36, -6.30), (.50, -5.95), (.20, -5.20), (.02, -5.70)], SKY, 2, 14, light=.5, count=60)
    sheet.line(curve(f.at([(.86, -4.05), (.55, -4.05), (.42, -3.20), (.30, -2.30), (.02, -1.35), (-.40, -.95), (-1.16, -.72)]), 80), hexa('#e8b952'), f.u * .055)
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


def gavriil(sheet, x, y, tall, way=1, flying=False):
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
    f.cloth(drop, OCHRE, 4, 24, lean=-.10, light=.42, count=160)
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


STORIES = {'annunciation': (1, [nazareth, at_home, greeting, answer])}


def run(work):
    cv2.setNumThreads(1)
    picture = np.clip(work(), 0, 1)
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    edge = smooth(.80, 1.05, np.hypot(x / SIZE - .5, y / SIZE - .5) * 2)[..., None]
    return picture * (1 - edge * .30)


if __name__ == '__main__':
    tree, scenes = STORIES[sys.argv[1]]
    with ProcessPoolExecutor(4) as pool:
        for k, picture in enumerate(pool.map(run, scenes)):
            pack.write(os.path.join(ASSETS, 'tree-%d' % tree), 'story-%d' % (k + 1), picture, 84)
