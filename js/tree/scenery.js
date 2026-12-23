// Everything in the tree that never moves: branches, trunk, wires, garlands, the floor.
// It is painted once on square tiles, a little before they are seen; while playing the tiles are only copied.
import { part } from '../core/assets.js';
import { random, clamp } from '../core/random.js';

const TILE = 512;             // pixels of a tile's side
const DIM = '#9aa3bd', FAR = '#c9c6dc';
const BULBS = ['red', 'amber', 'green', 'blue'];
export const BULB_LIGHT = { red: [1, 0.36, 0.3], amber: [1, 0.72, 0.28], green: [0.3, 0.85, 0.56], blue: [0.35, 0.68, 1], warm: [1, 0.72, 0.4] };

export class Scenery {
  constructor(level, pictures) {
    this.level = level;
    this.items = [];
    this.lamps = [];          // bulbs whose light the view adds: {x, y, name, phase}
    this.art = {};
    const { boughs, boughPlaces, sprites, spritePlaces, floor } = pictures;
    for (const name of Object.keys(boughPlaces)) {
      const place = boughPlaces[name];
      this.art[name] = { image: part(boughs, place), place };
      if (/^(blue|green)/.test(name)) this.art[name + '-dim'] = { image: part(boughs, place, DIM), place };
      if (/^night/.test(name)) this.art[name] = { image: part(boughs, place, FAR), place };
    }
    for (const name of Object.keys(spritePlaces)) if (/^(bulb|gift|bow)/.test(name)) this.art[name] = { image: part(sprites, spritePlaces[name]), place: spritePlaces[name] };
    this.floor = floor;
    this.shade = this.paintShade();
    this.grow();
    this.tiles = {};
  }

  paintShade() {
    const canvas = document.createElement('canvas');
    canvas.width = 128;
    canvas.height = 64;
    const pen = canvas.getContext('2d');
    pen.scale(1, 0.5);
    const dark = pen.createRadialGradient(64, 64, 0, 64, 64, 64);
    dark.addColorStop(0, 'rgba(4,8,16,.62)');
    dark.addColorStop(0.5, 'rgba(4,8,16,.30)');
    dark.addColorStop(1, 'rgba(4,8,16,0)');
    pen.fillStyle = dark;
    pen.fillRect(0, 0, 128, 128);
    return canvas;
  }

  /** A picture with its anchor at x, y. */
  add(name, x, y, scale, turn, flip) {
    const art = this.art[name], [, , w, h, ax, ay] = art.place;
    const s = scale === undefined ? 1 : scale, a = turn || 0, cos = Math.cos(a) * s, sin = Math.sin(a) * s, mirror = flip ? -1 : 1;
    const matrix = [cos * mirror, sin * mirror, -sin, cos, x, y];
    let left = Infinity, right = -Infinity, top = Infinity, low = -Infinity;
    for (const [px, py] of [[-ax, -ay], [w - ax, -ay], [w - ax, h - ay], [-ax, h - ay]]) {
      const qx = matrix[0] * px + matrix[2] * py + x, qy = matrix[1] * px + matrix[3] * py + y;
      left = Math.min(left, qx); right = Math.max(right, qx); top = Math.min(top, qy); low = Math.max(low, qy);
    }
    this.items.push({ image: art.image, matrix, ax, ay, left, right, top, low });
  }

  addPaint(left, top, right, low, paint) {
    this.items.push({ paint, left, right, top, low });
  }

  darken(x, y, rx, ry) {
    this.addPaint(x - rx, y - ry, x + rx, y + ry, pen => pen.drawImage(this.shade, x - rx, y - ry, rx * 2, ry * 2));
  }

