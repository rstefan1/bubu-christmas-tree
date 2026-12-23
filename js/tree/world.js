// The life of one tree: what hangs in it and swings, what Bubu touched, where she is brought back.
// It knows nothing of pictures or sounds: it tells `listener` what happens.
import { clamp, ease, mix } from '../core/random.js';
import { Bubu } from './bubu.js';
import { KINDS } from './kinds.js';
import { growLevel } from './level.js';

const BAND = 300;             // surfaces are kept in bands of this height
const LOST = 1150;            // falling further than this brings the snowflake
const SWING = 15, DAMP = 1.5; // of the ornaments on their threads

export class World {
  constructor(plan, kept, listener) {
    this.level = growLevel(plan);
    this.kept = kept;                     // {stars, items, lantern, done} from the save
    this.tell = listener || function () {};
    this.time = 0;
    this.bands = {};
    this.moving = [];
    this.floor = { x: 0, y: 0, half: 1e6, still: true, floor: true };
    this.level.ornaments.concat(this.level.limbs, this.level.gifts).forEach(item => {
      item.angle = item.turning = 0;
      const band = Math.floor(item.y / BAND);
      (this.bands[band] = this.bands[band] || []).push(item);
    });
    this.level.garlands.forEach(garland => {
      let s = 0;
      garland.far = garland.points.map((point, k) => {
        if (k) s += Math.hypot(point[0] - garland.points[k - 1][0], point[1] - garland.points[k - 1][1]);
        return s;
      });
    });
    this.level.way.forEach((node, k) => { if (node.surface.on === undefined) node.surface.order = k; });
    this.helper = null;
    this.falls = {};
    this.carry = null;
    this.at = 0;                          // the last place of the main way she stood on
    this.support = null;
    this.bubu = new Bubu(this);
    this.spark = { x: 0, y: 0, vx: 0, vy: 0 };
    this.home();
  }

  /** Puts Bubu at the last lantern she lit, or at the start. */
  home() {
    const place = this.lanternPlace();
    this.bubu.reset(place.x, place.y);
    this.bubu.on = place.surface;
    this.at = place.surface.order || 0;
    this.support = place.surface;
    this.aim();
    this.spark.x = place.x + 120;
    this.spark.y = place.y - 260;
  }

  lanternPlace() {
    const limb = this.level.limbs.filter(item => item.lantern === this.kept.lantern && !item.crown)[0];
    if (limb) return { x: limb.x, y: limb.y, surface: limb };
    return { x: this.level.start.x, y: 0, surface: this.floor };
  }

  // ---- places -------------------------------------------------------------------------------

  near(x, y) {
    const band = Math.floor(y / BAND);
    const found = y > -200 ? [this.floor] : [];
    for (let k = band - 1; k <= band + 1; k++) {
      const list = this.bands[k];
      if (list) for (const item of list) if (Math.abs(item.x - x) < item.half + 190) found.push(item);
    }
    if (this.helper) found.push(this.helper);
    return found;
  }

  surfaceX(item) {
    return item.still ? item.x : item.hookX + Math.sin(item.angle) * (item.thread + KINDS[item.type].top);
  }

  surfaceY(item, x) {
    if (item.floor) return 0;
    if (item.still) {
      const t = (x - item.x) / item.half;
      return item.limb ? item.y + 7 + 14 * Math.pow(Math.min(1, Math.abs(t)), 6) : item.y;
    }
    const t = clamp((x - this.surfaceX(item)) / item.half, -1.3, 1.3);
    return item.hookY + Math.cos(item.angle) * (item.thread + KINDS[item.type].top) + t * t * 17;
  }

  onGarland(garland, x) {
    const points = garland.points, last = points.length - 1;
    const t = (x - points[0][0]) / (points[last][0] - points[0][0]) * last;
    if (t < 0 || t > last - 1.5) return null;
    const k = Math.floor(t), part = t - k;
    return { y: mix(points[k][1], points[k + 1][1], part), s: mix(garland.far[k], garland.far[k + 1], part) };
  }

  alongGarland(garland, s) {
    const far = garland.far, last = far.length - 1;
    if (s >= far[last]) return { x: garland.points[last][0], y: garland.points[last][1], slope: 0, end: true };
    let k = 0;
    while (far[k + 1] < s) k++;
    const part = (s - far[k]) / (far[k + 1] - far[k]), a = garland.points[k], b = garland.points[k + 1];
    return { x: mix(a[0], b[0], part), y: mix(a[1], b[1], part), slope: Math.atan2(b[1] - a[1], Math.abs(b[0] - a[0])), end: false };
  }

  // ---- what happens -------------------------------------------------------------------------

  happen(what, bubu, thing) {
    if (what === 'land') this.landed(thing);
    if (what === 'ride') { this.at = this.orderOf(thing); this.goal = this.level.way[this.at + 1]; }
    this.tell(what, thing, this);
  }

  orderOf(garland) {
    const way = this.level.way;
    for (let k = 0; k < way.length; k++) if (way[k].surface.garland === garland) return k;
    return this.at;
  }

  push(item, power) {
    if (item.still) return;
    item.turning += power;
    if (this.moving.indexOf(item) < 0) this.moving.push(item);
  }

