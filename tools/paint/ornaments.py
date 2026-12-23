"""The ornaments of the first tree: painted glass, bows, a bell, a lantern, a string of coloured lights."""
import numpy as np

from brush import Sheet, curve, grain, hexa, mix, noise, oval, smooth

GOLD = dict(dark='#6e3d12', mid='#c98a2b', light='#f3c961', shine='#fff0b8')


def shaded(sheet, mask, light, tones, seed, rough=.10, tooth=.035):
    """Paint a mask with a ramp of colours: brush marks break the borders between them."""
    rows, columns = np.flatnonzero(mask.max(1) > 0), np.flatnonzero(mask.max(0) > 0)
    if not len(rows):
        return
    # Only the box around the mask is worked on: a small thing on a large sheet costs little.
    area = np.s_[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]
    mask, light = mask[area], np.broadcast_to(light, mask.shape)[area]
    h, w = mask.shape
    value = np.clip(light + noise(h, w, 34, seed, 2.2, 4) * rough, 0, .9999)
    stops = np.stack([hexa(tone) for tone in tones])
    place = value * (len(stops) - 1)
    low = place.astype(int)
    part = smooth(.12, .88, place - low)[..., None]
    color = stops[low] * (1 - part) + stops[np.minimum(low + 1, len(stops) - 1)] * part
    sheet.lay(np.clip(color + grain(h, w, seed + 7, tooth), 0, 1), mask, area)


def loop(sheet, x, y, radius, thick, tones=GOLD):
    """A ring of brass seen from the front."""
    gx, gy = sheet.grid()
    far = np.hypot(gx - x, gy - y)
    ring = smooth(radius + .6, radius - .6, far) * smooth(radius - thick - .6, radius - thick + .6, far)
    turn = np.arctan2(gy - y, gx - x)
    lit = .5 + .42 * np.cos(turn + 2.2) + .25 * (1 - np.abs(far - radius + thick * .6) / thick)
    shaded(sheet, ring, lit, (tones['dark'], tones['mid'], tones['light'], tones['shine']), 3, .03)


def globe(radius, tones, pattern=None, ink='#f6ecd8', seed=1):
    """A glass globe on its cap. Returns the picture, the middle of the globe and the ring on top."""
    pad, cap = 10, radius * .34
    size = radius * 2 + pad * 2
    sheet = Sheet(size, size + cap * 1.25)
    cx, cy = size / 2, pad + cap * 1.25 + radius
    x, y = sheet.grid()
    u, v = (x - cx) / radius, (y - cy) / radius
    far = np.hypot(u, v)
    ball = smooth(1 + .8 / radius, 1 - .8 / radius, far)
    deep = np.sqrt(np.clip(1 - far ** 2, 0, 1))
    # Lamp from the upper left, reflected light from the lower right.
    light = np.clip(-.46 * u - .56 * v + .66 * deep, -1, 1)
    lit = .20 + .62 * np.clip(light, 0, 1) ** 1.1 + .20 * smooth(.62, .98, np.hypot(u - .16, v - .16)) * smooth(0, .8, u + v)
    ring_y = cy - radius - cap * .78
    loop(sheet, cx, ring_y + cap * .02, cap * .40, cap * .13)
    shaded(sheet, ball, lit, tones, seed, .045)
    if pattern:
        paint_pattern(sheet, pattern, cx, cy, radius, ball * (.70 + .30 * smooth(.1, .6, lit)), ink, lit, seed)
    # The window in the glass, a soft sheen, and the dark edge.
    turn_u, turn_v = u * .80 - v * .60, u * .60 + v * .80
    spot = smooth(1.12, .72, np.hypot((turn_u - .10) / .20, (turn_v + .64) / .115))
    spot *= .78 + .22 * noise(*spot.shape, 9, seed + 5, 3, 2)
    sheet.lay(hexa('#fffaf0'), np.clip(spot, 0, 1) * .80 * ball)
    sheet.lay(hexa('#ffffff'), smooth(1.1, .5, np.hypot((u + .70) / .05, (v + .08) / .10)) * .55 * ball)
    sheet.lay(hexa('#ffe2b0'), smooth(.80, .97, far) * smooth(.15, .95, -(u * .6 + v * .8)) * .35 * ball)
    sheet.lay(hexa(tones[0]) * .55, smooth(.965, 1.0, far) * .55 * ball)
    # The brass cap, with a fluted edge.
    left, right, top = cx - cap * .62, cx + cap * .62, cy - radius - cap * .50
    low = cy - radius + cap * .26
    edge = [(right + cap * .1 - (right - left + cap * .2) * i / 48, low + cap * .075 * np.cos(i / 48 * np.pi * 12) + cap * .10 * np.sin(i / 48 * np.pi)) for i in range(49)]
    shape = sheet.mask(np.vstack([oval(cx, top, cap * .62, cap * .13, 24, np.pi, 2 * np.pi), edge]))
    side = (x - cx) / (cap * .7)
    flute = .10 * np.cos(side * 22)
    shaded(sheet, shape, .52 - .42 * side + flute - .30 * smooth(low - cap * .28, low + cap * .1, y), (GOLD['dark'], '#a3661f', GOLD['mid'], GOLD['light'], GOLD['shine']), seed + 2, .06)
    return sheet.picture(), (cx, cy), (cx, ring_y - cap * .3)