  grow() {
    const level = this.level, next = random(level.plan.seed + 77), spread = (a, b) => a + (b - a) * next();
    const pick = list => list[Math.floor(next() * list.length)];
    const tip = -level.tip, half = up => up < level.height ? level.half(up) + 230 : (level.half(level.height) + 230) * clamp((tip - 60 - up) / (tip - level.height), 0, 1);

    // A row of branches to both sides of the trunk: the outer ones first, each hidden by the next.
    const row = (up, names, step, size, gap) => {
      const wide = half(up);
      for (const side of [-1, 1]) {
        const scale = size * clamp(wide / 820, 0.42, 1);
        const reach = 720 * scale, count = Math.max(0, Math.ceil((wide - reach) / (step * scale)));
        for (let k = count; k >= 0; k--) {
          if (k && next() < gap) continue;
          const x = 60 * scale + (k === count ? Math.max(0, wide - reach) : k * step * scale) + spread(-40, 40) * scale;
          const lean = up > level.height ? -0.30 * clamp((up - level.height) / 700, 0, 1.4) : 0;
          this.add(pick(names), side * x, -up + spread(-34, 34) - (count - k) * -6, scale * spread(0.92, 1.1), side * (spread(-0.07, 0.10) + lean), side < 0);
        }
      }
    };
    for (let up = 250; up < tip - 40; up += 205) row(up + spread(-24, 24), ['night1', 'night2'], 520, 1.06, 0.10);
    for (let up = -60; up < tip - 120; up += 480) {
      const scale = clamp(1.75 - 1.35 * up / tip, 0.3, 1.75), flip = Math.round(up / 480) % 2;
      const art = this.art.trunk;
      this.addPaint(-110 * scale, -up - 482, 110 * scale, -up, pen => {
        pen.save();
        pen.translate(0, flip ? -up - 481 : -up);
        pen.scale(1, flip ? 1 : -1);
        pen.drawImage(art.image, -105 * scale, 0, 210 * scale, 481);
        pen.restore();
      });
    }
    for (let up = 330; up < tip - 90; up += 292) row(up + spread(-30, 30), ['blue1-dim', 'blue2-dim', 'green1-dim', 'green2-dim'], 640, 0.96, 0.24);

    // Wires with small warm bulbs, one over every row.
    for (let r = 0; r < level.plan.rows; r++) {
      const up = level.plan.first + level.plan.step * r + 330, wide = half(up) - 120;
      const points = [], bends = Math.max(2, Math.round(wide * 2 / 620));
      for (let k = 0; k <= bends * 10; k++) {
        const t = k / (bends * 10);
        points.push([-wide + wide * 2 * t, -up + Math.sin(t * bends * Math.PI) * 38 + Math.sin(t * 9 + r) * 24]);
      }
      this.wire(points, '#10201d', 3.2, level.plan.bulbs, 158, 0.6, r, undefined, r);
    }

    // Lit branches: one behind every hook, so that everything hangs from something.
    const lit = ['blue1', 'green1', 'blue2', 'green2'];
    const hooks = level.ornaments.map(item => [item.hookX, item.hookY]);
    for (const wheel of level.wheels) hooks.push([wheel.x, wheel.y - 330]);
    hooks.sort((a, b) => a[1] - b[1]);
    for (const [x, y] of hooks) {
      const side = Math.abs(x) < 130 ? pick([-1, 1]) : Math.sign(x), name = pick(lit), scale = spread(0.88, 1.06);
      const length = this.art[name].place[2] * scale, foot = x - side * length * spread(0.46, 0.60);
      this.darken(x, y + 46, length * 0.55, 88);
      this.add(name, foot, y - length * 0.062 + spread(-6, 6), scale, side * spread(-0.03, 0.03), side < 0);
    }
    for (const limb of level.limbs.concat(level.shelves)) {
      const grown = limb.half / (limb.type === 'limb1' ? 372 : 342);
      this.darken(limb.x, limb.y + 80, limb.half * 1.15, 120);
      this.add(limb.type, limb.x, limb.y, grown, 0, false);
      if (limb.lantern !== undefined) this.bracket(limb.x - 205, limb.y);
    }
    level.garlands.forEach((garland, g) => {
      this.wire(garland.points, '#1d4a3c', 9, BULBS, 96, 1, g, '#c99a45');
      for (const point of [garland.points[0], garland.points[40]]) this.hoop(point[0], point[1]);
    });
    for (const train of level.trains) this.track(train);
    for (const wheel of level.wheels) this.post(wheel);
    for (const board of level.boards) this.board(board);
    for (const hoop of level.hoops) this.hook(hoop.hookX, hoop.hookY);
    for (const [x, y] of hooks) this.hook(x, y);

    // The floor, and gifts nobody can climb.
    this.addPaint(-1e5, -62, 1e5, 700, (pen, left, right) => {
      const w = this.floor.width;
      for (let x = Math.floor(left / w) * w; x < right; x += w) {
        pen.drawImage(this.floor, x, -62, w + 1, 300);
        // Tall screens see further down: the boards go on.
        for (let y = 237; y < 700; y += 88) pen.drawImage(this.floor, 0, this.floor.height - 90, w, 90, x, y, w + 1, 90);
      }
    });
    for (let k = 0; k < 16; k++) {
      const x = spread(-1900, 1900), name = pick(['gift1', 'gift2', 'gift3']);
      if (level.gifts.every(gift => Math.abs(gift.x - x) > 260)) this.stand(name, x, -34, 0.74);
    }
    for (const gift of level.gifts) this.stand(gift.type, gift.x, 4, 1, -gift.y);
  }

