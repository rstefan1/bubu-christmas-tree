// Shows a World: room, tree, ornaments, Bubu, lights. Nothing here changes the game.
import { clamp, mix } from '../core/random.js';
import { KINDS, LIGHTS } from './kinds.js';
import { BULB_LIGHT } from './scenery.js';

const WARM = [1, 0.72, 0.4], GOLD = [1, 0.8, 0.36], WHITE = [1, 0.95, 0.85];
const NOTES = [[1, 0.45, 0.4], [1, 0.8, 0.35], [0.5, 1, 0.6], [0.45, 0.75, 1], [0.85, 0.55, 1]];     // light of the bells with notes
const HEIGHT = 1080, NARROW = 900;      // the least of the tree seen: units high, units wide
const RUN = ['bubu-run0', 'bubu-run1', 'bubu-run2', 'bubu-run3', 'bubu-run4', 'bubu-run5'];

export class View {
  constructor(gfx, world, scenery, art) {
    this.gfx = gfx;
    this.world = world;
    this.scenery = scenery;
    this.art = art;             // {room, sprites, spritePlaces, bubu, bubuPlaces} as textures
    this.x = this.y = 0;        // the middle of what is seen
    this.vx = this.vy = 0;
    this.frame = 0;
    this.time = 0;
    this.effects = [];
    this.flying = [];
    this.step = 0;
    this.effort = 1;            // 1 everything, 0 only what is needed
    this.counter = { x: 60, y: 50 };
    this.blink = 3;
    this.jolly = 0;
    this.aurora = 0;            // seconds of northern lights left
    this.figure = 0;            // seconds of the ladybird made of stars left
    this.grown = 0;             // how many trees made the spark bigger
    const lamps = {};
    for (const lamp of scenery.lamps) {
      const band = Math.floor(lamp.y / 300);
      (lamps[band] = lamps[band] || []).push(lamp);
    }
    this.lamps = lamps;
  }

  /** `width` and `height` in real pixels of the canvas. */
  resize(width, height) {
    const scale = Math.min(height / HEIGHT, width / NARROW);
    this.scale = scale;
    this.width = width / scale;
    this.height = height / scale;
    // On tall screens more of the floor is seen, so that the buttons do not hide Bubu.
    this.below = height > width ? 440 : 205;
    if (this.world.level.plan.build) this.below += height > width ? Math.max(190, 417 * NARROW / this.height) : 110;      // and not the tray either
    this.scenery.prepare(this.gfx, Math.min(1.25, scale));
    this.follow(0, true);
  }

  follow(time, now) {
    const bubu = this.world.bubu, plan = this.world.level.plan;
    let x = bubu.x + clamp(bubu.vx * 0.34, -210, 210), y = bubu.y - 90 - this.height * 0.10;
    if (bubu.ride) x += bubu.look * 160;
    if (bubu.vy > 500) y += Math.min(240, (bubu.vy - 500) * 0.35);
    const side = Math.max(0, plan.base + 420 - this.width / 2);
    x = clamp(x, -side, side);
    y = Math.min(y, this.below - this.height / 2);
    y = Math.max(y, this.world.level.tip - 260 + this.height / 2);
    if (now) { this.x = x; this.y = y; return; }
    const px = this.x, py = this.y;
    this.x += (x - this.x) * (1 - Math.exp(-time * 4.2));
    this.y += (y - this.y) * (1 - Math.exp(-time * (bubu.on ? 4.4 : 3.6)));
    // Never let her leave the screen on fast flights.
    this.y = clamp(this.y, bubu.y - this.height * 0.40, bubu.y + this.height * 0.28);
    if (time > 0) { this.vx = (this.x - px) / time; this.vy = (this.y - py) / time; }
  }

  // ---- drawing helpers ----------------------------------------------------------------------

  sprite(name, x, y, scale, turn, alpha, flip, tall) {
    const own = this.art.bubuPlaces[name] !== undefined;
    const place = own ? this.art.bubuPlaces[name] : this.art.spritePlaces[name];
    const s = scale * place[6], v = s * (tall || 1), a = turn || 0, cos = Math.cos(a), sin = Math.sin(a), m = flip ? -1 : 1;
    const ax = cos * s * m, ay = sin * s * m, bx = -sin * v, by = cos * v;
    this.gfx.draw(own ? this.art.bubu : this.art.sprites, place[0], place[1], place[2], place[3], ax, ay, bx, by,
      x - ax * place[4] - bx * place[5], y - ay * place[4] - by * place[5], alpha === undefined ? 1 : alpha);
  }

  thread(x0, y0, x1, y1) {
    const place = this.art.cord, long = Math.hypot(x1 - x0, y1 - y0) || 1, cos = (x1 - x0) / long, sin = (y1 - y0) / long;
    this.gfx.draw(place, 0, 0, 8, 8, cos * long / 8, sin * long / 8, -sin * 0.5, cos * 0.5, x0 + sin * 2, y0 - cos * 2, 1);
  }

  seen(x, y, margin) {
    return x > this.left - margin && x < this.left + this.width + margin && y > this.top - margin && y < this.top + this.height + margin;
  }

  // ---- effects ------------------------------------------------------------------------------