def paint_pattern(sheet, kind, cx, cy, radius, strength, ink, lit, seed):
    """Folk patterns, bent around the globe: `row` is a height from -1 to 1, `turn` an angle."""
    wide = Sheet(sheet.width, sheet.height, sheet.fine)
    ink = hexa(ink)

    def at(turn, row):
        turn, row = np.asarray(turn, np.float64), np.asarray(row, np.float64)
        across = np.sqrt(np.clip(1 - row ** 2, 0, 1))
        # Seen a little from above, the rows bend downwards.
        return np.stack([cx + radius * across * np.sin(turn), cy + radius * (row * .985 + .13 * across * np.cos(turn) - .065)], 1)

    def band(row, wave=0, waves=0, thick=.022, phase=0):
        turns = np.linspace(-1.5, 1.5, 160)
        wide.line(at(turns, row + wave * np.cos(turns * waves + phase)), ink, radius * thick)

    def dots(row, count, size, shift=0.0):
        for turn in (np.arange(-count, count + 1) + shift) * (np.pi / 2 / count):
            if abs(turn) < 1.42:
                middle = at([turn], [row])[0]
                wide.poly(oval(*middle, radius * size * max(.25, np.cos(turn)), radius * size, 20), ink)

    def petal(turn, row, way, long, fat):
        t = np.linspace(0, 1, 14)
        half = np.sin(np.pi * t ** .8) * fat
        ux, uy = np.cos(way), np.sin(way)
        one = at(turn + ux * long * t - uy * half, row + uy * long * t + ux * half)
        two = at(turn + ux * long * t + uy * half, row + uy * long * t - ux * half)
        wide.poly(np.concatenate([one, two[::-1]]), ink, False)

    if kind == 'flower':
        band(-.52), band(-.46, thick=.010), band(.46, thick=.010), band(.52)
        dots(-.62, 7, .020), dots(.63, 7, .020, .5)
        for turn in (-1.12, 0, 1.12):
            for k in range(8):
                petal(turn, 0, k * np.pi / 4, .30, .066)
                petal(turn, 0, k * np.pi / 4 + np.pi / 8, .16, .022)
        for turn in (-.56, .56):
            for way in (-np.pi / 2, np.pi / 2):
                petal(turn, 0, way, .20, .05)
                petal(turn, .17 * np.sign(way), way, .20, .05)
    elif kind == 'waves':
        band(-.50, .035, 14), band(-.12, .10, 7), band(.14, .10, 7, phase=np.pi), band(.52, .035, 14)
        dots(-.34, 6, .030, .5), dots(.01, 5, .042), dots(.35, 6, .030, .5), dots(-.64, 7, .018), dots(.66, 6, .018, .5)
    elif kind == 'star':
        band(-.56), band(.56), dots(-.66, 7, .018), dots(.67, 7, .018)
        for i in (-2, 0, 2):
            for k in range(8):
                petal(i * .72, 0, k * np.pi / 4 + np.pi / 8 * 0, .40 if k % 2 == 0 else .24, .050)
        for i in (-1, 1):
            for row in (-.30, 0, .30):
                petal(i * .72 - .07, row, 0, .14, .07)
    elif kind == 'edges':
        band(.55), band(.62, thick=.010), dots(.71, 7, .022, .5)
    shape = wide.alpha
    worn = np.clip(.95 + .08 * noise(*shape.shape, 7, seed + 40, 2, 2), 0, 1)
    shade = (.50 + .62 * np.clip(lit, 0, 1))[..., None]
    sheet.lay(np.clip(ink * shade, 0, 1), shape * worn * np.clip(strength, 0, 1))