  stand(name, x, y, scale, up) {
    const [, , , h, , ay] = this.art[name].place;
    const size = up ? up / (h - ay) : scale;
    this.darken(x, y + 4, 170 * size, 34);
    this.add(name, x, y - (h - ay) * size, size, 0, false);
  }

  bracket(x, y) {
    this.addPaint(x - 60, y - 330, x + 90, y + 20, pen => {
      pen.lineCap = 'round';
      for (const [color, width, shift] of [['#150d0a', 15, 2], ['#5d4030', 10, 0], ['#a67c56', 3, -2]]) {
        pen.strokeStyle = color;
        pen.lineWidth = width;
        pen.beginPath();
        pen.moveTo(x + shift, y + 14);
        pen.quadraticCurveTo(x - 26 + shift, y - 190, x + 8, y - 282 + shift);
        pen.quadraticCurveTo(x + 32, y - 318 + shift, x + 66, y - 282 + shift);
        pen.stroke();
      }
    });
  }

  /** Wooden rails for a train, hung with cords from the branches above. */
  track(train) {
    const back = train.x0 - train.way * 175, front = train.x1 + train.way * 445, y = train.y + 113;
    const left = Math.min(back, front), right = Math.max(back, front);
    this.addPaint(left - 20, y - 330, right + 20, y + 60, pen => {
      pen.lineCap = 'round';
      const line = (color, width, x0, y0, x1, y1) => {
        pen.strokeStyle = color;
        pen.lineWidth = width;
        pen.beginPath();
        pen.moveTo(x0, y0);
        pen.lineTo(x1, y1);
        pen.stroke();
      };
      for (let x = left + 40; x < right; x += (right - left - 80) / Math.max(1, Math.round((right - left) / 420)) - 0.01) {
        line('#2c1a10', 7, x, y - 320, x, y + 10);
        line('#c9a566', 4, x - 1, y - 320, x - 1, y + 10);
      }
      line('rgba(5,8,10,.45)', 22, left, y + 22, right, y + 22);
      for (let x = left + 14; x <= right - 10; x += 46) { line('#3a2012', 13, x, y + 8, x, y + 24); line('#8a5a34', 8, x - 1, y + 8, x - 1, y + 22); }
      line('#4a2814', 13, left, y + 7, right, y + 7);
      line('#b8824c', 9, left, y + 5, right, y + 5);
      line('#efc88c', 2.5, left, y + 2, right, y + 2);
    });
  }

  /** A polished board on golden cords; a ledge stands on the board below it. */
  board(board) {
    const left = board.x - board.half, right = board.x + board.half, y = board.y, down = board.ledge || 60;
    this.darken(board.x, y + 70, board.half * 1.1, 90);
    this.addPaint(left - 20, y - 400, right + 20, y + down + 10, pen => {
      pen.lineCap = 'round';
      const line = (color, width, x0, y0, x1, y1) => {
        pen.strokeStyle = color;
        pen.lineWidth = width;
        pen.beginPath();
        pen.moveTo(x0, y0);
        pen.lineTo(x1, y1);
        pen.stroke();
      };
      if (board.ledge) for (const x of [left + 30, right - 30]) for (const [color, width, shift] of [['#1c0c08', 30, 0], ['#6e3a1c', 24, 0], ['#b0713c', 7, -6]]) line(color, width, x + shift, y + 20, x + shift, y + board.ledge - 14);
      else for (const x of [left + 34, right - 34]) { line('#6e3d12', 9, x, y - 390, x, y + 6); line('#f0c763', 5, x - 1, y - 390, x - 1, y + 6); }
      const wood = pen.createLinearGradient(0, y, 0, y + 40);
      for (const [place, color] of [[0, '#e2a468'], [0.16, '#b8733c'], [0.7, '#7a4220'], [1, '#48220e']]) wood.addColorStop(place, color);
      pen.fillStyle = '#1c0c08';
      pen.fillRect(left - 4, y - 3, right - left + 8, 48);
      pen.fillStyle = wood;
      pen.fillRect(left, y, right - left, 40);
      pen.fillStyle = 'rgba(40,16,6,.28)';
      for (let k = 0; k < (right - left) / 46; k++) pen.fillRect(left + 10 + k * 46 + (k * 17 % 23), y + 11 + (k * 7 % 20), 26 + (k * 13 % 30), 2);
      for (const x of [left - 4, right - 14]) { pen.fillStyle = '#6e3d12'; pen.fillRect(x, y - 5, 18, 50); pen.fillStyle = '#e8b952'; pen.fillRect(x + 2, y - 3, 13, 46); }
    });
  }