  /** `count` sparks that spread from a place. */
  burst(x, y, count, color, speed, size) {
    const many = Math.round(count * (this.effort > 0.5 ? 1 : 0.5));
    for (let k = 0; k < many && this.effects.length < 160; k++) {
      const a = Math.random() * Math.PI * 2, v = (speed || 260) * (0.35 + Math.random() * 0.8);
      this.effects.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 80, age: 0, long: 0.5 + Math.random() * 0.6, color: color || GOLD, size: (size || 15) * (0.6 + Math.random() * 0.8), fall: 420 });
    }
  }

  star(x, y, done) {
    this.flying.push({ x: (x - this.left) / this.width, y: (y - this.top) / this.height, t: 0, done });
    this.burst(x, y, 12, GOLD, 240, 13);
  }

  birds(x, y) {
    for (let k = 0; k < 9; k++) this.effects.push({ bird: true, x: x + (Math.random() - 0.5) * 60, y, vx: (Math.random() - 0.5) * 420, vy: -230 - Math.random() * 190, age: -k * 0.09, long: 5.5, size: 0.7 + Math.random() * 0.35, phase: Math.random() * 6 });
  }

  /** A picture that flies: `more` says how (vx, vy, fall, spin, sway, flip). */
  fly(pic, x, y, more) {
    if (this.effects.length < 190) this.effects.push(Object.assign({ pic, x, y, vx: 0, vy: 0, fall: 0, age: 0, long: 4, size: 1, turn: 0, spin: 0 }, more));
  }

  /** A broken ornament falls, with crumbs around it. */
  crumble(item) {
    if (KINDS[item.type]) this.fly(item.type, item.x, item.y - KINDS[item.type].top, { vy: 40, fall: 1500, spin: (Math.random() - 0.5) * 1.6, long: 0.9 });
    else this.fly(item.type, item.x, item.y, { vy: 40, fall: 1500, spin: (Math.random() - 0.5) * 3, long: 0.8 });
    for (let k = 0; k < 6; k++) this.fly('crumb', item.x + (Math.random() - 0.5) * 150, item.y + 20 + Math.random() * 60, { vx: (Math.random() - 0.5) * 260, vy: -120 * Math.random(), fall: 1300, spin: 5, long: 0.8, size: 0.35 + Math.random() * 0.4 });
  }

  /** A gust of wind crosses the picture. */
  gust(way) {
    for (let k = 0; k < 7; k++) this.fly('gust', this.left + (way > 0 ? -200 : this.width + 200) - way * Math.random() * 500, this.top + Math.random() * this.height, { vx: way * (1100 + Math.random() * 500), long: 1.7, alpha: 0.5, flip: way < 0, size: 0.8 + Math.random() * 0.6 });
  }

  /** It rains with sweets. */
  sweets(x, y) {
    for (let k = 0; k < 46; k++) this.fly(['candy', 'mint', 'cane'][k % 3], x + (Math.random() - 0.5) * 1500, y - 800 - Math.random() * 200, { vy: 260 + Math.random() * 160, fall: 60, spin: (Math.random() - 0.5) * 3, age: -k * 0.09, long: 5, size: 0.30 + Math.random() * 0.12 });
  }

  /** Gingerbread men that dance in a row. */
  dance(x, y) {
    for (let k = -2; k <= 2; k++) this.fly('man', x + k * 170, y - 470, { hop: 70, sway: 0.28, phase: k * 0.9, long: 9, size: 0.72 });
  }

  /** The squirrel leaps from branch to branch and is gone. */
  squirrel(x, y) {
    const way = x > this.x ? -1 : 1;
    this.fly('squirrel', x, y - 90, { vx: way * 330, hop: 150, phase: 0, long: 5, flip: way < 0 });
  }

  /** It rains with bows. */
  bows() {
    for (let k = 0; k < 42; k++) this.fly('bow', this.left + this.width * Math.random(), this.top - 90, { vy: 190 + Math.random() * 130, fall: 30, spin: (Math.random() - 0.5) * 1.6, sway: 0.3, phase: k, age: -k * 0.10, long: 6.5, size: 0.34 + Math.random() * 0.3 });
  }

  /** It rains with apples. */
  apples() {
    for (let k = 0; k < 40; k++) this.fly(['apple', 'goldapple', 'pear'][k % 3], this.left + this.width * Math.random(), this.top - 120, { vy: 240 + Math.random() * 160, fall: 90, spin: (Math.random() - 0.5) * 2.4, age: -k * 0.10, long: 5, size: 0.30 + Math.random() * 0.12 });
  }

  /** Small lamps that rise into the sky. */
  skylamps() {
    for (let k = 0; k < 24; k++) this.fly('lantern', this.left + this.width * Math.random(), this.top + this.height + 60, { vy: -170 - Math.random() * 110, vx: (Math.random() - 0.5) * 40, sway: 0.12, phase: k, age: -k * 0.22, long: 8, size: 0.42 + Math.random() * 0.3, light: WARM });
  }

  /** All the friends met in the trees dance together. */
  friends(x, y) {
    ['kitten', 'robin', 'hedgehog', 'mouse', 'man'].forEach((name, k) => this.fly(name, x + (k - 2) * 220, y - 470, { hop: 70, sway: 0.2, phase: k * 0.9, long: 9, size: 0.8 }));
  }

  /** Falling stars. */
  meteors() {
    for (let k = 0; k < 16; k++) this.fly('guide', this.left + this.width * (0.2 + Math.random() * 1.1), this.top - 80 - Math.random() * 200, { vx: -520 - Math.random() * 260, vy: 430 + Math.random() * 160, age: -k * 0.28, long: 2.6, size: 0.24 + Math.random() * 0.2, trail: true });
  }

  plane(x, y) {
    const way = x > this.x ? -1 : 1;
    this.fly('plane', x - way * 900, y - 260, { vx: way * 420, loop: 170, long: 6.5, flip: way < 0, trail: true });
  }

  // ---- one picture --------------------------------------------------------------------------

  draw(time) {
    const gfx = this.gfx, world = this.world, bubu = world.bubu;
    this.frame++;
    this.time += time;
    this.follow(time);
    this.left = Math.round((this.x - this.width / 2) * this.scale) / this.scale;
    this.top = Math.round((this.y - this.height / 2) * this.scale) / this.scale;
    gfx.begin(this.left, this.top, this.scale);
    this.room();
    this.figure = Math.max(0, this.figure - time);
    if (this.aurora > 0) this.sky(time);
    const view = { x: this.left, y: this.top, width: this.width, height: this.height };
    this.scenery.draw(view, this.frame, 1, { x: clamp(this.vx * 0.45, -500, 500), y: clamp(this.vy * 0.45, -650, 650) });
    if (this.aurora > 0) this.sky(0);
    this.lights();
    this.machines();
    this.things();
    if (this.world.level.plan.dark) this.dark();
    this.bright();
    this.drawBubu(time);
    this.particles(time);
    gfx.end();
  }

  room() {
    const room = this.art.lit && this.world.kept.done ? this.art.lit : this.art.room, plan = this.world.level.plan;
    const k = Math.max(2300 / room.width, (this.width + 260) / room.width, (this.height + 420) / room.height);
    const side = Math.max(1, plan.base + 420 - this.width / 2), wide = room.width * k, tall = room.height * k;
    const u = clamp(this.x / side, -1, 1) * 0.5 + 0.5;
    const low = this.below - this.height / 2, high = this.world.level.tip - 260 + this.height / 2;
    const v = clamp((this.y - high) / (low - high), 0, 1);
    this.gfx.draw(room, 0, 0, room.width, room.height, k, 0, 0, k, this.left - (wide - this.width) * u, this.top - (tall - this.height) * v, 1);
  }

  /** Northern lights behind the tree. */
  sky(time) {
    this.aurora -= time;
    const strong = Math.min(1, this.aurora / 2, (16 - this.aurora) / 2);
    for (let k = 0; k < 22; k++) {
      const x = this.left + this.width * (k / 21), wave = Math.sin(this.time * 0.6 + k * 0.5) * 90 + Math.sin(this.time * 0.37 + k * 0.23) * 70;
      this.gfx.glow(x, this.top + this.height * 0.30 + wave, this.height * 0.34, k % 5 < 3 ? [0.25, 1, 0.6] : [0.6, 0.4, 1], strong * 0.5);
      this.gfx.glow(x, this.top + this.height * 0.12 + wave * 0.8, this.height * 0.26, [0.3, 0.7, 1], strong * 0.35);
    }
  }

  /** Trains, wheels, see-saws, biscuits and winds. */
  machines() {
    const level = this.world.level, t = this.time;
    for (const wheel of level.wheels) {
      if (!this.seen(wheel.x, wheel.y, 420)) continue;
      this.sprite('wheel', wheel.x, wheel.y, 1.2, wheel.turn);
      for (const seat of wheel.seats) this.sprite('seat', seat.x, seat.y, 1, 0);
    }
    for (const train of level.trains) {
      if (!this.seen(train.x, train.y, 700)) continue;
      const moving = train.speed > 60;
      this.sprite('train', train.x, train.y + (moving ? Math.sin(t * 38) * 1.4 : 0), 1, 0, 1, train.way < 0);
      if (moving && Math.random() < 0.25 * this.effort + 0.05) this.effects.push({ x: train.x + train.way * 350, y: train.y - 130, vx: -train.way * 60, vy: -90, age: 0, long: 1.1, color: [0.9, 0.86, 0.8], size: 26, fall: -30 });
    }
    for (const item of level.seesaws) {
      if (!this.seen(item.x, item.y, 500)) continue;
      this.sprite('pivot', item.x, item.y + 24, 0.52, 0);
      this.sprite('beam', item.x, item.y, 1, item.tilt);
      // The bear hops over to the other end and throws her up.
      const part = item.toss ? 1 - item.toss / 0.62 : 1, to = -item.side * 165;
      if (item.bear === undefined) item.bear = to;
      const x = mix(item.toss ? item.bear : to, to, part), hop = item.toss ? Math.sin(Math.PI * part) * 210 : 0;
      if (!item.toss) item.bear = to;
      this.sprite('bear', item.x + x, item.y + Math.tan(item.tilt) * x - hop, 0.95, item.tilt, 1, item.side < 0);
    }
    for (const basket of level.baskets) {
      // Two pulleys: on one side the basket, on the other its weight.
      const top = basket.y1 - 330, x = basket.x, wx = x + basket.side * 190, turn = (basket.y - basket.y0) / 40;
      if (x < this.left - 500 || x > this.left + this.width + 500 || top > this.top + this.height + 100 || basket.y0 < this.top - 300) continue;
      const wy = basket.y1 - 190 + (basket.y0 - basket.y);
      for (const px of [x, wx]) this.thread(px, top - 130, px, top);
      this.thread(x, top - 26, wx, top - 26);
      this.thread(x, top, x, basket.y - 182);
      this.thread(wx, top, wx, wy);
      this.sprite('weight', wx, wy, 1, 0);
      this.sprite('pulley', x, top, 0.62, turn);
      this.sprite('pulley', wx, top, 0.62, turn);
      this.sprite('basket', x, basket.y, 1, 0);
    }
    for (const bridge of level.bridges) {
      const { bar, deck } = bridge, top = bar.y1 - 500;
      if (deck.x + deck.half < this.left - 500 || deck.x - deck.half > this.left + this.width + 500 || !(deck.y > this.top - 100 && top < this.top + this.height + 100)) continue;
      const slope = 1.32 * (1 - bridge.open * bridge.open * (3 - 2 * bridge.open)), cos = Math.cos(slope), sin = Math.sin(slope), many = Math.max(1, Math.round(deck.half / 118)), size = deck.half / many / 120;
      for (const side of [-1, 1]) {
        // One leaf from every side; ropes hold their ends.
        const hinge = deck.x + side * deck.half, ex = hinge - side * cos * deck.half, ey = deck.y - sin * deck.half;
        this.thread(hinge, top - 90, hinge, top);
        this.thread(hinge, top, ex, ey + 6);
        this.thread(hinge, top, hinge, deck.y + 12);
        for (let k = 0; k < many; k++) this.sprite('deck', hinge - side * cos * deck.half * k / many, deck.y - sin * deck.half * k / many, size, side * slope, 1, side > 0);
        this.sprite('pulley', hinge, top, 0.55, side * bridge.open * 5);
      }
      this.thread(bar.x, top - 24, deck.x + (deck.x > bar.x ? 1 : -1) * deck.half, top - 24);
      this.thread(bar.x, top - 90, bar.x, top);
      this.thread(bar.x, top, bar.x, bar.y - 178);
      this.sprite('pulley', bar.x, top, 0.62, bridge.open * 6);
      if (!bridge.open) this.gfx.glow(bar.x, bar.y, 190, GOLD, 0.45 + 0.2 * Math.sin(t * 4));
      this.sprite('pull', bar.x, bar.y, 1, 0);
    }
    for (const hoop of level.hoops) {
      if (!this.seen(hoop.x, hoop.y - 200, 500)) continue;
      const x = hoop.hookX + Math.sin(hoop.angle) * hoop.long, y = hoop.hookY + Math.cos(hoop.angle) * hoop.long;
      this.thread(hoop.hookX, hoop.hookY + 8, x, y);
      this.sprite('hoop', x, y, 1, -hoop.angle);
    }
    for (const box of level.boxes) {
      if (!this.seen(box.x, box.y, 300)) continue;
      const gate = box.gate, snap = this.world.bubu.on === null && box.bounce && this.world.support === box ? Math.max(0, 1 - this.world.bubu.air / 1.4) : 0;
      this.gfx.draw(this.art.shade, 0, 0, 64, 32, 4, 0, 0, 0.9, box.x - 128, box.y + box.tall - 13, 0.8);
      if (!gate.done) {
        // The place where the box is wanted, and the side it goes to.
        const x = gate.goal, y = gate.board.y, beat = 0.6 + 0.3 * Math.sin(t * 3);
        for (let k = -2; k <= 2; k++) this.gfx.glow(x + k * 42, y + 8, 46, [1, 0.8, 0.36], beat);
        for (let k = 0; k < 3; k++) this.gfx.glow(box.x + gate.side * (150 + 60 * ((t * 1.2 + k / 3) % 1) + k * 8), box.y + box.tall - 40, 20, [1, 0.86, 0.5], 1 - ((t * 1.2 + k / 3) % 1));
      }
      this.sprite(box.type, box.x, box.y, 1, 0, 1, false, 1 + 0.10 * Math.sin(snap * 18) * snap);
    }
    for (const item of level.biscuits) {
      if (item.gone || !this.seen(item.x, item.y, 200)) continue;
      const size = item.grow ? 1 - item.grow / 0.4 : 1;
      this.sprite('biscuit', item.x, item.y + (item.crack > 0 ? Math.sin(t * 55) * 2 : Math.sin(t * 1.6 + item.x) * 2), size, item.crack > 0 ? Math.sin(t * 41) * 0.03 : 0);
    }
    for (const wind of level.winds) {
      const wide = wind.x1 - wind.x0, tall = wind.y1 - wind.y0;
      if (wind.x1 < this.left - 300 || wind.x0 > this.left + this.width + 300 || wind.y1 < this.top - 300 || wind.y0 > this.top + this.height + 300) continue;
      const many = wind.vx ? Math.round(wide / 210) : 8;
      for (let k = 0; k < many; k++) {
        const part = (t * (wind.vx ? 760 / wide : 1.15) + k * 0.618) % 1, fade = Math.sin(Math.PI * part) * (0.75 + 0.25 * (k % 2));
        if (wind.vx) this.sprite('gust', wind.way > 0 ? wind.x0 + wide * part : wind.x1 - wide * part, wind.line - 70 + ((k * 0.382) % 1 - 0.5) * 230 + Math.sin(t * 2 + k) * 14, 1.25, 0, fade, wind.way < 0);
        else this.sprite('gust', wind.x0 + wide * (0.14 + 0.72 * ((k * 0.382) % 1)), wind.y1 - tall * part, 1.15, -Math.PI / 2, fade, false);
        const px = wind.vx ? wind.x0 + wide * ((part * wind.way + 1 + k * 0.13) % 1) : wind.x0 + wide * ((k * 0.73) % 1), py = wind.vx ? wind.line - 70 + Math.sin(k * 5 + t) * 120 : wind.y1 - tall * ((part + 0.4) % 1);
        this.gfx.glow(px, py, 12, [0.85, 0.94, 1], fade * 1.5);
      }
    }
  }

  lights() {
    const dark = this.world.level.plan.dark;
    const b0 = Math.floor((this.top - 90) / 300), b1 = Math.floor((this.top + this.height + 90) / 300);
    for (let band = b0; band <= b1; band++) for (const lamp of this.lamps[band] || []) {
      if (!this.seen(lamp.x, lamp.y, 100)) continue;
      if (dark && lamp.row !== undefined) {
        // The light runs along the wire from where Bubu lit it.
        const since = this.world.lit[lamp.row];
        if (since === undefined || (this.world.time - since) * 2600 < Math.abs(lamp.x - this.world.bubu.x)) continue;
      }
      const beat = 0.62 + 0.24 * Math.sin(this.time * (lamp.name === 'warm' ? 1.1 : 2.4) + lamp.phase);
      this.gfx.glow(lamp.x, lamp.y, lamp.size > 0.8 ? 108 : 104, BULB_LIGHT[lamp.name], beat);
    }
  }

  things() {
    const world = this.world, level = world.level, stars = world.kept.stars, gfx = this.gfx;
    const shown = [];
    world.ahead = world.hookAhead();
    this.waiting = [];          // stars to be taken: drawn over everything, they shine in the dark too
    this.shining = [];          // what lights up its surroundings: [x, y, radius]
    for (let band = Math.floor((this.top - 80) / 300); band <= Math.floor((this.top + this.height + 460) / 300); band++) {
      for (const item of world.bands[band] || []) if (item.x > this.left - 460 && item.x < this.left + this.width + 460) shown.push(item);
    }
    for (const one of level.decor) if (this.seen(one.x, one.y, 260)) {
      const gate = level.gates.filter(other => other.row === one.row)[0];
      if (gate && gate.done) gfx.glow(one.x, one.y, 300, GOLD, 0.5 + 0.06 * Math.sin(this.time * 1.7 + one.x));
      this.sprite(one.name, one.x, one.y + Math.sin(this.time * 1.1 + one.x) * 5, 0.8, Math.sin(this.time * 0.8 + one.x) * 0.03);
    }
    for (const item of shown) {
      if (item.held && !item.held.done) continue;
      if (item.limb) {
        if (item.lantern !== undefined) this.lantern(item);
        if (item.crown) this.crown(item);
        continue;
      }
      const what = KINDS[item.type];
      if (!what) continue;
      if (item.empty) {
        // An empty hook; the next one of the way asks for an ornament.
        const next = item === world.ahead, y = item.y + 60;
        this.thread(item.hookX, item.hookY + 10, item.hookX, y - 76);
        for (let k = 0; k < (next ? 14 : 7); k++) {
          const a = this.time * (next ? 0.9 : 0.25) + k * Math.PI * 2 / (next ? 14 : 7);
          gfx.glow(item.hookX + Math.cos(a) * 74, y + Math.sin(a) * 74, next ? 26 : 13, item.lift ? [0.6, 0.8, 1] : GOLD, next ? 0.9 : 0.4);
        }
        if (next) gfx.glow(item.hookX, y, 200, item.lift ? [0.6, 0.8, 1] : GOLD, 0.45 + 0.2 * Math.sin(this.time * 4));
        continue;
      }
      if (item.gone) { this.thread(item.hookX, item.hookY + 10, item.hookX, item.hookY + item.thread); continue; }
      const size = item.grow ? 1 - item.grow / 0.4 : 1;
      let turn = item.angle;
      if (item.crack > 0) turn += Math.sin(this.time * 46) * 0.022 * (1.4 - item.crack / item.crumble);
      if (item.surprise && !stars[item.id] && Math.abs(item.x - world.bubu.x) < 620 && Math.abs(item.y - world.bubu.y) < 420) turn += Math.sin(this.time * 17) * 0.018 * (Math.sin(this.time * 2.1) > 0 ? 1 : 0.2);
      const x = item.hookX + Math.sin(item.angle) * item.thread, y = item.hookY + Math.cos(item.angle) * item.thread;
      const lit = stars[item.id], gate = item.note && level.gates.filter(one => one.row === item.row)[0];
      if (gate) {
        // A bell of the tune: it shines when its time comes, and goes on shining after it was rung in its turn.
        const turn_ = gate.order.indexOf(item), color = NOTES[turn_ % NOTES.length];
        if (gate.done || turn_ < gate.next) gfx.glow(x, y + what.middle, 270, color, 0.6);
        else if (turn_ === gate.next) gfx.glow(x, y + what.middle, 400 + 40 * Math.sin(this.time * 5), color, 1);
      } else if (lit) gfx.glow(x - Math.sin(turn) * what.middle, y + what.middle, what.size * 2.15, LIGHTS[item.type], 0.50 + 0.07 * Math.sin(this.time * 1.3 + item.id));
      if (item.type === 'cabin') gfx.glow(x, y + 210, 230, WARM, 0.75 + 0.12 * Math.sin(this.time * 2.4));
      this.thread(item.hookX, item.hookY + 10, x, y + 3);
      this.sprite(what.on && lit ? item.type + '-on' : item.type, x, y, size, -turn);
      if (gate && !gate.done && gate.order[gate.next] === item) {
        // Rings of light go out from the bell that is wanted.
        const color = NOTES[gate.next % NOTES.length], beat = this.time * 0.9 % 1;
        gfx.glow(x, y + what.middle, 190, color, 0.45 + 0.25 * Math.sin(this.time * 5));
        for (let k = 0; k < 10; k++) gfx.glow(x + Math.cos(k * 0.628) * (90 + 130 * beat), y + what.middle + Math.sin(k * 0.628) * (90 + 130 * beat), 30, color, 1 - beat);
      }
      if (item.bow === undefined) item.bow = item.id % 5 === 0;
      if (item.bow) this.sprite('bow', item.hookX, item.hookY + 4, 0.72, 0);
      if (!lit) this.waiting.push({ x, y: item.y - 74 + Math.sin(this.time * 2.2 + item.id) * 5, turn: Math.sin(this.time * 1.6 + item.id) * 0.16 });
      else if (what.on) this.shining.push([x, y + what.middle, 430]);
    }
    for (const ride of level.rides) ride.stars.forEach((star, k) => {
      if (stars[star.id] || !this.seen(star.x, star.y, 80) || (ride.kind === 'trail' && ride.list[k].gone)) return;
      this.waiting.push({ x: star.x, y: star.y + Math.sin(this.time * 2.2 + star.x) * 5, turn: Math.sin(this.time * 1.6 + star.x) * 0.16 });
    });
    for (const item of level.items) {
      if (world.kept.items[item.name] || !this.seen(item.x, item.y, 160)) continue;
      const y = item.y + Math.sin(this.time * 1.8) * 9;
      gfx.glow(item.x, y, 175, WHITE, 0.6 + 0.12 * Math.sin(this.time * 3));
      this.sprite('item-' + item.name, item.x, y, 0.92, Math.sin(this.time * 1.2) * 0.07);
    }
    const helper = world.helper;
    if (helper && this.seen(helper.x, helper.y, 200)) {
      const born = Math.min(1, (world.time - helper.born) * 2.5), y = helper.y + 104 + Math.sin(this.time * 1.7) * 3;
      gfx.glow(helper.x, y, 190, [0.6, 0.8, 1], 0.4 * born);
      this.sprite('bubble', helper.x, y, born, 0);
    }
  }

  /** What shines by itself: the stars that wait, steps of light, the star that goes ahead. */
  bright() {
    const gfx = this.gfx, level = this.world.level;
    for (const trail of level.trails) {
      for (const step of trail.list) {
        if (step.gone || !this.seen(step.x, step.y, 200)) continue;
        const size = step.grow ? 1 - step.grow / 0.4 : 1;
        gfx.glow(step.x, step.y + 14, 170 * size, [0.6, 0.76, 1], 0.42 + 0.08 * Math.sin(this.time * 3 + step.x));
        this.sprite('glim', step.x, step.y + Math.sin(this.time * 1.8 + step.x) * 2, size, 0);
      }
      const star = trail.star;
      if (!this.seen(star.x, star.y, 420)) continue;
      const beat = 1 + 0.06 * Math.sin(this.time * 3.1);
      gfx.glow(star.x, star.y, 420, [0.75, 0.86, 1], 0.65);
      gfx.glow(star.x, star.y + 150, 200, [0.8, 0.9, 1], 0.35);
      this.sprite('guide', star.x, star.y, beat, Math.sin(this.time * 0.9) * 0.06);
      if (Math.random() < 0.3 * this.effort) this.effects.push({ x: star.x + (Math.random() - 0.5) * 60, y: star.y + 30, vx: 0, vy: 60, age: 0, long: 1.2, color: [0.8, 0.88, 1], size: 12, fall: 30 });
    }
    for (const one of this.waiting) {
      gfx.glow(one.x, one.y, 58, GOLD, 0.5);
      this.sprite('star', one.x, one.y, 0.78, one.turn);
    }
    if (this.figure > 0) this.ladybird();
  }

  /** Night over the tree: a small dark picture with soft holes where something shines, drawn large. */
  dark() {
    const world = this.world, wide = 160, tall = Math.max(8, Math.round(wide * this.height / this.width)), k = wide / this.width;
    if (!this.night || this.night.height !== tall) {
      if (this.night) this.gfx.free(this.night.texture);
      const canvas = document.createElement('canvas');
      canvas.width = wide;
      canvas.height = tall;
      this.night = { canvas, height: tall, pen: canvas.getContext('2d'), texture: this.gfx.texture(canvas) };
      this.hole = this.hole || softHole();
    }
    const { pen, canvas, texture } = this.night, hole = this.hole;
    pen.globalCompositeOperation = 'copy';
    pen.globalAlpha = 1;
    pen.fillStyle = 'rgba(5,8,32,.80)';
    pen.fillRect(0, 0, wide, tall);
    pen.globalCompositeOperation = 'destination-out';
    const light = (x, y, radius, strong) => {
      if (!this.seen(x, y, radius)) return;
      pen.globalAlpha = Math.min(1, strong);
      pen.drawImage(hole, (x - radius - this.left) * k, (y - radius - this.top) * k, radius * 2 * k, radius * 2 * k);
    };
    const plan = world.level.plan;
    for (let row = 0; row < plan.rows; row++) {
      if (world.lit[row] === undefined) continue;
      // A lit row shines from its ornaments up to its wire.
      const middle = -(plan.first + plan.step * row + 130), high = 660;
      if (middle + high < this.top || middle - high > this.top + this.height) continue;
      pen.globalAlpha = 0.80 * Math.min(1, (world.time - world.lit[row]) / 1.4);
      pen.drawImage(hole, 32, 0, 1, 64, 0, (middle - high - this.top) * k, wide, high * 2 * k);
    }
    light(world.bubu.x, world.bubu.y - 70, 470, 0.95);
    light(world.spark.x, world.spark.y, 300 + 14 * (this.grown || 0), 0.9);
    for (const [x, y, radius] of this.shining) light(x, y, radius, 0.92);
    for (const one of this.waiting) light(one.x, one.y, 105, 0.5);
    for (const trail of world.level.trails) {
      light(trail.star.x, trail.star.y + 60, 460, 0.9);
      for (const step of trail.list) if (!step.gone) light(step.x, step.y, 240, 0.7);
    }
    for (const item of world.level.items) if (!world.kept.items[item.name]) light(item.x, item.y, 300, 0.9);
    for (const limb of world.level.limbs) if (limb.lantern !== undefined && (limb.lantern <= world.kept.lantern || limb.lit)) light(limb.x - 139, limb.y - 150, 460, 0.9);
    light(world.level.crown.x, world.level.crown.y - 196, 560, 1);
    if (world.kept.done) light(0, world.level.tip + 235, 900, 1);
    this.gfx.refresh(texture, canvas);
    this.gfx.draw(texture, 0, 0, wide, tall, 1 / k, 0, 0, 1 / k, this.left, this.top, 1);
  }

  /** The surprise of the dark tree: a ladybird drawn with stars. */
  ladybird() {
    const strong = Math.min(1, this.figure / 1.5, (11 - this.figure) / 1.5), size = Math.min(this.height * 0.30, this.width * 0.32), x = this.left + this.width / 2, y = this.top + this.height * 0.42;
    LADYBIRD.forEach((line, n) => line.forEach(([px, py], k) => {
      const shown = clamp((11 - this.figure) * 3 - n * 0.7 - k * 0.12, 0, 1) * strong;
      if (!shown) return;
      this.gfx.glow(x + px * size, y + py * size, 24 + 5 * Math.sin(this.time * 4 + k * 2 + n), [1, 0.92, 0.7], shown);
      const next = line[k + 1];
      if (next) for (let j = 1; j < 6; j++) this.gfx.glow(x + mix(px, next[0], j / 6) * size, y + mix(py, next[1], j / 6) * size, 7, [0.7, 0.82, 1], shown * 0.8);
    }));
  }

  lantern(limb) {
    const x = limb.x - 139, y = limb.y - 276, on = limb.lantern <= this.world.kept.lantern || limb.lit;
    const turn = Math.sin(this.time * 0.9 + limb.row) * 0.025;
    if (on) this.gfx.glow(x, y + 118, 290, WARM, 0.72 + 0.05 * Math.sin(this.time * 7.3) + 0.04 * Math.sin(this.time * 4.1));
    this.sprite(on ? 'lantern' : 'lantern-off', x, y, 1, turn);
  }

  crown(limb) {
    const y = limb.y - 196;
    this.gfx.glow(limb.x, y, 400, WARM, 0.55 + 0.08 * Math.sin(this.time * 1.4));
    this.sprite('story-globe', limb.x, y, 1, 0);
    const top = this.world.level.tip + 235, done = this.world.kept.done;
    if (done) this.gfx.glow(limb.x, top, 640, GOLD, 0.75 + 0.06 * Math.sin(this.time * 1.9));
    this.sprite(done ? 'top-on' : 'top-off', limb.x, top, 1, 0);
  }

  drawBubu(time) {
    const bubu = this.world.bubu, gfx = this.gfx, standing = bubu.on && !bubu.locked;
    let name = 'bubu-stand', turn = 0, wide = 1 - bubu.squash * 0.35, tall = 1 + bubu.squash * 0.5;
    this.blink -= time;
    if (this.blink < -0.13) this.blink = 2 + Math.random() * 3;
    this.jolly = Math.max(0, this.jolly - time);
    if (bubu.locked) name = 'bubu-joy';
    else if (bubu.ride) { name = 'bubu-slide'; turn = (bubu.slope || 0) * bubu.look; }
    else if (!standing) {
      if (bubu.gliding) name = ['bubu-glide0', 'bubu-glide1', 'bubu-glide2', 'bubu-glide1'][Math.floor(this.time * 22) % 4];
      else name = bubu.vy < 140 ? 'bubu-up' : 'bubu-fall';
    } else if (Math.abs(bubu.vx) > 45) {
      this.step += Math.abs(bubu.vx) * time / 52;
      name = RUN[Math.floor(this.step) % 6];
    } else if (this.jolly > 0) name = 'bubu-joy';
    else if (bubu.rest > 5) name = this.blink < 0 ? 'bubu-front-blink' : 'bubu-front';
    else {
      name = this.blink < 0 ? 'bubu-blink' : 'bubu-stand';
      tall *= 1 + Math.sin(this.time * 2.6) * 0.010;
    }
    gfx.glow(bubu.x, bubu.y - 80, 230, WARM, 0.20);
    if (standing && bubu.on.half) gfx.draw(this.art.shade, 0, 0, 64, 32, 3.7, 0, 0, 1.1, bubu.x - 118, bubu.y - 15, 0.7);
    const flip = bubu.look < 0;
    this.sprite(name, bubu.x, bubu.y + 3, wide, turn, 1, flip, tall / wide);
    if (bubu.locked && this.world.carry) {
      const t = this.world.carry.t;
      gfx.glow(bubu.x, bubu.y - 215, 200, [0.7, 0.85, 1], 0.6);
      this.sprite('flake', bubu.x, bubu.y - 215, 1.05, t * 5);
      if (Math.random() < 0.5) this.effects.push({ x: bubu.x + (Math.random() - 0.5) * 160, y: bubu.y - 150, vx: 0, vy: 40, age: 0, long: 1, color: [0.75, 0.88, 1], size: 12, fall: 60 });
    }
  }

  particles(time) {
    const gfx = this.gfx, spark = this.world.spark, grown = 0.60 + 0.03 * (this.grown || 0) + 0.25 * Object.keys(this.world.kept.items).length / 3;
    for (let k = this.effects.length - 1; k >= 0; k--) {
      const one = this.effects[k];
      one.age += time;
      if (one.age < 0) continue;
      if (one.age > one.long) { this.effects.splice(k, 1); continue; }
      if (one.pic) {
        one.vy += one.fall * time;
        one.x += one.vx * time;
        one.y += one.vy * time;
        one.turn += one.spin * time;
        let x = one.x, y = one.y, turn = one.turn;
        if (one.hop) y -= Math.abs(Math.sin(one.age * 4.4 + one.phase)) * one.hop;
        if (one.sway) turn += Math.sin(one.age * 4.4 + one.phase) * one.sway;
        if (one.loop) {
          const a = clamp((one.age - 2.0) / 1.5, 0, 1) * Math.PI * 2, way = one.flip ? -1 : 1;
          x += Math.sin(a) * one.loop * way;
          y -= (1 - Math.cos(a)) * one.loop;
          turn -= a * way;
        }
        if (one.trail && Math.random() < 0.5) this.effects.push({ x, y, vx: 0, vy: 0, age: 0, long: 1.2, color: GOLD, size: 15, fall: 30 });
        if (one.light) gfx.glow(x, y + 110 * one.size, 210 * one.size, one.light, 0.7 * Math.min(1, one.long - one.age));
        this.sprite(one.pic, x, y, one.size, turn, Math.min(1, (one.long - one.age) * 3, one.age * 5) * (one.alpha || 1), one.flip);
        continue;
      }
      if (one.bird) {
        one.x += (one.vx + Math.sin(one.age * 2 + one.phase) * 130) * time;
        one.y += one.vy * time;
        const up = Math.sin(one.age * 13 + one.phase) > 0;
        this.sprite(up ? 'bird-up' : 'bird-down', one.x, one.y + (up ? 6 : -6), one.size, 0, Math.min(1, (one.long - one.age) * 1.5), one.vx < 0);
        continue;
      }
      one.vy += one.fall * time;
      one.x += one.vx * time;
      one.y += one.vy * time;
      const left = 1 - one.age / one.long;
      gfx.glow(one.x, one.y, one.size * (0.7 + left), one.color, left);
    }
    if (Math.random() < time * 16 * this.effort) this.effects.push({ x: spark.x + (Math.random() - 0.5) * 16, y: spark.y, vx: (Math.random() - 0.5) * 30, vy: 20, age: 0, long: 0.9, color: GOLD, size: 9, fall: 40 });
    const beat = 1 + Math.sin(this.time * 5) * 0.07;
    gfx.glow(spark.x, spark.y, 200 * grown * 1.2, GOLD, 0.75);
    this.sprite('spark', spark.x, spark.y, grown * beat, Math.sin(this.time * 1.3) * 0.2);
    if (this.effort > 0.5) for (let k = 0; k < 16; k++) {
      // Dust in the lamp light; it stays with the tree while the screen moves.
      const px = (k * 397.3 + Math.sin(this.time * 0.21 + k) * 90 - this.left * 0.9) % this.width, py = (k * 233.7 + this.time * (7 + k % 5) - this.top * 0.9) % this.height;
      gfx.glow(this.left + (px + this.width) % this.width, this.top + (py + this.height) % this.height, 6 + k % 4, WHITE, 0.35 + 0.25 * Math.sin(this.time + k * 2));
    }
    if (this.world.level.plan.snow) for (let k = 0; k < (this.effort > 0.5 ? 46 : 16); k++) {
      const near = 0.7 + (k % 5) * 0.16;
      const px = (k * 211.7 + Math.sin(this.time * 0.6 + k) * 46 + this.time * 22 - this.left * near) % this.width, py = (k * 137.9 + this.time * (62 + 13 * (k % 5)) - this.top * near) % this.height;
      gfx.glow(this.left + (px + this.width) % this.width, this.top + (py + this.height) % this.height, 7 + 2.4 * (k % 5), [0.88, 0.94, 1], 0.85);
    }
    for (let k = this.flying.length - 1; k >= 0; k--) {
      const star = this.flying[k];
      star.t = Math.min(1, star.t + time / 0.75);
      const t = star.t * star.t * (3 - 2 * star.t);
      const x = this.left + mix(star.x * this.width, this.counter.x / this.scale, t), y = this.top + mix(star.y * this.height, this.counter.y / this.scale, t) - Math.sin(Math.PI * t) * 90;
      gfx.glow(x, y, 60, GOLD, 0.8);
      this.sprite('star', x, y, mix(0.95, 0.6, t), t * 6.28);
      if (star.t >= 1) { this.flying.splice(k, 1); star.done(); }
    }
  }
}