def bow(width, tones=('#4a0a12', '#8f1420', '#c9242c', '#ea5047', '#ff9a80'), seed=4):
    """A satin bow with a brass bead. Returns the picture and the place of the bead."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.02)
    cx, cy = w * .56, w * .33
    x, y = sheet.grid()

    def cloth(points, lit, dark_edge=.5):
        shape = sheet.mask(points)
        shaded(sheet, shape, lit, tones, seed + len(points), .07)
        sheet.line(np.vstack([points, points[:1]]), hexa(tones[0]) * .8, w * .006)

    for side in (-1, 1):
        tail = np.array([(.03, .02), (.13, .16), (.20, .38), (.25, .60), (.19, .555), (.135, .635), (.09, .42), (.03, .22), (-.02, .06)]) * w
        tail = curve(np.vstack([tail, tail[:1]]) * (side, 1) + (cx, cy), 90)
        cloth(tail, .50 - .30 * side * ((x - cx) / w - side * .13) / .1 - .42 * smooth(.05, -.15, (cy + .10 * w - y) / w * -1))
    for side in (-1, 1):
        wing = np.array([(.0, -.035), (.10, -.13), (.27, -.24), (.42, -.23), (.475, -.07), (.455, .09), (.36, .155), (.20, .11), (.08, .055), (.0, .04)]) * w
        wing = curve(wing * (side, 1) + (cx, cy), 110)
        u, v = (x - cx) * side / w, (y - cy) / w
        fold = .16 * np.cos((v + .04 - u * .10) * 46) * smooth(.34, .05, u)
        cloth(wing, .74 - 1.6 * np.clip(v + .05, -.2, 1) - .55 * smooth(.16, .0, u) + fold - (.12 if side > 0 else 0))
        hole = curve(np.array([(.27, .02), (.40, -.05), (.452, -.015), (.43, .085), (.36, .125), (.27, .09), (.27, .02)]) * w * (side, 1) + (cx, cy), 60)
        shaded(sheet, sheet.mask(hole), .10 + .25 * smooth(.42, .27, u), tones, seed + 9, .05)
    knot = oval(cx, cy, w * .085, w * .10)
    cloth(knot, .72 - 2.2 * (y - cy) / w - 1.4 * (x - cx) / w)
    far = np.hypot(x - cx, y - cy) / (w * .058)
    shaded(sheet, smooth(1.03, .97, far), .74 - .34 * ((x - cx) + (y - cy)) / (w * .058), (GOLD['dark'], GOLD['mid'], GOLD['light'], GOLD['shine']), seed + 3, .04)
    return sheet.picture(), (cx, cy)


def bell(width, seed=6):
    """A brass sleigh bell with fir and berries on top. Returns the picture and its ring."""
    w = width
    sheet = Sheet(w * 1.16, w * 1.40)
    cx, cy, r = w * .58, w * .84, w * .48
    x, y = sheet.grid()
    u, v = (x - cx) / r, (y - cy) / r
    far = np.hypot(u, v)
    deep = np.sqrt(np.clip(1 - far ** 2, 0, 1))
    tones = ('#4d2a10', '#8f5a1e', '#cf9434', '#efc560', '#fff0b4')
    lit = .16 + .74 * np.clip(-.44 * u - .54 * v + .68 * deep, 0, 1) + .16 * smooth(.7, 1, far) * smooth(.2, .9, u + v)
    loop(sheet, cx, cy - r * 1.20, r * .22, r * .07)
    ball = smooth(1.006, .994, far)
    shaded(sheet, ball, lit - .10 * smooth(.02, .22, v) * smooth(.5, .2, v), tones, seed, .055)
    for side in (-1, 1):
        cut = curve(np.array([(.10, .94), (.22, .70), (.42, .46)]) * (side, 1) * r + (cx, cy), 24)
        sheet.line(cut, hexa('#2a1408'), r * .07)
        sheet.lay(hexa('#2a1408'), smooth(1.05, .95, np.hypot(u - side * .44, v - .42) / .125) * ball)
        sheet.lay(hexa('#f7d684'), smooth(.02, 0, np.abs(np.hypot(u - side * .44, v - .42) - .145)) * smooth(.1, -.1, (v - .42) * -1) * .8 * ball)
    for low, high, shade in ((.02, .15, 0), (.045, .125, .14)):
        rim = curve(np.array([(-1.02, low - .02), (-.6, low + .10), (0, low + .15), (.6, low + .10), (1.02, low - .02)]) * r + (cx, cy), 60)
        rim = np.vstack([rim, (rim + (0, (high - low) * r))[::-1]])
        shaded(sheet, sheet.mask(rim), .58 + shade - .40 * u - .5 * (v - .16), tones, seed + 1, .05)
    spot = smooth(1.1, .7, np.hypot((u * .8 - v * .6 - .04) / .20, (u * .6 + v * .8 + .60) / .10))
    sheet.lay(hexa('#fffbe6'), spot * .8 * ball)
    # Holly: three leaves on each side, then the berries.
    for turn, long in ((-160, .80), (-20, .80), (-196, .62), (16, .62), (-128, .60), (-52, .60)):
        a = np.radians(turn)
        spine = np.array([np.cos(a), np.sin(a)])
        side = np.array([-spine[1], spine[0]])
        foot = np.array([cx, cy - r * .90])
        edge = []
        for flank in (1, -1):
            steps = np.linspace(0, 1, 9)
            steps = steps if flank > 0 else steps[::-1]
            for k, t in enumerate(steps):
                bulge = .20 * np.sin(np.pi * t ** .85) * (1.18 if k % 2 else .70)
                edge.append(foot + (spine * t * long + side * flank * bulge) * r)
        edge = np.array(edge)
        across = ((x - foot[0]) * side[0] + (y - foot[1]) * side[1]) / r
        up = -1 if side[1] > 0 else 1
        shaded(sheet, sheet.mask(edge), .50 + 1.6 * across * up + .25 * (across * up > 0), ('#0f2a1e', '#1d4a30', '#37734a', '#6ba068'), seed + int(turn) % 360, .09)
        sheet.line([foot, foot + spine * r * long * .92], hexa('#8dbb7c'), r * .022, r * .006)
    for bx, by in ((-.13, -.88), (.13, -.90), (0, -1.06)):
        d = np.hypot(u - bx, v - by) / .135
        shaded(sheet, smooth(1.04, .96, d), .62 - .34 * ((u - bx) + (v - by)) / .135, ('#4a0810', '#a01420', '#dc332f', '#ff8a70'), seed + 5, .03)
        sheet.lay(hexa('#ffffff'), smooth(1.2, .4, np.hypot(u - bx + .045, v - by + .05) / .034) * .85)
    return sheet.picture(), (cx, cy - r * 1.42)


def lantern(width, seed=8, lit=True):
    """A small lantern with a burning candle: the place where the climb is remembered."""
    w = width
    sheet = Sheet(w * 1.1, w * 1.72)
    cx = w * .55
    x, y = sheet.grid()
    iron = ('#0c0f16', '#1b222d', '#323d4b', '#5e6d7b', '#a9b0ae')
    loop(sheet, cx, w * .145, w * .13, w * .042)

    def plate(points, lit, seed_):
        shaded(sheet, sheet.mask(points), lit, iron, seed_, .06)
    glass = np.array([(-.33, .58), (.33, .58), (.36, 1.42), (-.36, 1.42)]) * w + (cx, 0)
    heat = np.hypot((x - cx) / (w * .42), (y - w * 1.06) / (w * .52))
    shaded(sheet, sheet.mask(glass), 1.04 - .74 * heat, ('#7a3a12', '#c97a24', '#f3b849', '#ffe394', '#fffbe0') if lit else ('#1f2732', '#33404e', '#4d5d6b', '#76848c', '#9aa5a8'), seed, .05)
    candle = np.array([(-.10, 1.14), (.10, 1.14), (.105, 1.42), (-.105, 1.42)]) * w + (cx, 0)
    shaded(sheet, sheet.mask(candle), .92 - .9 * (y / w - 1.14) - .6 * (x - cx) / w, ('#b98a55', '#e9c996', '#fff3d6') if lit else ('#75695c', '#a89a86', '#cfc3ae'), seed + 1, .04)
    flame = curve(np.array([(0, .84), (.055, .98), (.05, 1.07), (0, 1.12), (-.05, 1.07), (-.055, .98), (0, .84)]) * w + (cx, 0), 40)
    if lit:
        sheet.lay(hexa('#fffef2'), sheet.mask(flame))
    else:
        sheet.line(np.array([(0, 1.14), (.008, 1.08)]) * w + (cx, 0), hexa('#1a1512'), w * .02)
    light = .50 - .5 * (x - cx) / w
    for bar in (-.35, -.115, .115, .35):
        top = bar * .94
        plate(np.array([(top - .018, .56), (top + .018, .56), (bar + .02, 1.43), (bar - .02, 1.43)]) * w + (cx, 0), light, seed + 2)
    plate(np.vstack([curve(np.array([(-.47, .60), (-.30, .47), (-.13, .36), (-.06, .27), (.06, .27), (.13, .36), (.30, .47), (.47, .60)]) * w + (cx, 0), 50)]), .62 - .55 * (x - cx) / w - 1.0 * (y / w - .42), seed + 3)
    plate(np.array([(-.47, .585), (.47, .585), (.45, .64), (-.45, .64)]) * w + (cx, 0), light + .1, seed + 4)
    plate(np.array([(-.41, 1.41), (.41, 1.41), (.46, 1.52), (.42, 1.60), (-.42, 1.60), (-.46, 1.52)]) * w + (cx, 0), light + .9 * (1.50 - y / w), seed + 5)
    return sheet.picture(), (cx, w * .02)


def bulb(height, tones, seed=2):
    """A coloured bulb hanging from its socket (top middle)."""
    h = height
    sheet = Sheet(h * .8, h * 1.1)
    cx = h * .4
    x, y = sheet.grid()
    drop = curve(np.array([(-.13, .28), (-.235, .50), (-.20, .74), (0, 1.02), (.20, .74), (.235, .50), (.13, .28)]) * h + (cx, 0), 60)
    d = np.hypot((x - cx) / (h * .25), (y - h * .56) / (h * .40))
    shaded(sheet, sheet.mask(drop), 1.08 - .80 * d, tones, seed, .04)
    sheet.lay(hexa('#ffffff'), smooth(1.1, .5, np.hypot((x - cx + h * .085) / (h * .045), (y - h * .46) / (h * .11))) * .8)
    socket = np.array([(-.145, .04), (.145, .04), (.155, .31), (-.155, .31)]) * h + (cx, 0)
    shaded(sheet, sheet.mask(socket), .55 - 1.4 * (x - cx) / h + .12 * np.cos(y / h * 70), ('#0c1512', '#1c2f29', '#3a564b', '#6f8a78'), seed + 1, .04)
    return sheet.picture(), (cx, h * .05)


BULBS = {
    'red': ('#7c0f16', '#d3262a', '#ff5b4c', '#ffd2c0', '#ffffff'),
    'amber': ('#8a4308', '#e08a1c', '#ffbe45', '#ffeeb6', '#ffffff'),
    'green': ('#0a4d33', '#179a64', '#4fd896', '#d2ffe2', '#ffffff'),
    'blue': ('#0d3476', '#2070cf', '#58aef6', '#d6f0ff', '#ffffff'),
    'warm': ('#a35d1c', '#f2b659', '#ffe3a4', '#fffbe8', '#ffffff'),
}


def spark(size):
    """The spark that Bubu found: a small star with soft arms."""
    sheet = Sheet(size, size)
    x, y = sheet.grid()
    u, v = np.abs(x / size * 2 - 1), np.abs(y / size * 2 - 1)
    arms = np.clip(1 - (u ** .55 + v ** .55), 0, 1)
    turn_u, turn_v = np.abs((x / size * 2 - 1) + (y / size * 2 - 1)) * .9, np.abs((x / size * 2 - 1) - (y / size * 2 - 1)) * .9
    arms = np.maximum(arms, np.clip(1 - 1.25 * (turn_u ** .6 + turn_v ** .6), 0, 1))
    core = smooth(.26, .05, np.hypot(u, v))
    body = np.clip(smooth(0, .16, arms) + core, 0, 1)
    sheet.lay(mix(hexa('#ffd05a'), hexa('#fffdf0'), np.clip(arms * 2.4 + core, 0, 1)[..., None]), body)
    return sheet.picture()


def star(size, tones=('#8a4a0e', '#dc962a', '#fbd05c', '#fff2b4')):
    """The little star given by every ornament."""
    sheet = Sheet(size, size)
    c = size / 2
    turns = np.arange(10) * np.pi / 5 - np.pi / 2
    far = np.where(np.arange(10) % 2, .23, .47) * size
    points = np.stack([c + np.cos(turns) * far, c + size * .02 + np.sin(turns) * far], 1)
    x, y = sheet.grid()
    turn = (np.arctan2(y - c, x - c) + np.pi / 2) % (np.pi * 2 / 5)
    facet = np.where(turn < np.pi / 5, .16, -.12)
    shaded(sheet, sheet.mask(points), .60 + facet - .5 * ((x - c) + (y - c)) / size, tones, 11, .04)
    sheet.line(np.vstack([points, points[:1]]), hexa('#7a3f0c'), size * .035)
    return sheet.picture()


def outline(sheet, points, color, width):
    sheet.line(np.vstack([points, points[:1]]), hexa(color), width)


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float64)


def gift(width, tones=('#3f0c1a', '#7f1f33', '#b23a48', '#d9695f'), band=('#8a5a18', '#c8922e', '#efc760', '#fff0b4'), seed=30):
    """A wrapped box with a ribbon. Returns the picture and the middle of its lid."""
    w = width
    sheet = Sheet(w * 1.1, w * 1.02)
    x, y = sheet.grid()
    cx, lid, low = w * .55, w * .30, w * .98
    body = rect(cx - w * .46, lid + w * .10, cx + w * .46, low)
    shaded(sheet, sheet.mask(body), .56 - .55 * (x - cx) / w - .25 * (y - lid) / w, tones, seed)
    for k in range(-4, 5):
        for r in range(4):
            px, py = cx + w * (.105 * k + (.052 if r % 2 else 0)), lid + w * (.20 + .15 * r)
            if abs(px - cx) < w * .42:
                sheet.poly(oval(px, py, w * .014, w * .014, 12), hexa(tones[3]) * 1.05)
    shaded(sheet, sheet.mask(rect(cx - w * .075, lid + w * .1, cx + w * .075, low)), .60 - .8 * (x - cx) / w, band, seed + 1, .06)
    shaded(sheet, sheet.mask(rect(cx - w * .50, lid, cx + w * .50, lid + w * .13)), .72 - .5 * (x - cx) / w - 1.2 * (y - lid) / w, tones, seed + 2)
    shaded(sheet, sheet.mask(rect(cx - w * .085, lid, cx + w * .085, lid + w * .13)), .74 - .8 * (x - cx) / w, band, seed + 3, .06)
    for side in (-1, 1):
        wing = curve(np.array([(0, 0), (.10, -.15), (.26, -.19), (.29, -.08), (.16, -.01), (0, 0)]) * w * (side, 1) + (cx, lid), 50)
        shaded(sheet, sheet.mask(wing), .78 + 1.6 * (lid - y - w * .1) / w - (.10 if side > 0 else 0), band, seed + 4, .07)
        outline(sheet, wing, band[0], w * .006)
    outline(sheet, body, tones[0], w * .006)
    return sheet.picture(), (cx, lid)


def house(width, seed=33):
    """A little wooden house to hang in the tree. Returns the picture, the ridge of the roof and the ring."""
    w = width
    sheet = Sheet(w * 1.12, w * 1.16)
    x, y = sheet.grid()
    cx, ridge = w * .56, w * .24
    loop(sheet, cx, w * .10, w * .075, w * .024)
    sheet.line([(cx, w * .165), (cx, w * .26)], hexa(GOLD['mid']), w * .022)
    wall = rect(cx - w * .40, w * .55, cx + w * .40, w * 1.08)
    shaded(sheet, sheet.mask(wall), .66 - .42 * (x - cx) / w - .3 * smooth(.66, .54, y / w), ('#6f5f58', '#b3a18c', '#e6d8bd', '#fbf3df'), seed)
    shaded(sheet, sheet.mask(rect(cx - w * .40, w * .98, cx + w * .40, w * 1.08)), .5 - .4 * (x - cx) / w, ('#173a5e', '#2b659a', '#5d9cc4'), seed + 1)
    for side in (-1, 1):
        px, py, s = cx + side * w * .235, w * .74, w * .085
        shaded(sheet, sheet.mask(rect(px - s, py - s, px + s, py + s * 1.1)), .95 - .3 * np.hypot(x - px, y - py) / s, ('#b8641c', '#f2b34a', '#ffe59a', '#fffbe0'), seed + 2)
        for a, b in ((rect(px - s * .09, py - s, px + s * .09, py + s * 1.1), 0), (rect(px - s, py - s * .05, px + s, py + s * .13), 0)):
            sheet.poly(a, hexa('#6b3a20'))
        outline(sheet, rect(px - s, py - s, px + s, py + s * 1.1), '#8a2b28', w * .022)
        for k in (-1, 0, 1):
            fx, fy = px + k * s * .75, py + s * 1.62
            for turn in range(5):
                a = turn * 2 * np.pi / 5 + k
                sheet.poly(oval(fx + np.cos(a) * w * .013, fy + np.sin(a) * w * .013, w * .010, w * .010, 10), hexa('#c23a34'))
            sheet.poly(oval(fx, fy, w * .008, w * .008, 8), hexa('#f0c04c'))
    door = np.vstack([oval(cx, w * .76, w * .085, w * .085, 20, np.pi, 2 * np.pi), rect(cx + w * .085, w * 1.08, cx - w * .085, w * 1.08)[:2]])
    shaded(sheet, sheet.mask(door), .60 - 1.2 * (x - cx) / w + .10 * np.cos(x / w * 160), ('#3c1f14', '#6d3a22', '#a0623a', '#c98d5c'), seed + 3)
    outline(sheet, door, '#2c150d', w * .010)
    sheet.poly(oval(cx + w * .05, w * .92, w * .011, w * .011, 12), hexa('#f0c04c'))
    roof = np.array([(cx - w * .40, ridge), (cx + w * .40, ridge), (cx + w * .53, w * .60), (cx - w * .53, w * .60)])
    shaded(sheet, sheet.mask(roof), .30 + 0 * x, ('#3f1712', '#7a2c20', '#b8492f', '#dd7448'), seed + 4)
    for r in range(6):
        t = (r + .5) / 6
        half, py = w * (.40 + .13 * t), ridge + (w * .60 - ridge) * (r + 1) / 6
        for k in range(12):
            for s in range(2):
                px = cx - half + (k + (.5 if r % 2 else 0) + .5) * half * 2 / 12
            if abs(px - cx) > half:
                continue
            tile = np.vstack([[(px - half / 12, py - w * .07), (px + half / 12, py - w * .07)], oval(px, py - w * .018, half / 12, w * .030, 12, 0, np.pi)])
            shade = .62 - .38 * (px - cx) / half - .16 * t + .10 * np.sin(k * 7.1 + r * 3.7)
            shaded(sheet, sheet.mask(tile), shade - 1.6 * (y - py + w * .03) / w, ('#4c1b14', '#8a3324', '#c75334', '#ea8656'), seed + 5 + k % 3, .06)
            outline(sheet, tile, '#451710', w * .005)
    shaded(sheet, sheet.mask(rect(cx - w * .425, ridge - w * .035, cx + w * .425, ridge + w * .03)), .7 - .5 * (x - cx) / w - 3 * (y - ridge) / w, ('#4c1b14', '#8a3324', '#c75334', '#f0a070'), seed + 9)
    return sheet.picture(), (cx, ridge - w * .035), (cx, w * .03)


def clay_house(size, seed=50):
    """A house of Nazareth: clay walls, a flat roof, stairs outside."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    clay = ('#6b4327', '#a97544', '#dbab70', '#f6d9a5')
    front = rect(w * .12, w * .38, w * .72, w * .86)
    shaded(sheet, sheet.mask(front), .78 - .5 * (x / w - .3) - .3 * (y / w - .5), clay, seed)
    side = np.array([(.72, .38), (.90, .32), (.90, .78), (.72, .86)]) * w
    shaded(sheet, sheet.mask(side), .30 - .2 * (y / w - .5), clay, seed + 1)
    upper = rect(w * .20, w * .16, w * .50, w * .38)
    shaded(sheet, sheet.mask(upper), .84 - .5 * (x / w - .3), clay, seed + 2)
    shaded(sheet, sheet.mask(np.array([(.50, .16), (.60, .13), (.60, .345), (.50, .38)]) * w), .34, clay, seed + 3)
    for a in (rect(w * .09, w * .355, w * .74, w * .405), rect(w * .17, w * .135, w * .52, w * .175)):
        shaded(sheet, sheet.mask(a), .92 - .3 * x / w, clay, seed + 4)
    door = np.vstack([oval(w * .30, w * .62, w * .075, w * .085, 20, np.pi, 2 * np.pi), [(w * .375, w * .86), (w * .225, w * .86)]])
    shaded(sheet, sheet.mask(door), .9 - .8 * np.hypot(x / w - .30, y / w - .74), ('#5a2c12', '#c9802c', '#ffd277'), seed + 5)
    for px, py, s in ((.55, .60, .05), (.35, .26, .035)):
        shaded(sheet, sheet.mask(rect(w * (px - s), w * (py - s), w * (px + s), w * (py + s))), .8, ('#5a2c12', '#e09a3c', '#ffe08e'), seed + 6)
    for part in (front, side, upper):
        outline(sheet, part, '#5a3520', w * .010)
    return sheet.picture()


