"""Paints the menu: glass globes with snow on them, that are its buttons, and the snowy branch above.

  python menu.py
"""
import os

import numpy as np

import forest
import ornaments as o
import pack
from brush import Sheet, curve, noise, smooth

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
BALLS = {
    'red': ('#3f0812', '#86121e', '#b92229', '#e6564a', '#ff9f84'),
    'green': ('#0a2a1a', '#14502f', '#23754a', '#58a878', '#b4e2bc'),
    'blue': ('#0b1c40', '#153b78', '#2664a8', '#5c9fd0', '#b0dcee'),
    'gold': ('#4a2408', '#96540f', '#cf8a24', '#f3c65a', '#fff0b0'),
    'ice': ('#26354c', '#4a5f7c', '#7690ab', '#a9bfd2', '#e2edf5'),
}
SNOW = ('#6f8fbc', '#a9c4e2', '#dbe8f6', '#ffffff')


def ball(name, radius=120):
    """A globe whose middle stays free for words, with snow on its shoulders."""
    picture, (cx, cy), _ = o.globe(radius, BALLS[name], 'edges', '#f8ecd6' if name != 'ice' else '#eef5fb', 60 + len(name))
    h, w = picture.shape[:2]
    sheet = Sheet(w, h)
    x, y = sheet.grid()
    turns = np.linspace(-1.02, 1.02, 60)
    top = np.stack([cx + radius * 1.015 * np.sin(turns), cy - radius * 1.03 * np.cos(turns) - 3 * np.cos(turns * 9)], 1)
    rng = np.random.default_rng(len(name) + 7)
    drops = np.array([(cx + radius * np.sin(t) * .99, cy - radius * np.cos(t) * (.80 + .10 * abs(t)) + rng.uniform(-3, 13) * np.cos(t)) for t in np.linspace(.98, -.98, 11)])
    snow = np.vstack([top, curve(drops, 60)])
    # The cap of the globe stays in front of the snow.
    middle = np.exp(-((x - cx) / (radius * .27)) ** 4)
    o.shaded(sheet, sheet.mask(snow) * (1 - middle * smooth(cy - radius * .84, cy - radius * .90, y)), .92 - .5 * np.clip((y - (cy - radius)) / (radius * .42), 0, 1) - .10 * (x - cx) / radius + .05 * noise(*x.shape, 14, 5, 2, 2), SNOW, 9, .03)
    layer = sheet.picture()
    alpha = layer[..., 3:] + picture[..., 3:] * (1 - layer[..., 3:])
    color = (layer[..., :3] * layer[..., 3:] + picture[..., :3] * picture[..., 3:] * (1 - layer[..., 3:])) / np.maximum(alpha, 1e-4)
    return np.concatenate([color, alpha], 2)


def branch(width=1100, height=300):
    """Two snowy boughs that meet in the middle."""
    picture, _ = forest.snowy_bough(640, 230, forest.SNOWGREEN, 91, .10, 28, 3.2, .8)
    h, w = picture.shape[:2]
    page = np.zeros((height, width, 4), np.float32)
    for part, left in ((picture[:, ::-1], 0), (picture, width - w)):
        area = page[:min(h, height), left:left + w]
        part = part[:area.shape[0], :area.shape[1]]
        alpha = part[..., 3:] + area[..., 3:] * (1 - part[..., 3:])
        area[..., :3] = (part[..., :3] * part[..., 3:] + area[..., :3] * area[..., 3:] * (1 - part[..., 3:])) / np.maximum(alpha, 1e-4)
        area[..., 3:] = alpha
    return page


def write(name, page):
    """Only PNG: they are small, and the style sheet cannot ask what the browser knows."""
    folder = os.path.join(ASSETS, 'menu')
    pack.write(folder, name, page)
    os.remove(os.path.join(folder, name + '.webp'))


if __name__ == '__main__':
    for name in BALLS:
        write(name, ball(name))
    write('branch', branch())
