"""Everything drawn for the first tree, and Bubu.

  python cottage_tree.py [folder with Bubu's frames]
"""
import glob
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2

import fir
import ornaments as o
import pack
import rooms
from brush import load

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', '..', 'assets')
FRAMES = os.path.expanduser('~/.cache/bubu-render/out/tree')
UNIT = .79          # units of the game for one pixel of Bubu's frames
RED = ('#3f0812', '#86121e', '#c3252b', '#e6564a', '#ff9f84')
RUBY = ('#36091c', '#6f1436', '#a52a55', '#d2607f', '#f5b0bd')
HONEY = ('#4a2408', '#96540f', '#d6922a', '#f3c65a', '#fff0b0')
PLUM = ('#240c30', '#4c2160', '#7d4390', '#b27fc0', '#ecd0f0')
BLUE = ('#0b1c40', '#153b78', '#2664a8', '#5c9fd0', '#b0dcee')
IVORY = ('#5b4632', '#a08664', '#dcc8a2', '#f6ecd2', '#fffbee')


def center(work, *words):
    picture = work(*words)
    return picture, (picture.shape[1] / 2, picture.shape[0] / 2)


def globe(*words):
    """Anchored at its ring."""
    picture, _, ring = o.globe(*words)
    return picture, ring


def house():
    picture, _, ring = o.house(310)
    return picture, ring


BOUGHS = {
    'night1': (fir.bough, 760, 330, fir.NIGHT, 11, .10, 32, 3.8, .45), 'night2': (fir.bough, 680, 300, fir.NIGHT, 12, .16, 32, 3.8, .4),
    'blue1': (fir.bough, 820, 320, fir.BLUE, 21, .12, 29, 3.3, .72), 'blue2': (fir.bough, 700, 280, fir.BLUE, 22, .15, 29, 3.3, .72),
    'green1': (fir.bough, 780, 300, fir.GREEN, 23, .13, 29, 3.3, .72), 'green2': (fir.bough, 640, 260, fir.GREEN, 24, .10, 28, 3.2, .75),
    'limb1': (fir.limb, 760, fir.GREEN, 41), 'limb2': (fir.limb, 700, fir.BLUE, 42),
    'front': (fir.bough, 600, 330, fir.NIGHT, 13, .2, 40, 5.0, .25, .8),
}
SPRITES = {
    'red': (globe, 190, RED, 'flower', '#f8ecd6', 1), 'ruby': (globe, 142, RUBY, 'star', '#f7e3cf', 2), 'honey': (globe, 146, HONEY, 'flower', '#7a1c1e', 3),
    'plum': (globe, 134, PLUM, 'waves', '#f3e6d8', 4), 'blue': (globe, 138, BLUE, 'waves', '#f3f0e2', 5), 'ivory': (globe, 118, IVORY, 'star', '#a3202a', 6),
    'bell': (o.bell, 205), 'house': (house,), 'gift1': (o.gift, 230),
    'gift2': (o.gift, 190, ('#12302a', '#20534a', '#3b8070', '#7ab59c'), ('#6f1420', '#b32a34', '#e2604f', '#ffb09a'), 31),
    'gift3': (o.gift, 260, ('#142444', '#264a7c', '#4a7db2', '#94bfdc'), ('#7a6a50', '#c2b08a', '#efe2c2', '#ffffff'), 32),
    'lantern': (o.lantern, 128), 'lantern-off': (o.lantern, 128, 8, False), 'bow': (o.bow, 150),
    'star': (center, o.star, 64), 'spark': (center, o.spark, 120), 'top-off': (center, o.top_star, 420, False), 'top-on': (center, o.top_star, 420, True),
    'story-globe': (o.story_globe, 170), 'bubble': (center, o.bubble, 118), 'flake': (center, o.snowflake, 150),
    'bird-up': (center, o.bird, 120, True), 'bird-down': (center, o.bird, 120, False),
    'item-wing': (center, o.wing, 150), 'item-house': (center, o.clay_house, 150), 'item-scroll': (center, o.scroll, 140),
    **{'bulb-' + name: (o.bulb, 62, tones) for name, tones in o.BULBS.items()},
}
ROOMS = {'room': (rooms.tall_room,), 'nook': (rooms.nook,), 'floor': (rooms.floor,), 'trunk': (fir.trunk, 210, 512, 5, fir.BLUE, .35)}


def paint(job):
    cv2.setNumThreads(1)
    name, (work, *words) = job
    return name, work(*words)


def main():
    frames = sys.argv[1] if len(sys.argv) > 1 else FRAMES
    with ProcessPoolExecutor(6) as pool:
        done = dict(pool.map(paint, {**ROOMS, **BOUGHS, **SPRITES}.items()))
    bubu = {}
    for path in sorted(glob.glob(os.path.join(frames, '*.png'))):
        picture = load(path)
        picture[..., :3] = (picture[..., :3] * (1.10, 1.07, 1.04) + .012).clip(0, 1)
        h, w = picture.shape[:2]
        bubu['bubu-' + os.path.basename(path)[:-4]] = (picture, (w * .5, h * .8), UNIT)
    boughs = {name: (*done[name], 1) for name in BOUGHS}
    boughs['trunk'] = (done['trunk'], (105, 0), 1)
    sprites = {name: (*done[name], 1) for name in SPRITES}
    for name, items, width, folder in (('boughs', boughs, 1800, 'tree-1'), ('sprites', sprites, 1500, 'tree-1'), ('bubu', bubu, 1500, 'bubu')):
        page, places = pack.sheet(items, width)
        pack.write(os.path.join(ASSETS, folder), name, page)
        pack.places_module(os.path.join(ASSETS, folder, name + '.js'), places)
    pack.write(os.path.join(ASSETS, 'tree-1'), 'room', done['room'], 80)
    pack.write(os.path.join(ASSETS, 'tree-1'), 'floor', done['floor'], 80)
    pack.write(os.path.join(ASSETS, 'tree-1'), 'nook', done['nook'], 84)


if __name__ == '__main__':
    main()
