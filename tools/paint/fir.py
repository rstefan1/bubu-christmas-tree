"""Fir branches, painted needle by needle."""
import numpy as np

from brush import Sheet, curve, hexa, mix, noise, smooth

# From the shadow under the twigs to the needles that catch the light.
BLUE = dict(deep='#0d2230', dark='#173a49', mid='#28596a', light='#4a8197', tip='#86b3bf', bark='#33261f', barklight='#6d5140')
GREEN = dict(deep='#10261f', dark='#1b4038', mid='#2f5c50', light='#55856c', tip='#98b387', bark='#33261f', barklight='#6d5140')
NIGHT = dict(deep='#081420', dark='#0e202d', mid='#15303e', light='#20434f', tip='#2f5a64', bark='#141015', barklight='#2b211f')


def colors(palette):
    return {name: hexa(value) for name, value in palette.items()}


def needles(sheet, stem, length, width, inks, rng, spacing, spread, count_share=1.0, lift=0.0):
    """Needles on both sides of a stem, longest near its middle, pointing towards the tip."""
    steps = np.diff(stem, axis=0)
    far = np.concatenate([[0], np.cumsum(np.hypot(*steps.T))])
    total = far[-1]
    places = np.arange(0, total, spacing)
    places = places[rng.random(len(places)) < count_share]
    rng.shuffle(places)
    for place in places:
        for side in (-1, 1):
            here = float(np.clip(place + rng.uniform(-1, 1) * spacing, 0, total))
            t = here / total
            x, y = np.interp(here, far, stem[:, 0]), np.interp(here, far, stem[:, 1])
            k = max(min(int(np.searchsorted(far, here)), len(steps)) - 1, 0)
            way = np.arctan2(steps[k][1], steps[k][0])
            size = length * (.55 + .55 * np.sin(np.pi * min(1, .22 + t * .72))) * rng.uniform(.62, 1.2)
            angle = way + side * np.radians(spread * (1 - .45 * t) + rng.normal(0, 9))
            ux, uy = np.cos(angle), np.sin(angle)
            bend = side * -.1 * size
            w = width * rng.uniform(.8, 1.2)
            # Seen from above, the needles whose back is towards the sky are lighter.
            sky = np.clip(.5 - .5 * np.sin(angle) * 1 + lift + rng.normal(0, .14), 0, .999)
            ink = inks[int(sky * len(inks))]
            tip = (x + ux * size - uy * bend, y + uy * size + ux * bend)
            mid = (x + ux * size * .45, y + uy * size * .45)
            sheet.poly([(x - uy * w * .3, y + ux * w * .3), (mid[0] - uy * w * .55, mid[1] + ux * w * .55), tip,
                        (mid[0] + uy * w * .55, mid[1] - ux * w * .55), (x + uy * w * .3, y - ux * w * .3)], ink * rng.uniform(.93, 1.07))


def twig(sheet, stem, length, width, tone, rng, light):
    """One twig: a dark bed, the body, then the needles that catch the light."""
    bed = [tone['deep'], tone['deep'], tone['dark']]
    body = [tone['dark'], mix(tone['dark'], tone['mid'], .6), tone['mid'], mix(tone['mid'], tone['light'], .45)]
    top = [tone['mid'], mix(tone['mid'], tone['light'], .6), tone['light'], mix(tone['light'], tone['tip'], .6), tone['tip']]
    needles(sheet, stem + (0, length * .16), length * 1.08, width * 1.25, bed, rng, width * 1.0, 44)
    needles(sheet, stem, length, width * 1.05, body, rng, width * 1.15, 40)
    sheet.line(stem, mix(tone['bark'], tone['barklight'], .3), width * .9, width * .4)
    needles(sheet, stem, length * .86, width * .72, top, rng, width * 1.5, 36, light * .8, -.16 + .3 * light)


