"""Paper, brushes and light for the pictures of the game.

Every picture is painted on a Sheet twice as large as needed, without soft edges, then made smaller:
the edges come out smooth and the colours do not mix with the empty paper. Colours are 0..1 sRGB,
points are in pixels of the finished picture.
"""
import cv2
import numpy as np

FINE = 2        # how many times larger the sheet is than the finished picture
SHIFT = 4       # fractional bits of the points given to OpenCV


def hexa(text):
    return np.array([int(text[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def mix(a, b, t):
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def noise(height, width, cell, seed, stretch=1.0, octaves=4):
    """Soft noise around 0 (about -1..1); `stretch` > 1 draws it out sideways, like brush marks."""
    rng = np.random.default_rng(seed)
    total, weight, sum_ = np.zeros((height, width), np.float32), 1.0, 0.0
    for _ in range(octaves):
        rows, columns = max(2, int(height / cell) + 2), max(2, int(width / (cell * stretch)) + 2)
        small = rng.normal(0, 1, (rows, columns)).astype(np.float32)
        total += weight * cv2.resize(small, (width, height), interpolation=cv2.INTER_CUBIC)
        sum_ += weight ** 2
        weight, cell = weight * .55, max(1.5, cell / 2)
    return total / np.sqrt(sum_) * .6


def grain(height, width, seed, strength=.03):
    """The fine tooth of the paper."""
    rng = np.random.default_rng(seed)
    dots = rng.normal(0, 1, (height, width)).astype(np.float32)
    return (cv2.GaussianBlur(dots, (0, 0), .8) * 1.9 * strength)[..., None]


class Sheet:
    """Straight colours in `rgb`, how much paint there is in `alpha`."""

    def __init__(self, width, height, fine=FINE):
        self.width, self.height, self.fine = int(width), int(height), fine
        shape = (self.height * fine, self.width * fine)
        self.rgb = np.zeros((*shape, 3), np.float32)
        self.alpha = np.zeros(shape, np.float32)

    def fixed(self, points):
        return np.round(np.asarray(points, np.float64) * self.fine * (1 << SHIFT)).astype(np.int32)

    def poly(self, points, color, convex=True):
        corners = self.fixed(points)
        fill = cv2.fillConvexPoly if convex else (lambda image, p, c, line, shift: cv2.fillPoly(image, [p], c, line, shift))
        fill(self.rgb, corners, tuple(float(c) for c in color), cv2.LINE_8, SHIFT)
        fill(self.alpha, corners, 1.0, cv2.LINE_8, SHIFT)

    def line(self, points, color, start, end=None):
        """A stroke whose width goes from `start` to `end`."""
        points = np.asarray(points, np.float64)
        end = start if end is None else end
        along = np.gradient(points, axis=0)
        across = np.stack([-along[:, 1], along[:, 0]], 1) / np.maximum(np.hypot(*along.T), 1e-6)[:, None]
        half = np.linspace(start, end, len(points))[:, None] / 2
        self.poly(np.concatenate([points + across * half, (points - across * half)[::-1]]), color, False)

    def mask(self, points):
        """The inside of a shape, soft edged, at the size of the sheet."""
        image = np.zeros(self.alpha.shape, np.uint8)
        cv2.fillPoly(image, [self.fixed(points)], 255, cv2.LINE_AA, SHIFT)
        return image.astype(np.float32) / 255

    def lay(self, color, mask, area=np.s_[:, :]):
        """Paint a colour (one, or a picture as large as the mask) through a mask, on a part of the sheet."""
        mask = mask[..., None]
        old = self.alpha[area][..., None]
        total = mask + old * (1 - mask)
        mixed = (np.asarray(color, np.float32) * mask + self.rgb[area] * old * (1 - mask)) / np.maximum(total, 1e-4)
        self.rgb[area] = np.where(total > 1e-4, mixed, self.rgb[area])
        self.alpha[area] = total[..., 0]

    def grid(self):
        """x and y of every pixel, in finished pixels."""
        y, x = np.mgrid[0:self.alpha.shape[0], 0:self.alpha.shape[1]].astype(np.float32)
        return (x + .5) / self.fine, (y + .5) / self.fine

    def picture(self):
        """The finished picture: RGBA, 0..1, straight colours."""
        size = (self.width, self.height)
        full = np.dstack([self.rgb * self.alpha[..., None], self.alpha])
        small = cv2.resize(full, size, interpolation=cv2.INTER_AREA)
        small[..., :3] = np.where(small[..., 3:] > 1e-3, small[..., :3] / np.maximum(small[..., 3:], 1e-3), 0)
        return np.clip(small, 0, 1)


def curve(points, count=40):
    """A smooth line through the points (Catmull-Rom)."""
    p = np.asarray(points, np.float64)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, len(p) - 3 - 1e-9, count)
    k = t.astype(int)
    f = (t - k)[:, None]
    a, b, c, d = p[k], p[k + 1], p[k + 2], p[k + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def oval(x, y, rx, ry, count=72, start=0, stop=2 * np.pi):
    a = np.linspace(start, stop, count, endpoint=abs(stop - start) < 6.28)
    return np.stack([x + np.cos(a) * rx, y + np.sin(a) * ry], 1)


def put(canvas, picture, x, y, scale=1.0, turn=0.0, anchor=(0.0, 0.0), flip=False, tint=None, opacity=1.0, blur=0.0):
    """Lay a finished picture on an RGB canvas, with `anchor` (in its own pixels) at x, y."""
    if flip:
        picture, anchor = picture[:, ::-1], (picture.shape[1] - anchor[0], anchor[1])
    a = np.radians(turn)
    m = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) * scale
    height, width = picture.shape[:2]
    corners = (np.array([[0, 0], [width, 0], [width, height], [0, height]]) - anchor) @ m.T + (x, y)
    low = np.floor(corners.min(0) - 2 - 3 * blur).astype(int)
    high = np.ceil(corners.max(0) + 2 + 3 * blur).astype(int)
    low, high = np.maximum(low, 0), np.minimum(high, (canvas.shape[1], canvas.shape[0]))
    if (high <= low).any():
        return
    move = np.hstack([m, (np.array([x, y]) - m @ np.array(anchor) - low)[:, None]])
    ready = np.dstack([picture[..., :3] * picture[..., 3:], picture[..., 3]]).astype(np.float32)
    if scale < .6:
        ready = cv2.GaussianBlur(ready, (0, 0), .35 / scale)
    part = cv2.warpAffine(ready, move, tuple(int(v) for v in high - low), flags=cv2.INTER_LINEAR)
    if blur:
        part = cv2.GaussianBlur(part, (0, 0), blur)
    color, cover = part[..., :3], part[..., 3:] * opacity
    if tint is not None:
        color = color * np.asarray(tint, np.float32)
    area = canvas[low[1]:high[1], low[0]:high[0]]
    area[:] = area * (1 - cover) + color * opacity


def glow(canvas, x, y, radius, color, strength=1.0):
    """Light that is added to what is already there, as the additive sprites of the game."""
    r = int(radius)
    x0, x1, y0, y1 = max(0, int(x) - r), min(canvas.shape[1], int(x) + r), max(0, int(y) - r), min(canvas.shape[0], int(y) + r)
    if x1 <= x0 or y1 <= y0:
        return
    v, u = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    far = np.clip(1 - np.hypot(u - x, v - y) / radius, 0, 1)
    light = (far ** 2.6 * .75 + far ** 9 * .6)[..., None] * strength * np.asarray(color, np.float32)
    area = canvas[y0:y1, x0:x1]
    area[:] = 1 - (1 - np.clip(area, 0, 1)) * (1 - np.clip(light, 0, 1))


def save(path, picture):
    data = np.clip(picture * 255 + .5, 0, 255).astype(np.uint8)
    code = cv2.COLOR_RGBA2BGRA if data.shape[2] == 4 else cv2.COLOR_RGB2BGR
    cv2.imwrite(path, cv2.cvtColor(data, code))


def load(path):
    data = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    return data[..., [2, 1, 0, 3]] if data.shape[2] == 4 else data[..., ::-1]
