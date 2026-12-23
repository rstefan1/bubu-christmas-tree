"""Puts pictures together on sheets: a .webp, a .png for old browsers, and the places of the pictures."""
import json
import os

import cv2
import numpy as np
from PIL import Image

EDGE = 3


def trim(picture, anchor):
    rows, columns = np.flatnonzero(picture[..., 3].max(1) > .01), np.flatnonzero(picture[..., 3].max(0) > .01)
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, columns[0], columns[-1] + 1
    return picture[y0:y1, x0:x1], (anchor[0] - x0, anchor[1] - y0)


def bleed(picture):
    """Colours under the empty places, so that the edges stay clean when the picture is made smaller."""
    color, cover = picture[..., :3] * picture[..., 3:], picture[..., 3:]
    wide, weight = cv2.blur(color, (9, 9)), cv2.blur(cover, (9, 9))[..., None]
    out = picture.copy()
    out[..., :3] = np.where(cover > .02, picture[..., :3], wide / np.maximum(weight, 1e-3))
    return out


def sheet(items, width):
    """`items` is {name: (picture, anchor, units for one pixel)}; returns the sheet and the places."""
    ready = {name: (*trim(picture, anchor), unit) for name, (picture, anchor, unit) in items.items()}
    x = y = row = 0
    places = {}
    for name in sorted(ready, key=lambda key: -ready[key][0].shape[0]):
        picture, anchor, unit = ready[name]
        h, w = picture.shape[:2]
        if x + w + EDGE > width:
            x, y, row = 0, y + row + EDGE, 0
        places[name] = [x, y, w, h, round(float(anchor[0]), 1), round(float(anchor[1]), 1), unit]
        x, row = x + w + EDGE, max(row, h)
    page = np.zeros((y + row, width, 4), np.float32)
    for name, (picture, _, _) in ready.items():
        px, py, w, h = places[name][:4]
        page[py:py + h, px:px + w] = bleed(picture)
    return page, places


def write(folder, name, page, quality=84):
    os.makedirs(folder, exist_ok=True)
    image = Image.fromarray((np.clip(page, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA' if page.shape[2] == 4 else 'RGB')
    path = os.path.join(folder, name)
    if page.shape[2] == 3:
        image.save(path + '.jpg', quality=quality, optimize=True, progressive=True)
        files = ['.jpg']
    else:
        image.save(path + '.webp', quality=quality, alpha_quality=88, method=5)
        image.quantize(256, Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(path + '.png', optimize=True)
        files = ['.webp', '.png']
    print(name, image.size, *('%s %d KB' % (kind, os.path.getsize(path + kind) // 1024) for kind in files))


def places_module(path, sheets):
    with open(path, 'w') as file:
        file.write('// Made by tools/paint: [x, y, width, height, anchor x, anchor y, units for one pixel].\n')
        file.write('export default ' + json.dumps(sheets, separators=(', ', ': ')).replace('], ', '],\n') + ';\n')
