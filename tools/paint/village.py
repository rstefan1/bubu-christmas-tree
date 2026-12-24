"""The last tree stands in the middle of the village. The same village twice: dark, and with every window lit."""
import cv2
import numpy as np

from brush import Sheet, curve, glow, hexa, mix, noise, oval, smooth
from forest import far_fir
from ornaments import outline, rect, shaded

SNOW = ('#2c3f72', '#5570a8', '#93addb', '#d3e0f4', '#ffffff')
WALLS = (('#2e1a12', '#5c3622', '#8d5a38', '#b98656'), ('#3c3440', '#6e6070', '#a4949c', '#d4c6c4'), ('#26303e', '#44586c', '#6c869a', '#a2b8c4'), ('#40201c', '#743a30', '#a45a48', '#cc8a70'))
WOOD = ('#20130c', '#432818', '#6e4428', '#9c6a42')


def house(sheet, x, y, w, kind, lights):
    """A small house on y with snow on its roof; the places of its windows go to `lights`."""
    gx, gy = sheet.grid()
    h, roof = w * .50, w * .46
    walls = rect(x, y - h, x + w, y)
    shaded(sheet, sheet.mask(walls), .50 - .28 * (gx - x) / w, WALLS[kind % 4], kind + 3, .06)
    gable = np.array([(x - w * .10, y - h + w * .03), (x + w * .12, y - h - roof), (x + w * .88, y - h - roof), (x + w * 1.10, y - h + w * .03)])
    shaded(sheet, sheet.mask(gable), .74 - .30 * (gx - x) / w - .22 * (gy - y + h + roof) / roof, SNOW, kind + 5, .06)
    edge = np.linspace(x - w * .10, x + w * 1.10, 30)
    drip = np.vstack([np.stack([edge, np.full(30, y - h - w * .01)], 1), np.stack([edge[::-1], y - h + w * (.045 + .022 * np.abs(np.sin(np.arange(30) * 1.3 + kind)))], 1)])
    shaded(sheet, sheet.mask(drip), .80, SNOW, kind + 6, .04)
    chimney = rect(x + w * .66, y - h - roof * 1.30, x + w * .78, y - h - roof * .72)
    shaded(sheet, sheet.mask(chimney), .5, WALLS[3], kind + 7), sheet.poly(oval(x + w * .72, y - h - roof * 1.30, w * .085, w * .035, 14), hexa(SNOW[3]))
    door = rect(x + w * .42, y - h * .66, x + w * .58, y)
    shaded(sheet, sheet.mask(door), .45, WOOD, kind + 8)
    for px in (.10, .68):
        frame = rect(x + w * px, y - h * .70, x + w * (px + .22), y - h * .26)
        sheet.poly(frame, hexa(SNOW[3]), False)
        lights.append((x + w * (px + .02), y - h * .67, x + w * (px + .20), y - h * .29))
    snow = curve(np.array([(-.14, .02), (.0, -.05), (.3, -.02), (.5, .01), (.75, -.04), (1.12, .02), (1.0, .08), (0, .08), (-.14, .02)]) * w + (x, y), 40)
    sheet.poly(snow, hexa(SNOW[3]))


def church(sheet, x, y, w, lights):
    """A wooden church with a tall pointed tower."""
    gx, gy = sheet.grid()
    shaded(sheet, sheet.mask(rect(x, y - w * .52, x + w * 1.5, y)), .55 + .07 * np.cos(gy / 5) - .2 * (gx - x) / w / 1.5, WOOD, 31, .08)
    roof = np.array([(x - w * .14, y - w * .46), (x + w * .16, y - w * 1.04), (x + w * 1.36, y - w * 1.04), (x + w * 1.66, y - w * .46)])
    shaded(sheet, sheet.mask(roof), .74 - .2 * (gy - y + w * 1.04) / (w * .6), SNOW, 32, .05)
    tower = rect(x + w * .14, y - w * 1.42, x + w * .58, y - w * .90)
    shaded(sheet, sheet.mask(tower), .58 - .5 * (gx - x - w * .3) / w, WOOD, 33, .08)
    spire = np.array([(x + w * .04, y - w * 1.38), (x + w * .26, y - w * 1.70), (x + w * .36, y - w * 2.70), (x + w * .46, y - w * 1.70), (x + w * .68, y - w * 1.38)])
    shaded(sheet, sheet.mask(spire), .72 - 1.1 * (gx - x - w * .36) / w, SNOW, 34, .05)
    cx, top = x + w * .36, y - w * 2.70
    for a, b in (((cx, top + 6), (cx, top - w * .26)), ((cx - w * .075, top - w * .16), (cx + w * .075, top - w * .16))):
        sheet.line([a, b], hexa('#e8b952'), w * .035)
    arch = np.vstack([oval(cx, y - w * 1.18, w * .085, w * .10, 20, np.pi, 2 * np.pi), [(cx + w * .085, y - w * 1.02), (cx - w * .085, y - w * 1.02)]])
    sheet.poly(arch, hexa('#141a34'), False)
    lights.append((cx - w * .06, y - w * 1.20, cx + w * .06, y - w * 1.04))
    for px in (.18, .58, .98):
        frame = rect(x + w * px, y - w * .38, x + w * (px + .20), y - w * .12)
        sheet.poly(frame, hexa(SNOW[3]), False)
        lights.append((x + w * (px + .025), y - w * .36, x + w * (px + .175), y - w * .14))
    sheet.poly(curve(np.array([(-.2, .03), (.2, -.04), (.8, .01), (1.3, -.04), (1.75, .03), (1.5, .10), (0, .10), (-.2, .03)]) * w + (x, y), 40), hexa(SNOW[3]))


