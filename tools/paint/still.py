"""A still of the first tree, as a moment of the game: the look to agree on before the game is built.

  python still.py <bubu.png> <out.png>
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import fir
import ornaments
import rooms
from brush import Sheet, curve, glow, hexa, load, noise, put, save, smooth

W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
RED = ('#3f0812', '#86121e', '#c3252b', '#e6564a', '#ff9f84')
BLUE = ('#0b1c40', '#153b78', '#2664a8', '#5c9fd0', '#b0dcee')
IVORY = ('#5b4632', '#a08664', '#dcc8a2', '#f6ecd2', '#fffbee')
WARM = hexa('#ffb866')

# Everything that takes long to paint, painted at the same time.
WORK = {
    'room': (rooms.cottage, (W, H)),
    'trunk': (fir.trunk, (190, H + 40, 5, fir.BLUE, .35)),
    'night1': (fir.bough, (760, 330, fir.NIGHT, 11, .10, 32, 3.8, .45)),
    'night2': (fir.bough, (680, 300, fir.NIGHT, 12, .16, 32, 3.8, .4)),
    'front': (fir.bough, (780, 400, fir.NIGHT, 13, .2, 46, 6.0, .25, .8)),
    'blue1': (fir.bough, (880, 330, fir.BLUE, 21, .12, 29, 3.3, .72)),
    'blue2': (fir.bough, (760, 290, fir.BLUE, 22, .15, 29, 3.3, .72)),
    'green1': (fir.bough, (820, 310, fir.GREEN, 23, .13, 29, 3.3, .72)),
    'green2': (fir.bough, (640, 260, fir.GREEN, 24, .10, 28, 3.2, .75)),
    'red': (ornaments.globe, (212, RED, 'flower', '#f8ecd6', 1)),
    'blue': (ornaments.globe, (138, BLUE, 'waves', '#f3f0e2', 2)),
    'ivory': (ornaments.globe, (112, IVORY, 'star', '#a3202a', 3)),
    'bell': (ornaments.bell, (205,)),
    'lantern': (ornaments.lantern, (142,)),
    'bow': (ornaments.bow, (190,)),
    'spark': (ornaments.spark, (110,)),
    'star': (ornaments.star, (64,)),
    **{'bulb-' + name: (ornaments.bulb, (62, tones)) for name, tones in ornaments.BULBS.items()},
}


def paint(name):
    cv2.setNumThreads(1)
    work, words = WORK[name]
    return name, work(*words)


def cord(canvas, points, color, width, shade=.5):
    """A cord between two places, with its own small shadow."""
    points = np.asarray(points, np.float64)
    low = np.floor(points.min(0) - 6).astype(int)
    size = np.ceil(points.max(0) + 6).astype(int) - low
    sheet = Sheet(*size, 3)
    sheet.line(points - low + (width * .4, width * .3), hexa(color) * shade, width * 1.15)
    sheet.line(points - low, hexa(color), width)
    put(canvas, sheet.picture(), *low)


def shadow(canvas, x, y, rx, ry, strength):
    """A soft dark place where something rests."""
    x0, x1, y0, y1 = max(0, int(x - rx * 2)), min(W, int(x + rx * 2)), max(0, int(y - ry * 2)), min(H, int(y + ry * 2))
    v, u = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    canvas[y0:y1, x0:x1] *= 1 - strength * smooth(1.7, .2, np.hypot((u - x) / rx, (v - y) / ry))[..., None]


def lights(canvas, points, art, step, names, size, power):
    """Bulbs along a wire, with the light around them."""
    points = np.asarray(points)
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    for k, place in enumerate(np.arange(step * .5, far[-1], step)):
        x, y = np.interp(place, far, points[:, 0]), np.interp(place, far, points[:, 1])
        name = names[k % len(names)]
        picture, top = art['bulb-' + name]
        color = hexa(ornaments.BULBS[name][2])
        glow(canvas, x, y + 34 * size, power, color, .75)
        put(canvas, picture, x, y, size, 6 * np.sin(k * 2.3), top)


def main():
    source, target = sys.argv[1:3]
    with ProcessPoolExecutor(6) as pool:
        art = dict(pool.map(paint, WORK))
    canvas = cv2.GaussianBlur(np.ascontiguousarray(art['room']), (0, 0), 2.4).astype(np.float32)
    canvas *= np.array([.92, .86, .88], np.float32)
    wire = curve([(-20, 250), (300, 330), (640, 215), (960, 320), (1330, 210), (1640, 330), (1950, 225)], 160)
    cord(canvas, wire, '#241a18', 3)
    lights(canvas, wire, art, 118, ['warm'], .45, 74)

    def bough(name, x, y, scale=1.0, turn=0.0, left=False, tint=None, blur=0.0):
        picture, foot = art[name]
        put(canvas, picture, x, y, scale, turn, foot, left, tint, 1, blur)
    trunk = 1075
    haze = (1.15, 1.12, 1.20)
    for k, (y, size, turn) in enumerate([(-60, .80, 8), (120, .84, 4), (330, .82, 2), (560, .86, 0), (800, .98, 2), (1010, 1.12, 4)]):
        bough('night1' if k % 2 else 'night2', trunk - 80, y, size, -turn, True, haze, 1.0)
        bough('night2' if k % 2 else 'night1', trunk + 80, y + 60, size, turn, False, haze, 1.0)
    put(canvas, art['trunk'], trunk - 95, -20, tint=(.72, .72, .82))
    wire = curve([(330, 470), (640, 560), (930, 470), (1180, 520), (1500, 640), (1840, 500)], 160)
    dim = (.62, .66, .76)
    for name, x, y, size, turn, left in [('green1', trunk - 80, 150, .80, -2, True), ('blue2', trunk + 80, 40, .86, 0, False), ('blue1', trunk - 80, 470, .76, 3, True),
                                         ('green2', trunk + 80, 400, .95, 4, False), ('blue2', trunk - 80, 880, 1.12, 4, True), ('green1', trunk + 80, 880, .98, 4, False)]:
        bough(name, x, y, size, turn, left, dim, .6)
    cord(canvas, wire, '#10201d', 3.4)
    lights(canvas, wire, art, 132, ['warm'], .62, 120)
    lit = (.98, .97, .98)
    for name, x, y, size, turn, left in [('green1', trunk + 82, 205, .88, -6, False), ('blue1', trunk - 82, 300, .84, 9, True), ('blue2', trunk + 82, 590, 1.02, -4, False),
                                         ('green2', trunk - 82, 660, 1.36, 0, True), ('green2', trunk - 82, 20, .95, 4, True)]:
        shadow(canvas, x + (-360 if left else 360) * size, y + 60, 330 * size, 90 * size, .30)
        bough(name, x, y, size, turn, left, lit)

    def hang(name, x, y, top, scale=1.0, swing=0.0, warm=.0):
        """An ornament whose ring is at x, y, on a thread from `top`; `warm` once it was touched."""
        picture, ring = art[name][0], art[name][-1]
        if warm:
            glow(canvas, x, y + picture.shape[0] * scale * .5, picture.shape[0] * scale * 1.05, WARM, warm)
        start = x + np.sin(np.radians(swing)) * (y - top)
        if name != 'red':
            shadow(canvas, start, top + 4, 46, 16, .45)
            cord(canvas, curve([(start - 46, top + 7), (start - 8, top - 3), (start + 44, top - 7)], 20), '#6b4a34', 7)
            hook = Sheet(26, 26, 3)
            ornaments.loop(hook, 13, 13, 11, 4)
            put(canvas, hook.picture(), start, top, 1, 0, (13, 9))
        cord(canvas, [(start, top + 8), (x, y + 4)], '#e2c184', 2.6)
        put(canvas, picture, x, y, scale, swing, ring)
        return picture.shape[0] * scale

    red = (720, 560)
    hang('lantern', 262, 772, 668, 1.0, 0, .75)
    hang('ivory', 1590, 285, 172, 1.0, 2)
    hang('blue', 1325, 470, 232, 1.0, -2)
    hang('bell', 1700, 700, 590, 1.0, 3)
    globe, middle, ring = art['red']
    top = middle[1] - 212 - ring[1]
    hang('red', *red, 300, 1.0, 0, .55)
    picture, bead = art['bow']
    shadow(canvas, red[0] + 10, 322, 100, 50, .4)
    put(canvas, picture, red[0], 292, 1.0, -3, bead)

    # The garland on which Bubu slid down.
    line = curve([(-30, 196), (150, 300), (330, 385), (505, 440)], 90)
    cord(canvas, line, '#1d4a3c', 9, .45)
    cord(canvas, line - (0, 2), '#c99a45', 2.0, .8)
    lights(canvas, line, art, 84, ['red', 'amber', 'green', 'blue'], 1.0, 112)
    loop = Sheet(70, 70)
    ornaments.loop(loop, 35, 35, 27, 8)
    put(canvas, loop.picture(), 505, 446, 1, 0, (35, 35))

    bubu = load(source)
    size = .315
    foot = red[1] + top + 27
    shadow(canvas, red[0] + 6, foot - 2, 120, 22, .62)
    glow(canvas, red[0] + 30, foot - 90, 240, WARM, .28)
    bubu[..., :3] = np.clip(bubu[..., :3] * (1.14, 1.09, 1.05) + .016, 0, 1)
    put(canvas, bubu, red[0] + 2, foot, size, -1.5, (bubu.shape[1] * .50, bubu.shape[0] * .905))

    # The stars of the ornaments that were not touched yet, and the one on its way to the counter.
    for x, y, scale, turn in [(1327, 420, .92, -8), (1590, 238, .86, 8), (1700, 654, .86, -4)]:
        glow(canvas, x, y, 62, hexa('#ffcf5e'), .65)
        put(canvas, art['star'], x, y, scale, turn, (32, 32))
    trail = curve([(720, 480), (560, 250), (350, 130), (225, 92)], 26)
    for k, (x, y) in enumerate(trail[8:-3]):
        glow(canvas, x, y, 10 + k * 1.3, hexa('#ffd670'), .35 + .03 * k)
    put(canvas, art['star'], *trail[-4], .8, 20, (32, 32))
    glow(canvas, *trail[-4], 70, hexa('#ffcf5e'), .7)
    # The spark shows the way.
    path = curve([(850, 430), (930, 395), (1005, 430), (1060, 400)], 30)
    for k, (x, y) in enumerate(path[::3]):
        glow(canvas, x, y, 9 + k * 1.6, hexa('#ffe08a'), .30 + .05 * k)
    glow(canvas, 1060, 400, 210, hexa('#ffc766'), .85)
    put(canvas, art['spark'], 1060, 400, .95, 0, (55, 55))

    rng = np.random.default_rng(8)
    for _ in range(46):
        glow(canvas, rng.uniform(0, W), rng.uniform(80, H), rng.uniform(4, 9), hexa('#ffe6b8'), rng.uniform(.25, .7))
    near = (.55, .62, .72)
    bough('front', -330, 1075, 1.0, -6, False, near, 3.2)
    bough('front', W + 260, 1085, 1.0, 6, True, near, 3.2)
    bough('front', W + 300, 20, .85, -4, True, near, 3.2)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    edge = smooth(.62, 1.25, np.hypot((x / W - .45) * 1.55, (y / H - .52) * 1.35))[..., None]
    canvas *= 1 - edge * np.array([.62, .56, .46], np.float32)
    canvas += noise(H, W, 2, 5, 1, 1)[..., None] * .010
    canvas = np.clip(canvas, 0, 1)
    canvas = counter(canvas, art['star'], '14')
    save(target, canvas)


def counter(canvas, star, text):
    """The stars gathered in this tree, in the corner of the screen."""
    ss = 3
    board = Image.new('RGBA', (190 * ss, 78 * ss))
    pen = ImageDraw.Draw(board)
    pen.rounded_rectangle((2 * ss, 2 * ss, 188 * ss, 76 * ss), 37 * ss, (30, 20, 24, 205), (214, 166, 84, 255), 3 * ss)
    font = ImageFont.truetype(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'baloo2-latin.woff2'), 50 * ss)
    if 'Bold' in str(getattr(font, 'get_variation_names', lambda: [])()):
        font.set_variation_by_name('Bold')
    pen.text((118 * ss, 41 * ss), text, (255, 242, 212, 255), font, 'mm')
    picture = np.asarray(board.resize((190, 78), Image.LANCZOS)).astype(np.float32) / 255
    put(canvas, picture, 32, 30)
    put(canvas, star, 74, 69, .86, 0, (32, 32))
    return canvas


if __name__ == '__main__':
    main()