  /** The board that holds a wheel, from its middle up to the branch. */
  post(wheel) {
    const x = wheel.x, y = wheel.y;
    this.addPaint(x - 30, y - 340, x + 30, y + 30, pen => {
      pen.lineCap = 'round';
      for (const [color, width, shift] of [['#22120a', 30, 0], ['#7a4c2a', 24, 0], ['#b47c48', 8, -5]]) {
        pen.strokeStyle = color;
        pen.lineWidth = width;
        pen.beginPath();
        pen.moveTo(x + shift, y - 318);
        pen.lineTo(x + shift, y);
        pen.stroke();
      }
    });
  }

  hook(x, y) {
    this.addPaint(x - 54, y - 26, x + 54, y + 26, pen => {
      pen.lineCap = 'round';
      for (const [color, width, shift] of [['#1c110c', 9, 2], ['#6b4a34', 6, 0], ['#9c7350', 2, -1.5]]) {
        pen.strokeStyle = color;
        pen.lineWidth = width;
        pen.beginPath();
        pen.moveTo(x - 44, y + 5 + shift);
        pen.quadraticCurveTo(x, y - 7 + shift, x + 42, y - 8 + shift);
        pen.stroke();
      }
      this.brass(pen, x, y + 2, 9, 3.6);
    });
  }

  hoop(x, y) {
    this.addPaint(x - 40, y - 40, x + 40, y + 40, pen => this.brass(pen, x, y, 24, 8));
  }

  brass(pen, x, y, radius, width) {
    for (const [color, wide, from, to] of [['#6e3d12', width + 2.5, 0, 7], ['#c98a2b', width, 0, 7], ['#fff0b8', width * 0.42, 3.4, 5.2]]) {
      pen.strokeStyle = color;
      pen.lineWidth = wide;
      pen.beginPath();
      pen.arc(x, y, radius, from, to);
      pen.stroke();
    }
  }

  /** `row`: the bulbs belong to a row of the tree. */
  wire(points, color, width, names, gap, size, seed, shine, row) {
    let left = Infinity, right = -Infinity, top = Infinity, low = -Infinity;
    for (const [x, y] of points) { left = Math.min(left, x); right = Math.max(right, x); top = Math.min(top, y); low = Math.max(low, y); }
    this.addPaint(left - 12, top - 12, right + 12, low + 16, pen => {
      const stroke = (style, wide, shift) => {
        pen.strokeStyle = style;
        pen.lineWidth = wide;
        pen.beginPath();
        points.forEach(([x, y], k) => k ? pen.lineTo(x, y + shift) : pen.moveTo(x, y + shift));
        pen.stroke();
      };
      pen.lineJoin = pen.lineCap = 'round';
      stroke('rgba(5,8,10,.6)', width * 1.2, width * 0.5);
      stroke(color, width, 0);
      if (shine) stroke(shine, 2, -2);
    });
    let far = 0, place = gap * 0.5, k = 0;
    for (let i = 1; i < points.length; i++) {
      const [ax, ay] = points[i - 1], [bx, by] = points[i], long = Math.hypot(bx - ax, by - ay);
      while (place <= far + long) {
        const t = (place - far) / long, x = ax + (bx - ax) * t, y = ay + (by - ay) * t, name = names[(k + seed) % names.length];
        this.add('bulb-' + name, x, y, size, Math.sin(k * 2.3) * 0.1, false);
        this.lamps.push({ x, y: y + 36 * size, name, size, row, phase: k * 1.9 + seed * 2.7 });
        place += gap;
        k++;
      }
      far += long;
    }
  }

  // ---- tiles --------------------------------------------------------------------------------