def square(lit=False, width=1300, height=1500, seed=1201):
    sheet = Sheet(width, height, 1)
    x, y = sheet.grid()
    t = np.clip(y / height / .60 + noise(height, width, 260, seed, 3.5, 4) * .06, 0, 1)
    tones = ('#0d1840', '#27407e', '#6a78b4') if lit else ('#060b20', '#101c42', '#26365e')
    sheet.lay(mix(mix(hexa(tones[0]), hexa(tones[1]), smooth(0, .6, t)[..., None]), hexa(tones[2]), smooth(.5, 1, t)[..., None]), np.ones_like(x))
    rng = np.random.default_rng(seed)
    for _ in range(190):
        r = rng.uniform(.8, 2.6) * (1.25 if lit else .9)
        sheet.poly(oval(rng.uniform(0, width), rng.uniform(0, height * .50), r, r, 10), hexa('#fff3d2' if lit else '#8a96bc'))
    for k, (base, high, near, far) in enumerate(((.53, .06, '#1f3060', '#40558c'), (.60, .04, '#34487e', '#5f78ae'))):
        line = height * (base - high * np.sin(x[0] / width * (4.4 + 2 * k) + 1.7 * k + .4))
        sheet.lay(mix(hexa(far), hexa(near), smooth(0, 170, y - line)[..., None]), smooth(line - 1, line + 1, y))
    for k in range(26):
        px = width * (k + rng.uniform(-.3, .3)) / 25
        far_fir(sheet, px, height * (.60 - .02 * np.sin(k)) + 14, rng.uniform(70, 130), hexa('#152a48'), hexa('#6c86b8'), rng)
    lights = []

    def ground(level, near, far, seed_):
        line = height * level + 12 * np.sin(x[0] / 130 + seed_) + 7 * np.sin(x[0] / 53 + seed_ * 2)
        sheet.lay(mix(hexa(far), hexa(near), smooth(0, 180, y - line)[..., None]), smooth(line - 2, line + 2, y))
    ground(.625, '#5570a8', '#a4badf', 1)
    church(sheet, width * .60, height * .665, 104, lights)
    for px, py, w, kind in ((.04, .665, 96, 0), (.18, .652, 84, 2), (.32, .662, 90, 1), (.46, .650, 76, 3), (.86, .660, 92, 1)):
        house(sheet, width * px, height * py, w, kind, lights)
    ground(.700, '#6a84b8', '#b8cbe8', 2)
    for px, py, w, kind in ((-.03, .760, 150, 3), (.15, .745, 132, 1), (.72, .748, 136, 0), (.88, .765, 160, 2)):
        house(sheet, width * px, height * py, w, kind, lights)
    for px, py, tall in ((.115, .775, 190), (.70, .775, 170), (.30, .77, 150), (.60, .752, 130)):
        far_fir(sheet, width * px, height * py, tall, hexa('#143248'), hexa('#cfdcf2'), rng)
    ground(.800, '#5f79b0', '#c6d6ee', 3)
    # A path to the tree, and lamps along it.
    for side in (-1, 1):
        for k, (off, py, tall) in enumerate(((.17, .84, 120), (.27, .90, 160))):
            px = width * (.5 + side * off)
            sheet.line([(px, height * py), (px, height * py - tall)], hexa('#141420'), 9), sheet.line([(px - 2, height * py), (px - 2, height * py - tall)], hexa('#4a4c60'), 3)
            lamp = np.array([(-13, -34), (13, -34), (10, 0), (-10, 0)]) + (px, height * py - tall)
            sheet.poly(lamp, hexa('#2a3150'), False)
            sheet.poly(np.array([(-18, -34), (18, -34), (0, -54)]) + (px, height * py - tall), hexa('#eef4fc'), False)
            lights.append((px - 9, height * py - tall - 31, px + 9, height * py - tall - 3))
    pane = Sheet(width, height, 1)
    for x0, y0, x1, y1 in lights:
        sheet.poly(rect(x0, y0, x1, y1), hexa('#ffd36e' if lit else '#1a2444'), False)
        if lit:
            sheet.poly(rect(x0 + (x1 - x0) * .2, y0 + (y1 - y0) * .35, x1 - (x1 - x0) * .2, y1), hexa('#fff2be'), False)
        if x1 - x0 > 9:
            sheet.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], hexa('#5a3a20'), 2), sheet.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], hexa('#5a3a20'), 2)
    picture = cv2.GaussianBlur(sheet.picture()[..., :3], (0, 0), 1.3)
    if lit:
        for x0, y0, x1, y1 in lights:
            wide = (x1 - x0)
            glow(picture, (x0 + x1) / 2, (y0 + y1) / 2, 60 + wide * 3.4, hexa('#ffae48'), .50), glow(picture, (x0 + x1) / 2, y1 + wide * 2, 40 + wide * 2.4, hexa('#ffbe60'), .30)
        glow(picture, width * .5, height * .42, width * .66, hexa('#ffd890'), .42)
        return np.clip(picture, 0, 1)
    return np.clip(picture, 0, 1) * np.array([.66, .70, .84], np.float32)
