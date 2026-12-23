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


def lantern(width, seed=8):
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
    shaded(sheet, sheet.mask(glass), 1.04 - .74 * heat, ('#7a3a12', '#c97a24', '#f3b849', '#ffe394', '#fffbe0'), seed, .05)
    candle = np.array([(-.10, 1.14), (.10, 1.14), (.105, 1.42), (-.105, 1.42)]) * w + (cx, 0)
    shaded(sheet, sheet.mask(candle), .92 - .9 * (y / w - 1.14) - .6 * (x - cx) / w, ('#b98a55', '#e9c996', '#fff3d6'), seed + 1, .04)
    flame = curve(np.array([(0, .84), (.055, .98), (.05, 1.07), (0, 1.12), (-.05, 1.07), (-.055, .98), (0, .84)]) * w + (cx, 0), 40)
    sheet.lay(hexa('#fffef2'), sheet.mask(flame))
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