def bough(length=700, height=360, palette=BLUE, seed=1, sag=.12, needle=30, width=3.4, light=.75, density=1.0, bare=.05):
    """A branch that grows to the right from its foot. Returns the picture and the foot's place in it."""
    rng = np.random.default_rng(seed)
    tone = colors(palette)
    pad = needle * 2
    sheet = Sheet(length + pad * 2, height + pad * 2)
    foot = np.array([pad, pad + height * .40])
    ends = [foot, foot + (length * .33, length * sag * .55), foot + (length * .68, length * sag * .75), foot + (length * .97, length * sag * .25)]
    stem = curve(ends, 60)
    sheet.line(stem, tone['bark'], length * .024, length * .007)
    twigs = []
    count = int(length / 33 * density)
    for i in range(count):
        t = bare + (1 - bare) * (i + rng.uniform(-.3, .3)) / count
        t = float(np.clip(t, bare * .5, .985))
        at = stem[int(t * 59)]
        side = -1 if i % 2 else 1
        reach = height * (.62 * (1 - t) ** .8 + .17) * rng.uniform(.62, 1.15)
        angle = np.radians(side * (43 - 22 * t) + rng.normal(0, 8)) + (.12 if side > 0 else .04)
        end = at + reach * np.array([np.cos(angle) * 1.3, np.sin(angle) * .78])
        middle = (at + end) / 2 + (0, reach * (.05 if side > 0 else -.02))
        twigs.append((side, t, curve([at, middle, end], 14), reach))
    # The lower side lies behind, the upper one in front; on each, the foot first.
    twigs.sort(key=lambda item: (-item[0], item[1]))
    for side, t, line, reach in twigs:
        here = light * (1.0 if side < 0 else .62)
        size = needle * (.72 + .28 * (1 - t))
        for part in (.35, .55, .74):
            if reach > needle * 1.9:
                at = line[int(part * 13)]
                way = np.arctan2(*(line[-1] - line[0])[::-1])
                for s in (-1, 1):
                    a = way + s * np.radians(36 + rng.normal(0, 5))
                    far = reach * (1 - part) * .75
                    end = at + far * np.array([np.cos(a), np.sin(a) * .85])
                    twig(sheet, curve([at, (at + end) / 2, end], 8), size * .82, width * .92, tone, rng, here * .85)
        twig(sheet, line, size, width, tone, rng, here)
    front = stem[int(60 * bare):]
    sheet.line(front, tone['bark'], length * .017, length * .005)
    sheet.line(front - (0, length * .0035), tone['barklight'], length * .006, length * .002)
    twig(sheet, stem[34:], needle * .9, width, tone, rng, light)
    picture = sheet.picture()
    h, w = picture.shape[:2]
    wash = noise(h, w, 70, seed + 90)[..., None] * .10 + noise(h, w, 5, seed + 91, 1.6, 2)[..., None] * .05
    picture[..., :3] = np.clip(picture[..., :3] * (1 + wash), 0, 1)
    return picture, tuple(foot)


def trunk(width, height, seed=5, palette=BLUE, light=.5):
    """A straight piece of the trunk; it can stand on top of itself."""
    tone = colors(palette)
    sheet = Sheet(width, height)
    x, y = sheet.grid()
    u = x / width * 2 - 1
    h, w = sheet.alpha.shape
    bark = noise(w, h, 26, seed, 7, 4).T
    crack = smooth(.05, .5, np.abs(noise(w, h, 34, seed + 1, 9, 3).T))
    shade = np.clip(1.05 - .75 * (u + .28) ** 2, .15, 1)
    color = mix(tone['bark'], tone['barklight'], np.clip(shade * (.45 + .5 * light) + bark * .28, 0, 1)[..., None])
    color = color * (.45 + .55 * crack)[..., None]
    edge = noise(w, h, 40, seed + 2, 4, 2).T * .05
    sheet.lay(color, smooth(1.0, .95, np.abs(u) + edge))
    return sheet.picture()


def limb(length=760, palette=GREEN, seed=41, light=.75):
    """A thick branch to walk on. Returns the picture and the middle of its upper side."""
    rng = np.random.default_rng(seed)
    tone = colors(palette)
    thick, pad = 40, 220
    sheet = Sheet(length + pad * 2, 330)
    top = 96
    span = np.linspace(0, 1, 60)
    upper = np.stack([pad + length * span, top + 3 * np.sin(span * 9) + 26 * np.abs(span * 2 - 1) ** 6], 1)
    # Behind the wood: short twigs that look up a little; below it: longer ones.
    def row(count, low, high, reach, here, start):
        places = np.linspace(.02, .98, count) + rng.normal(0, .012, count)
        rng.shuffle(places)
        for t in places:
            t = float(np.clip(t, 0, 1))
            at = np.array([pad + length * t, top + start])
            way = np.radians(rng.uniform(low, high))
            way = np.pi - way if t < .5 else way
            far = reach * rng.uniform(.7, 1.15)
            end = at + far * np.array([np.cos(way), np.sin(way)])
            twig(sheet, curve([at, (at + end) / 2 + (0, far * .05), end], 12), 27, 3.2, tone, rng, here)
    row(26, -46, -18, 62, light * .8, 12)
    row(34, 24, 74, 150, light * .55, thick * .6)
    row(22, 8, 40, 110, light * .9, thick * .7)
    h, w = sheet.alpha.shape
    x, y = sheet.grid()
    body = np.concatenate([upper, (upper + (0, 1) * (thick * (1 - .45 * np.abs(span * 2 - 1) ** 3))[:, None])[::-1]])
    depth = (y - top) / thick
    bark = noise(h, w, 15, seed + 1, 8, 4)
    color = mix(hexa('#8a6448'), hexa('#2c1d16'), np.clip(depth * .95 + bark * .28, 0, 1)[..., None])
    color = mix(color, hexa('#d8ac78'), (smooth(.26, .06, depth) * (.62 + .3 * bark))[..., None])
    sheet.lay(np.clip(color, 0, 1), sheet.mask(body))
    for t, turn in ((0, 1), (1, -1)):
        d = np.hypot((x - pad - length * t) / 9, (y - top - 42) / 13)
        sheet.lay(mix(hexa('#d3a878'), hexa('#8a5f40'), (.5 + .5 * np.cos(d * 9))[..., None]), smooth(1.05, .95, d))
    row(9, 20, 60, 74, light, thick * .85)
    return sheet.picture(), (pad + length / 2, top)