  landed(item) {
    const before = this.support;
    if (before && before !== item && item.y - before.y > 330 && !this.carry) this.fell(before);
    this.support = item;
    if (item.order !== undefined && !item.floor) this.at = item.order;
    if (item.bubble) this.goal = item.next;
    else this.aim();
    this.push(item, clamp(this.bubu.vx / 2600 + (this.bubu.x - this.surfaceX(item)) / -900, -0.3, 0.3));
    if (item.type && KINDS[item.type]) this.star(item.id, item, item.x, item.y - 70);
    if (item.limb && item.lantern !== undefined && item.lantern !== this.kept.lantern) {
      const fresh = !item.lit;
      item.lit = true;
      this.kept.lantern = item.lantern;
      if (fresh) this.tell('lantern', item, this);
    }
    if (item.crown && !this.finished) {
      this.finished = true;
      this.tell('crown', item, this);
    }
  }

  star(id, thing, x, y) {
    if (this.kept.stars[id]) return;
    this.kept.stars[id] = 1;
    this.tell('star', { id, thing, x, y }, this);
    if (thing && thing.surprise) this.tell('surprise', thing, this);
  }

  get count() {
    return Object.keys(this.kept.stars).length;
  }

  /** After two falls from the same place a bubble waits half way to the next one. */
  fell(from) {
    if (from.order === undefined) return;
    const key = from.order;
    this.falls[key] = (this.falls[key] || 0) + 1;
    const next = this.level.way[key + 1];
    if (this.falls[key] < 2 || !next || from.floor) return;
    const rise = from.y - next.y;
    this.helper = { still: true, bubble: true, x: (from.x + next.x) / 2, y: from.y - Math.max(40, Math.min(210, rise / 2)), half: 88, order: undefined, next, born: this.time };
    this.tell('helper', this.helper, this);
  }

  /** Where the spark leads: along the way, or back to it for somebody who wandered off or fell. */
  aim() {
    const way = this.level.way, here = this.support, y = here.floor ? 0 : here.y;
    if (here.order !== undefined && !here.floor) {
      this.goal = way[Math.min(here.order + 1, way.length - 1)];
      return;
    }
    const steps = here.floor ? this.level.gifts.map(gift => ({ x: gift.x, y: gift.y, surface: gift })) : [];
    let least = Infinity;
    steps.concat(way).forEach((node, k) => {
      const rise = y - node.y;
      if (rise > 330 || node.surface.floor) return;
      const away = Math.abs(node.x - this.bubu.x) + Math.abs(rise) * (rise < 0 ? 3 : 1) - k * 4;
      if (away < least) { least = away; this.goal = node; }
    });
  }

  target() {
    return this.goal;
  }

  update(time, ask) {
    this.time += time;
    const bubu = this.bubu;
    for (let k = this.moving.length - 1; k >= 0; k--) {
      const item = this.moving[k], before = this.surfaceX(item);
      item.turning += (-item.angle * SWING - item.turning * DAMP) * time;
      item.angle += item.turning * time;
      if (bubu.on === item) {
        bubu.x += this.surfaceX(item) - before;
        bubu.y = this.surfaceY(item, bubu.x);
      } else if (Math.abs(item.angle) < 0.002 && Math.abs(item.turning) < 0.004) {
        item.angle = item.turning = 0;
        this.moving.splice(k, 1);
      }
    }
    if (this.carry) this.carried(time);
    else {
      bubu.step(time, ask);
      if (!bubu.on && !bubu.ride && bubu.vy > 0 && bubu.y - bubu.fallFrom > LOST) this.rescue();
    }
    for (const garland of this.level.garlands) {
      if (Math.abs(garland.points[20][1] - bubu.y) > 700) continue;
      for (const star of garland.stars) if (Math.abs(star.x - bubu.x) < 100 && Math.abs(star.y - bubu.y + 80) < 130) this.star(star.id, null, star.x, star.y);
    }
    for (const item of this.level.items) {
      if (!this.kept.items[item.name] && Math.abs(item.x - bubu.x) < 120 && Math.abs(item.y - bubu.y + 90) < 150) {
        this.kept.items[item.name] = 1;
        this.tell('item', item, this);
      }
    }
    this.guide(time);
  }

  rescue() {
    if (this.support) this.fell(this.support);
    const place = this.lanternPlace();
    const bubu = this.bubu;
    this.carry = { t: 0, long: 1.5, x: bubu.x, y: bubu.y, place };
    bubu.locked = true;
    bubu.gliding = false;
    bubu.vx = bubu.vy = 0;
    this.tell('rescue', null, this);
  }

  carried(time) {
    const carry = this.carry, bubu = this.bubu;
    carry.t = Math.min(1, carry.t + time / carry.long);
    const t = ease(carry.t);
    bubu.x = mix(carry.x, carry.place.x, t);
    bubu.y = mix(carry.y, carry.place.y - 30, t) - Math.sin(Math.PI * t) * 160;
    if (carry.t < 1) return;
    this.carry = null;
    bubu.locked = false;
    this.support = null;
    bubu.y = carry.place.y - 40;
    bubu.fallFrom = bubu.y;
    bubu.vy = 0;
    bubu.squash = 0;
  }

  /** The spark floats towards the next place of the way, never far from Bubu. */
  guide(time) {
    const spark = this.spark, bubu = this.bubu, next = this.target();
    const nx = next.surface.still || !next.surface.type ? next.x : this.surfaceX(next.surface);
    let dx = nx - bubu.x, dy = next.y - 175 - (bubu.y - 90);
    const far = Math.hypot(dx, dy) || 1, reach = Math.min(far, 430);
    dx *= reach / far;
    dy *= reach / far;
    const x = bubu.x + dx + Math.sin(this.time * 1.7) * 14, y = bubu.y - 90 + dy + Math.sin(this.time * 2.6) * 16;
    const pull = 1 - Math.exp(-time * 3.2);
    spark.x += (x - spark.x) * pull;
    spark.y += (y - spark.y) * pull;
  }
}