def wing(size, seed=55):
    """The wing of the angel: rows of long white feathers edged with gold."""
    w = size
    sheet = Sheet(w, w)
    for row, (count, long, near, far) in enumerate(((9, .80, 28, 104), (8, .58, 24, 100), (7, .36, 18, 96))):
        for k in range(count):
            t = k / (count - 1)
            a = np.radians(near + (far - near) * t)
            reach = w * long * (1 - .38 * t)
            foot = np.array([w * (.12 + .05 * t), w * (.20 + .10 * t)])
            way = np.array([np.cos(a), np.sin(a)])
            side = np.array([-way[1], way[0]]) * w * .058
            tip = foot + way * reach
            shape = curve(np.vstack([foot - side * .5, foot + way * reach * .6 - side, tip, foot + way * reach * .6 + side, foot + side * .5, foot - side * .5]), 50)
            x, y = sheet.grid()
            across = ((x - foot[0]) * side[0] + (y - foot[1]) * side[1]) / (w * .058) ** 2
            shaded(sheet, sheet.mask(shape), .74 - .22 * across + .05 * row, ('#a08c78', '#d9cbb8', '#f6efe0', '#ffffff'), seed + k + row * 10, .05)
            sheet.line(np.vstack([shape, shape[:1]]), hexa('#c79a4a'), w * .008)
            sheet.line([foot, foot + way * reach * .9], hexa('#d8bd86'), w * .006)
    return sheet.picture()