const ring = (x, y, rx, ry, from, to, count) => Array.from({ length: count }, (none, k) => {
  const a = (from + (to - from) * k / (count - 1)) * Math.PI;
  return [x + Math.cos(a) * rx, y + Math.sin(a) * ry];
});
const LADYBIRD = [ring(-0.12, 0, 0.72, 0.62, 0, 2, 17), [[-0.12, -0.62], [-0.14, 0.62]], ring(0.72, 0.02, 0.28, 0.34, -0.75, 0.75, 9), ring(-0.46, -0.24, 0.13, 0.13, 0, 2, 6), ring(-0.48, 0.24, 0.13, 0.13, 0, 2, 6),
  ring(0.20, -0.24, 0.13, 0.13, 0, 2, 6), ring(0.20, 0.24, 0.13, 0.13, 0, 2, 6), [[0.78, -0.30], [0.92, -0.52], [1.08, -0.58]], [[0.90, -0.24], [1.10, -0.40], [1.24, -0.40]]];

/** A round hole that fades towards its edge. */
function softHole() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 64;
  const pen = canvas.getContext('2d'), fade = pen.createRadialGradient(32, 32, 0, 32, 32, 32);
  for (const [place, strong] of [[0, 1], [0.35, 0.86], [0.7, 0.34], [1, 0]]) fade.addColorStop(place, 'rgba(0,0,0,' + strong + ')');
  pen.fillStyle = fade;
  pen.fillRect(0, 0, 64, 64);
  return canvas;
}

/** Small pictures made here: the thread and the shadow under Bubu. */
export function smallArt(gfx) {
  const cord = document.createElement('canvas');
  cord.width = cord.height = 8;
  let pen = cord.getContext('2d');
  pen.fillStyle = '#6a4d2a';
  pen.fillRect(0, 1, 8, 6);
  pen.fillStyle = '#e2c184';
  pen.fillRect(0, 1, 8, 4);
  const shade = document.createElement('canvas');
  shade.width = 64;
  shade.height = 32;
  pen = shade.getContext('2d');
  pen.scale(1, 0.5);
  const dark = pen.createRadialGradient(32, 32, 0, 32, 32, 32);
  dark.addColorStop(0, 'rgba(10,4,8,.75)');
  dark.addColorStop(0.6, 'rgba(10,4,8,.35)');
  dark.addColorStop(1, 'rgba(10,4,8,0)');
  pen.fillStyle = dark;
  pen.fillRect(0, 0, 64, 64);
  return { cord: gfx.texture(cord), shade: gfx.texture(shade) };
}
