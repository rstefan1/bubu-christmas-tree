"""Bubu's own little tree: the corner where it stands, the tree, and all that can hang in it.

  python little.py
"""
import os
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

import bells
import fir
import gifts
import gingerbread
import lamps
import linen
import orchard
import ornaments as o
import pack
import rooms
import trees
import workshop
import forest
from brush import Sheet, curve, glow, hexa, oval, put, smooth
from ornaments import outline, rect, shaded


def fir_tree(width=900, height=1080, seed=1301):
    """A small bushy fir in a pot."""
    canvas = np.zeros((height, width, 4), np.float32)
    kinds = [fir.bough(430, 200, tone, seed + k, .20, 21, 2.7, light) for k, (tone, light) in enumerate(((fir.NIGHT, .6), (trees.PINE, .72), (fir.GREEN, .74), (trees.MOSS, .74), (fir.BLUE, .72)))]
    rng = np.random.default_rng(seed)

    def lay(kind, x, y, scale, turn, flip):
        picture, foot = kinds[kind]
        layer, alpha = np.zeros((height, width, 3), np.float32), np.zeros((height, width, 3), np.float32)
        shown = picture.copy()
        put(layer, np.dstack([picture[..., :3] * 1, picture[..., 3]]), x, y, scale, turn, foot, flip)
        shown[..., :3] = 1
        put(alpha, shown, x, y, scale, turn, foot, flip)
        a = alpha[..., :1]
        canvas[..., :3] = canvas[..., :3] * (1 - a) + layer
        canvas[..., 3:] = canvas[..., 3:] * (1 - a) + a
    cx, top, low = width / 2, 110, 850
    pot = Sheet(width, height, 1)
    x, y = pot.grid()
    clay = ('#3a0c10', '#7c1c20', '#b83c34', '#e07a5c', '#f8c0a0')
    pot.line([(cx, 860), (cx, 980)], hexa('#4a3020'), 46)
    shape = np.array([(cx - 118, 960), (cx - 88, 1070), (cx + 88, 1070), (cx + 118, 960)])
    shaded(pot, pot.mask(shape), .62 - .0022 * (x - cx), clay, 1), outline(pot, shape, clay[0], 5)
    shaded(pot, pot.mask(rect(cx - 134, 930, cx + 134, 972)), .74 - .0022 * (x - cx), clay, 2), outline(pot, rect(cx - 134, 930, cx + 134, 972), clay[0], 5)
    for k in range(7):
        pot.poly(gifts.star(cx - 78 + 26 * k, 1018, 13, 8, .4), hexa('#fbe6b4'), False)
    canvas[:] = pot.picture()
    canvas[..., :3] *= canvas[..., 3:]
    for row in range(15):
        t = 1 - row / 14
        py, half = top + (low - top) * t, 40 + 370 * t ** .92
        for k in range(5 if t > .4 else 4 if t > .12 else 2):
            side = -1 if k % 2 else 1
            share = 1.0 if k < 2 else rng.uniform(.50, .80)
            turn = (17 + 24 * (1 - t) * -1 + rng.uniform(-6, 6)) if k < 2 else rng.uniform(18, 52)
            lay(int(rng.integers(5)) if k < 4 else 0, cx - side * 8, py + rng.uniform(-9, 9), half * share / 430, turn * side, side < 0)
    for side in (-1, 1):
        lay(2, cx, top + 26, .22, -62 * side, side < 0)
    lay(3, cx, top + 40, .25, -90, False)
    alpha = canvas[..., 3:]
    canvas[..., :3] = canvas[..., :3] / np.maximum(alpha, 1e-4)
    return canvas


def corner(width=1400, height=1000, seed=1321):
    """A quiet corner by the window at night."""
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    wall = ('#20222c', '#3a4450', '#5c6e76', '#8a9c9c', '#bccac2')
    shaded(sheet, np.ones_like(x), .46 + .05 * np.sign(np.cos(x / 46 * np.pi)) - .22 * y / height, wall, seed, .05, .02)
    for r in range(9):
        for k in range(17):
            sheet.poly(gifts.star(width * (k + (.5 if r % 2 else 0)) / 16, 40 + 82 * r, 9, 4, .35), hexa('#8fa39c'), False)
    rooms.window(sheet, 96, 130, 330, 440, 23)
    rooms.window(sheet, width - 426, 130, 330, 440, 27)
    wood = ('#1c0e08', '#43200f', '#74411f', '#a76c3c', '#d8a468')
    rooms.plank(sheet, rooms.box(0, 742, width, 772), .72, seed + 1, wood)
    rooms.plank(sheet, rooms.box(0, 772, width, height), .40, seed + 2, wood)
    rug = oval(width / 2, 905, 470, 82, 90)
    for scale, tones in ((1, gifts.WINE), (.90, linen.LINEN), (.82, gifts.WINE), (.52, gifts.EMERALD), (.44, linen.LINEN), (.36, gifts.WINE)):
        shape = (rug - (width / 2, 905)) * scale + (width / 2, 905)
        shaded(sheet, sheet.mask(shape), .52 + .06 * np.cos(x / 5), tones, seed + int(scale * 100), .05)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.2)
    glow(picture, width / 2, 430, 640, hexa('#ffc070'), .42)
    return np.clip(picture, 0, 1) * .92


# Name: how it is painted. The first ones wait at the top of every tree, the others are earned with stars.
THINGS = {
    'house': (trees.house,), 'robin': (forest.robin,), 'heart': (gingerbread.heart,), 'horse': (workshop.horse,), 'trio': (bells.trio,), 'moon': (lamps.moon, True), 'velvet': (gifts.velvet,),
    'linenbird': (linen.linen_bird,), 'hedgehog': (orchard.hedgehog,), 'top': (trees.center, o.top_star, 340, True),
    'candy': (gingerbread.candy,), 'ruby': (trees.globe, 142, trees.RUBY, 'star', '#f7e3cf', 2), 'bow': (o.bow, 190), 'pinecone': (forest.pinecone,), 'honey': (trees.globe, 146, trees.HONEY, 'flower', '#7a1c1e', 3),
    'cane': (gingerbread.cane,), 'goldbell': (bells.open_bell,), 'lamp': (lamps.lamp, 'amber', True), 'paperstar': (lamps.paper_star, True), 'boxwine': (gifts.parcel, 220, gifts.WINE),
    'strawstar': (linen.straw_star,), 'apple': (orchard.fruit,), 'star': (trees.center, o.star, 70),
}


def paint(job):
    cv2.setNumThreads(1)
    name, (work, *words) = job
    return name, work(*words)


if __name__ == '__main__':
    jobs = {**THINGS, 'little-tree': (fir_tree,), 'little-room': (corner,)}
    with ProcessPoolExecutor(5) as pool:
        done = dict(pool.map(paint, jobs.items()))
    folder = os.path.join(trees.ASSETS, 'little')
    os.makedirs(folder, exist_ok=True)
    pack.write(folder, 'room', done.pop('little-room'), 84)
    pack.write(folder, 'tree', done.pop('little-tree'))
    small = {name: (cv2.resize(np.dstack([p[..., :3] * p[..., 3:], p[..., 3]]), None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA), (a[0] * .62, a[1] * .62), 1) for name, (p, a, *_) in done.items()}
    for name, (p, a, k) in small.items():
        p[..., :3] /= np.maximum(p[..., 3:], 1e-4)
    trees.pack_sheet('little', 'sprites', small, 1300)