def scroll(size, seed=57):
    """A scroll with a few lines of writing."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    paper = ('#8a6332', '#cfa765', '#f0d9a2', '#fdf2d0')
    page = curve(np.array([(.20, .20), (.50, .22), (.80, .19), (.79, .50), (.81, .80), (.50, .82), (.19, .79), (.21, .50), (.20, .20)]) * w, 90)
    shaded(sheet, sheet.mask(page), .82 - .3 * (x / w - .4) - .1 * np.cos(y / w * 9), paper, seed)
    for k in range(5):
        end = .70 if k < 4 else .52
        t = np.linspace(.30, end, 40)
        sheet.line(np.stack([t * w, (.35 + .085 * k + .006 * np.sin(t * 90 + k)) * w], 1), hexa('#7c4a24'), w * .020)
    for py in (.17, .82):
        shaded(sheet, sheet.mask(rect(w * .13, w * (py - .055), w * .87, w * (py + .055))), .75 - 5 * (y / w - py), paper, seed + 1)
        for px in (.10, .90):
            shaded(sheet, sheet.mask(oval(px * w, py * w, w * .045, w * .072)), .6 - 5 * (y / w - py), GOLD_TONES, seed + 2)
    return sheet.picture()


GOLD_TONES = (GOLD['dark'], GOLD['mid'], GOLD['light'], GOLD['shine'])


def top_star(size, lit, seed=61):
    """The star of the tree, dark or burning."""
    w = size
    sheet = Sheet(w, w)
    x, y = sheet.grid()
    c = w / 2
    turns = np.arange(16) * np.pi / 8 - np.pi / 2
    far = np.where(np.arange(16) % 2, .17, np.where(np.arange(16) % 4, .33, .49)) * w
    points = np.stack([c + np.cos(turns) * far, c + np.sin(turns) * far], 1)
    turn = (np.arctan2(y - c, x - c) + np.pi / 2) % (np.pi / 4)
    facet = np.where(turn < np.pi / 8, .17, -.13)
    tones = ('#9a5312', '#e8a22e', '#ffdc70', '#fffbe0') if lit else ('#2c2622', '#4d443c', '#756a5c', '#a09480')
    shaded(sheet, sheet.mask(points), .56 + facet - .3 * ((x - c) + (y - c)) / w + (.5 * smooth(.3, 0, np.hypot(x - c, y - c) / w) if lit else 0), tones, seed, .05)
    outline(sheet, points, tones[0], w * .010)
    return sheet.picture()


def story_globe(radius, seed=63):
    """A clear globe with golden mist, on a gilded foot: the stories are seen in it."""
    r = radius
    sheet = Sheet(r * 2.2, r * 2.55)
    cx, cy = r * 1.1, r * 1.1
    x, y = sheet.grid()
    u, v = (x - cx) / r, (y - cy) / r
    far = np.hypot(u, v)
    foot = curve(np.array([(-.42, .86), (.42, .86), (.50, 1.04), (.62, 1.20), (.74, 1.36), (-.74, 1.36), (-.62, 1.20), (-.50, 1.04), (-.42, .86)]) * r + (cx, cy), 120)
    shaded(sheet, sheet.mask(foot), .66 - .55 * u + .16 * np.cos(v * 34), GOLD_TONES, seed, .05)
    ball = smooth(1.006, .994, far)
    h, w = far.shape
    mist = noise(h, w, 90, seed + 1, 2.4, 5)
    glowing = np.clip(1.04 - .62 * far + mist * .07 + .10 * v, 0, 1)
    shaded(sheet, ball, glowing, ('#2b2146', '#6b4568', '#c47f4e', '#ffcf6e', '#fff4c8'), seed + 2, .06)
    sheet.lay(hexa('#cfe4ff'), smooth(.80, 1, far) * .50 * ball)
    spot = smooth(1.1, .7, np.hypot((u * .8 - v * .6 - .10) / .24, (u * .6 + v * .8 + .68) / .09))
    sheet.lay(hexa('#ffffff'), spot * .85 * ball)
    sheet.lay(hexa('#ffffff'), smooth(1.1, .4, np.hypot((u - .62) / .07, (v - .46) / .16)) * .4 * ball)
    return sheet.picture(), (cx, cy)


def bubble(radius):
    """The soap-like globe that helps after two falls."""
    r = radius
    sheet = Sheet(r * 2.1, r * 2.1)
    x, y = sheet.grid()
    u, v = x / r - 1.05, y / r - 1.05
    far = np.hypot(u, v)
    ball = smooth(1.006, .99, far)
    hue = np.arctan2(v, u)
    color = np.stack([.80 + .20 * np.cos(hue), .86 + .14 * np.cos(hue - 2), .92 + .08 * np.cos(hue - 4)], -1).astype(np.float32)
    sheet.lay(color, ball * (.20 + .62 * smooth(.66, 1, far)))
    sheet.lay(hexa('#ffffff'), smooth(1.1, .6, np.hypot((u * .8 - v * .6) / .2, (u * .6 + v * .8 + .66) / .09)) * .9)
    return sheet.picture()


def snowflake(size):
    """The flake that carries Bubu back to the lantern."""
    sheet = Sheet(size, size)
    c = size / 2
    for arm in range(6):
        a = arm * np.pi / 3
        way = np.array([np.sin(a), -np.cos(a)])
        for start, end, turn in ((0, .46, 0), (.18, .16, .8), (.18, .16, -.8), (.30, .12, .8), (.30, .12, -.8)):
            foot = np.array([c, c]) + way * start * size
            to = np.array([np.sin(a + turn), -np.cos(a + turn)])
            sheet.line([foot, foot + to * end * size], hexa('#eef6ff') if turn else hexa('#ffffff'), size * .040, size * .026)
    return sheet.picture()


def bird(size, up):
    """A folded paper bird, with its wings up or down."""
    s = size
    sheet = Sheet(s, s)
    def fold(points, color):
        points = np.array(points) * s
        sheet.poly(points, hexa(color), False)
        outline(sheet, points, '#b9a78c', s * .008)
    tip = .06 if up else .86
    fold([(.46, .46), (.70, .48), (.62, tip + .06)], '#d8cdb8')
    fold([(.04, .40), (.40, .44), (.52, .60), (.36, .58)], '#f4ecdb')
    fold([(.36, .44), (.78, .46), (.60, .62), (.44, .60)], '#fffaf0')
    fold([(.72, .47), (.92, .26), (.99, .33), (.90, .36), (.70, .60)], '#efe4cf')
    fold([(.36, .46), (.62, .47), (.42, tip)], '#ffffff')
    return sheet.picture()
