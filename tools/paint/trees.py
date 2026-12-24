"""Paints and packs everything seen in the trees, and Bubu.

  python trees.py [cottage forest gingerbread workshop bubu]
"""
import glob
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2

import bells
import fir
import forest
import gifts
import gingerbread
import lamps
import linen
import orchard
import ornaments as o
import pack
import rooms
import village
import workshop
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


# Seen in every tree.
COMMON = {
    'lantern': (o.lantern, 128), 'lantern-off': (o.lantern, 128, 8, False),
    'star': (center, o.star, 64), 'spark': (center, o.spark, 120), 'top-off': (center, o.top_star, 420, False), 'top-on': (center, o.top_star, 420, True),
    'story-globe': (o.story_globe, 170), 'bubble': (center, o.bubble, 118), 'flake': (center, o.snowflake, 150),
}


def bulbs(*names):
    return {'bulb-' + name: (o.bulb, 62, o.BULBS[name]) for name in names}


def boughs(blue, green, bough=fir.bough, limb=fir.limb, night=fir.NIGHT):
    """The branches: dark ones far behind, two kinds in front, two thick ones to walk on."""
    return {
        'night1': (fir.bough, 760, 330, night, 11, .10, 32, 3.8, .45), 'night2': (fir.bough, 680, 300, night, 12, .16, 32, 3.8, .4),
        'blue1': (bough, 820, 320, blue, 21, .12, 29, 3.3, .72), 'blue2': (bough, 700, 280, blue, 22, .15, 29, 3.3, .72),
        'green1': (bough, 780, 300, green, 23, .13, 29, 3.3, .72), 'green2': (bough, 640, 260, green, 24, .10, 28, 3.2, .75),
        'limb1': (limb, 760, green, 41), 'limb2': (limb, 700, blue, 42),
    }


# Warm greens for the kitchen, deep ones for the workshop.
OLIVE = dict(fir.GREEN, deep='#14240f', dark='#24401f', mid='#3f6330', light='#6b8c48', tip='#b3bf77')
MOSS = dict(fir.GREEN, deep='#10261a', dark='#1c4430', mid='#2f6244', light='#5a8d5c', tip='#a2ba7c')
NIGHTBLUE = dict(fir.BLUE, deep='#0b1a2c', dark='#143048', mid='#265270', light='#4a7c98', tip='#88aec0')
NIGHTGREEN = dict(fir.GREEN, deep='#0a1e24', dark='#123a3c', mid='#235c58', light='#478678', tip='#8ab4a0')
PINE = dict(fir.BLUE, deep='#0c2422', dark='#153f3b', mid='#266058', light='#4d8a78', tip='#90b89a')