  paint(pen, left, top, right, low) {
    for (const item of this.items) {
      if (item.right < left || item.left > right || item.low < top || item.top > low) continue;
      pen.save();
      if (item.paint) item.paint(pen, left, right);
      else {
        pen.transform.apply(pen, item.matrix);
        pen.drawImage(item.image, -item.ax, -item.ay);
      }
      pen.restore();
    }
  }

  /** The same tree, small, for the views from far away. */
  overview(height) {
    const tall = -this.level.tip + 420, scale = height / tall, wide = (this.level.plan.base + 420) * 2;
    const canvas = document.createElement('canvas');
    canvas.width = Math.ceil(wide * scale);
    canvas.height = height;
    const pen = canvas.getContext('2d');
    pen.setTransform(scale, 0, 0, scale, wide / 2 * scale, (-this.level.tip + 200) * scale);
    this.paint(pen, -wide / 2, this.level.tip - 300, wide / 2, 220);
    return { canvas, scale, x: wide / 2, y: -this.level.tip + 200 };
  }

  /** Forget the tiles, for another density (pixels for one unit). */
  prepare(gfx, density) {
    this.drop();
    this.gfx = gfx;
    this.density = density;
    this.unit = TILE / density;
    this.scratch = null;
  }

  drop() {
    for (const key of Object.keys(this.tiles || {})) if (this.tiles[key].texture) this.gfx.free(this.tiles[key].texture);
    this.tiles = {};
  }

  makeTile(column, row) {
    const left = column * this.unit, top = row * this.unit, key = column + ',' + row;
    const own = this.gfx.kind === '2d';
    let canvas = own ? null : this.scratch;
    if (!canvas) {
      canvas = document.createElement('canvas');
      canvas.width = canvas.height = TILE;
      if (!own) this.scratch = canvas;
    }
    const pen = canvas.getContext('2d');
    pen.setTransform(1, 0, 0, 1, 0, 0);
    pen.clearRect(0, 0, TILE, TILE);
    pen.setTransform(this.density, 0, 0, this.density, -left * this.density, -top * this.density);
    this.paint(pen, left, top, left + this.unit, top + this.unit);
    this.tiles[key] = { texture: this.gfx.texture(canvas, false), column, row, seen: 0 };
    return this.tiles[key];
  }

  /** Draws the tiles in view; paints at most `budget` new ones, the nearest places ahead included. */
  draw(view, frame, budget, ahead) {
    const unit = this.unit, k = 1 / this.density;
    const c0 = Math.floor(view.x / unit), c1 = Math.floor((view.x + view.width) / unit);
    const r0 = Math.floor(view.y / unit), r1 = Math.floor((view.y + view.height) / unit);
    let made = 0;
    for (let row = r0; row <= r1; row++) for (let column = c0; column <= c1; column++) {
      let tile = this.tiles[column + ',' + row];
      if (!tile) { tile = this.makeTile(column, row); made++; }
      tile.seen = frame;
      this.gfx.draw(tile.texture, 0, 0, TILE, TILE, k, 0, 0, k, column * unit, row * unit, 1);
    }
    if (made >= budget) return;
    const x = view.x + ahead.x, y = view.y + ahead.y;
    const a0 = Math.floor((Math.min(view.x, x) - 90) / unit), a1 = Math.floor((Math.max(view.x, x) + view.width + 90) / unit);
    const b0 = Math.floor((Math.min(view.y, y) - 140) / unit), b1 = Math.floor((Math.max(view.y, y) + view.height + 90) / unit);
    for (let row = b0; row <= b1; row++) for (let column = a0; column <= a1; column++) {
      const tile = this.tiles[column + ',' + row];
      if (tile) { tile.seen = Math.max(tile.seen, frame - 60); continue; }
      if (made < budget) { this.makeTile(column, row).seen = frame; made++; }
    }
    const keys = Object.keys(this.tiles);
    const keep = (c1 - c0 + 3) * (r1 - r0 + 4);
    if (keys.length > keep) {
      keys.sort((a, b) => this.tiles[a].seen - this.tiles[b].seen);
      for (let i = 0; i < 2 && i < keys.length - keep; i++) {
        const tile = this.tiles[keys[i]];
        if (tile.seen >= frame - 61) break;
        this.gfx.free(tile.texture);
        delete this.tiles[keys[i]];
      }
    }
  }
}