TREES = {
    'cottage': ('tree-1', {'room': (rooms.tall_room,), 'nook': (rooms.nook,), 'floor': (rooms.floor,)}, boughs(fir.BLUE, fir.GREEN), {
        'red': (globe, 190, RED, 'flower', '#f8ecd6', 1), 'ruby': (globe, 142, RUBY, 'star', '#f7e3cf', 2), 'honey': (globe, 146, HONEY, 'flower', '#7a1c1e', 3),
        'plum': (globe, 134, PLUM, 'waves', '#f3e6d8', 4), 'blue': (globe, 138, BLUE, 'waves', '#f3f0e2', 5), 'ivory': (globe, 118, IVORY, 'star', '#a3202a', 6),
        'bell': (o.bell, 205), 'house': (house,), 'bow': (o.bow, 150), 'gift1': (o.gift, 230),
        'gift2': (o.gift, 190, ('#12302a', '#20534a', '#3b8070', '#7ab59c'), ('#6f1420', '#b32a34', '#e2604f', '#ffb09a'), 31),
        'gift3': (o.gift, 260, ('#142444', '#264a7c', '#4a7db2', '#94bfdc'), ('#7a6a50', '#c2b08a', '#efe2c2', '#ffffff'), 32),
        'bird-up': (center, o.bird, 120, True), 'bird-down': (center, o.bird, 120, False),
        'item-wing': (center, o.wing, 150), 'item-house': (center, o.clay_house, 150), 'item-scroll': (center, o.scroll, 140),
        **bulbs('red', 'amber', 'green', 'blue', 'warm'),
    }),
    'forest': ('tree-2', {'room': (forest.wood,), 'floor': (forest.snow_ground,)}, boughs(forest.SNOWBLUE, forest.SNOWGREEN, forest.snowy_bough, forest.snowy_limb), {
        'frost': (forest.frost,), 'pinecone': (forest.pinecone,), 'robin': (forest.robin,), 'icicle': (forest.icicle,), 'mitten': (forest.mitten,),
        'gift1': (forest.stump, 230), 'gift2': (forest.snowball, 200), 'gift3': (forest.stump, 260, 29, 0),
        'gust': (forest.gust,), 'squirrel': (center, forest.squirrel), 'bow': (o.bow, 150, ('#17345c', '#2a5c94', '#5c9fd0', '#b8ddf0', '#ffffff')),
        'item-order': (center, forest.order), 'item-travel': (center, forest.travel), 'item-city': (center, forest.city),
        **bulbs('warm', 'blue'),
    }),
    'gingerbread': ('tree-3', {'room': (gingerbread.kitchen,), 'floor': (gingerbread.tiles,)}, boughs(MOSS, OLIVE), {
        'heart': (gingerbread.heart,), 'cookie': (gingerbread.round_cookie,), 'man': (gingerbread.man,), 'cane': (gingerbread.cane,), 'candy': (gingerbread.candy,),
        'mint': (gingerbread.candy, 250, 87, ('#0f3a24', '#1f7a48', '#4fb078', '#a8e6bc')), 'cabin': (gingerbread.cabin, 270, True), 'cabin-dark': (gingerbread.cabin, 270, False),
        'biscuit': (gingerbread.biscuit,), 'crumb': (center, gingerbread.crumb),
        'gift1': (gingerbread.sack,), 'gift2': (gingerbread.jar,), 'gift3': (gingerbread.copper,), 'bow': (o.bow, 150),
        'item-gate': (center, gingerbread.gate), 'item-hourglass': (center, gingerbread.hourglass), 'item-door': (center, gingerbread.shut_door),
        **bulbs('red', 'warm', 'green'),
    }),
    'workshop': ('tree-4', {'room': (workshop.workshop,), 'floor': (workshop.boards,)}, boughs(PINE, MOSS), {
        'horse': (workshop.horse,), 'drum': (workshop.drum,), 'spinner': (workshop.spinner,), 'cube': (workshop.cube,), 'soldier': (workshop.soldier,), 'musicbox': (workshop.music_box,),
        'wheel': (workshop.wheel,), 'seat': (workshop.seat,), 'train': (workshop.wagons,), 'beam': (workshop.beam,), 'pivot': (workshop.pivot,), 'bear': (workshop.bear,), 'plane': (center, workshop.plane),
        'gift1': (workshop.crate,), 'gift2': (workshop.blocks,), 'gift3': (workshop.crate, 260, 126), 'bow': (o.bow, 150, ('#16301f', '#2c5b38', '#4f8c50', '#8bbb74', '#d2e8ad')),
        'item-swaddle': (center, workshop.swaddle), 'item-manger': (center, workshop.manger), 'item-prophecy': (center, workshop.prophecy),
        **bulbs('red', 'amber', 'blue', 'warm'),
    }),
    'bells': ('tree-5', {'room': (bells.tower,), 'floor': (bells.flagstones,)}, boughs(fir.BLUE, PINE), {
        'goldbell': (bells.open_bell, 200), 'silverbell': (bells.open_bell, 186, bells.SILVER, None, 202, None, 'diamonds'), 'whitebell': (bells.open_bell, 192, bells.PORCELAIN, '#c98a2b', 203),
        'chime': (bells.open_bell, 236, bells.BRASS, '#fff3cf', 204, bells.SILK), 'trio': (bells.trio,), 'whitebow': (bells.white_bow,), 'harp': (bells.harp,), 'pearl': (bells.pearl,),
        'angel': (bells.angel,), 'sash': (bells.sash,), 'gift1': (bells.great_bell,),
        'gift2': (o.gift, 200, ('#6a6f86', '#a7adc0', '#dcdfe6', '#ffffff'), ('#8a5a18', '#c8922e', '#efc760', '#fff0b4'), 34),
        'gift3': (bells.great_bell, 290, 264), 'bow': (o.bow, 150, bells.SILK), 'bird-up': (center, o.bird, 120, True), 'bird-down': (center, o.bird, 120, False),
        'item-sheep': (center, bells.sheep), 'item-glory': (center, bells.glory), 'item-manger': (center, workshop.manger),
        **bulbs('warm', 'amber'),
    }),
    'lamps': ('tree-6', {'room': (lamps.terrace,), 'floor': (lamps.mosaic,)}, boughs(NIGHTBLUE, NIGHTGREEN), {
        **{'lamp-' + tone: (lamps.lamp, tone) for tone in lamps.GLASS}, **{'lamp-' + tone + '-on': (lamps.lamp, tone, True) for tone in lamps.GLASS},
        'paperstar': (lamps.paper_star,), 'paperstar-on': (lamps.paper_star, True), 'moon': (lamps.moon,), 'moon-on': (lamps.moon, True), 'beacon': (lamps.beacon,), 'beacon-on': (lamps.beacon, True),
        'glim': (lamps.glim,), 'guide': (center, lamps.guide), 'gift1': (lamps.crate,), 'gift2': (lamps.books,),
        'gift3': (o.gift, 260, ('#0b1230', '#1b2858', '#34488a', '#6f86c0'), ('#8a5a18', '#c8922e', '#efc760', '#fff0b4'), 35), 'bow': (o.bow, 150, ('#0b1a44', '#16306c', '#2f55a4', '#7aa0dc', '#d4e4ff')),
        'item-star': (center, lamps.sky_star), 'item-jerusalem': (center, lamps.jerusalem), 'item-book': (center, lamps.writing),
        **bulbs('red', 'amber', 'green', 'blue'),
    }),
    'gifts': ('tree-7', {'room': (gifts.hall,), 'floor': (gifts.carpet,)}, boughs(PINE, MOSS), {
        'boxwine': (gifts.parcel, 220, gifts.WINE), 'boxblue': (gifts.parcel, 200, gifts.ROYAL, gifts.IVORY, '#c8c0ec', 'dots', .98, 602), 'boxgold': (gifts.parcel, 230, gifts.GILT, gifts.WINE, '#8f5a1e', 'diamonds', .70, 603),
        'hatbox': (gifts.hatbox,), 'pouch': (gifts.pouch,), 'velvet': (gifts.velvet,), 'redbow': (bells.white_bow, 250, 222, gifts.WINE), 'jack': (gifts.jack,), 'kitten': (gifts.kitten,),
        'chest': (gifts.chest,), 'springchest': (gifts.jack, 196, False),
        'gift1': (o.gift, 230, gifts.EMERALD[:4], gifts.GILT[:4], 36), 'gift2': (o.gift, 200, gifts.ROYAL[:4], gifts.IVORY[:4], 37), 'gift3': (o.gift, 270, gifts.WINE[:4], gifts.GILT[:4], 38), 'bow': (o.bow, 150, gifts.GILT),
        'item-gold': (center, gifts.gold), 'item-incense': (center, gifts.incense), 'item-myrrh': (center, gifts.myrrh),
        **bulbs('red', 'amber', 'green', 'blue', 'warm'),
    }),
    'linen': ('tree-8', {'room': (linen.loft,), 'floor': (linen.rag_rug,)}, boughs(MOSS, OLIVE), {
        'strawstar': (linen.straw_star,), 'stringball': (linen.string_globe,), 'redball': (linen.string_globe, 112, linen.RED, 812), 'linenheart': (linen.linen_heart,), 'linenbird': (linen.linen_bird,),
        'spool': (linen.spool,), 'jarlamp': (linen.jar_lamp,), 'mouse': (linen.mouse,),
        'basket': (linen.basket,), 'pull': (linen.pull,), 'pulley': (linen.pulley,), 'weight': (linen.weight,), 'deck': (linen.deck,),
        'gift1': (linen.yarn,), 'gift2': (o.gift, 200, linen.LINEN[:4], linen.RED[:4], 39), 'gift3': (linen.folded,), 'bow': (o.bow, 150, linen.LINEN),
        'item-wing': (center, o.wing, 190), 'item-moon': (center, linen.night_moon), 'item-palm': (center, linen.palm_tree),
        **bulbs('amber', 'warm', 'red'),
    }),
    'orchard': ('tree-9', {'room': (orchard.grove,), 'floor': (orchard.meadow,)}, boughs(PINE, MOSS), {
        'apple': (orchard.fruit,), 'goldapple': (orchard.fruit, 220, orchard.GILT, '#e8683c', False, 1002), 'pear': (orchard.fruit, 200, orchard.GREEN, '#e8883c', True, 1003), 'walnut': (orchard.walnut,),
        'orange': (orchard.orange,), 'cinnamon': (orchard.cinnamon,), 'hopper': (orchard.hopper,), 'hoop': (orchard.hoop,), 'hedgehog': (orchard.hedgehog,),
        'gift1': (orchard.crate,), 'gift2': (orchard.barrel,), 'gift3': (orchard.crate, 280, 1072), 'bow': (o.bow, 150, orchard.RED),
        'item-sandals': (center, orchard.sandals), 'item-home': (center, o.clay_house, 185), 'item-sprout': (center, orchard.sprout),
        **bulbs('red', 'amber', 'green', 'warm'),
    }),
}
# The last tree is decorated with ornaments of all the others.
CHOSEN = {
    'cottage': 'ruby honey bell house blue', 'forest': 'frost pinecone robin', 'gingerbread': 'heart candy man', 'workshop': 'horse drum soldier', 'bells': 'goldbell trio pearl harp',
    'lamps': 'lamp-blue lamp-blue-on paperstar paperstar-on beacon beacon-on guide', 'gifts': 'boxwine velvet pouch jack kitten', 'linen': 'strawstar linenheart linenbird mouse', 'orchard': 'apple walnut orange hopper hedgehog',
}
TREES['great'] = ('tree-10', {'room': (village.square,), 'room-lit': (village.square, True), 'floor': (forest.snow_ground, 1024, 300, 48)}, boughs(fir.BLUE, fir.GREEN), {
    **{name: TREES[tree][3][name] for tree, names in CHOSEN.items() for name in names.split()},
    'gift1': (o.gift, 230), 'gift2': (o.gift, 200, gifts.ROYAL[:4], gifts.GILT[:4], 37), 'gift3': (o.gift, 260, gifts.EMERALD[:4], gifts.IVORY[:4], 38), 'bow': (o.bow, 150),
    **bulbs('red', 'amber', 'green', 'blue', 'warm'),
})


def paint(job):
    cv2.setNumThreads(1)
    name, (work, *words) = job
    return name, work(*words)


def pack_bubu():
    bubu = {}
    for path in sorted(glob.glob(os.path.join(FRAMES, '*.png'))):
        picture = load(path)
        picture[..., :3] = (picture[..., :3] * (1.10, 1.07, 1.04) + .012).clip(0, 1)
        h, w = picture.shape[:2]
        bubu['bubu-' + os.path.basename(path)[:-4]] = (picture, (w * .5, h * .8), UNIT)
    pack_sheet('bubu', 'bubu', bubu, 1500)


def pack_sheet(folder, name, items, width):
    page, places = pack.sheet(items, width)
    pack.write(os.path.join(ASSETS, folder), name, page)
    pack.places_module(os.path.join(ASSETS, folder, name + '.js'), places)


def pack_tree(name, pool):
    folder, rooms_, boughs_, sprites = TREES[name]
    boughs_ = {**boughs_, 'trunk': (fir.trunk, 210, 512, 5, fir.BLUE, .35)}
    sprites = {**COMMON, **sprites}
    done = dict(pool.map(paint, {**rooms_, **boughs_, **sprites}.items()))
    done['trunk'] = (done['trunk'], (105, 0))
    print('---', name)
    pack_sheet(folder, 'boughs', {key: (*done[key], 1) for key in boughs_}, 1800)
    pack_sheet(folder, 'sprites', {key: (*done[key], 1) for key in sprites}, 1800)
    for room in rooms_:
        pack.write(os.path.join(ASSETS, folder), room, done[room], 80)


def main():
    names = sys.argv[1:] or [*TREES, 'bubu']
    with ProcessPoolExecutor(6) as pool:
        for name in names:
            pack_bubu() if name == 'bubu' else pack_tree(name, pool)


if __name__ == '__main__':
    main()
