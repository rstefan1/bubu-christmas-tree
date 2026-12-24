// The life of one tree: what hangs in it and swings, what Bubu touched, where she is brought back.
// It knows nothing of pictures or sounds: it tells `listener` what happens.
import { clamp, ease, mix } from '../core/random.js';
import { Bubu } from './bubu.js';
import { KINDS } from './kinds.js';
import { growLevel } from './level.js';

const BAND = 300;             // surfaces are kept in bands of this height
const LOST = 1150;            // falling further than this brings the snowflake
const SWING = 15, DAMP = 1.5; // of the ornaments on their threads

const rowOf = item => item.row === undefined ? item.up : item.row;

export class World {
  constructor(plan, kept, listener) {
    this.level = growLevel(plan);
    this.breaking = [];                   // what cracks, is gone, or grows back
    this.kept = kept;                     // {stars, items, lantern, done} from the save
    this.tell = listener || function () {};
    this.time = 0;
    this.bands = {};
    this.moving = [];
    this.floor = { x: 0, y: 0, half: 1e6, still: true, floor: true };
    this.level.ornaments.concat(this.level.limbs, this.level.gifts, this.level.shelves, this.level.seesaws, this.level.biscuits, this.level.boards, this.level.boxes, this.level.bridges.map(bridge => bridge.deck), ...this.level.trails.map(trail => trail.list)).forEach(item => {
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
    this.level.gates.forEach(gate => { if (kept.done || gate.row < this.litRow()) this.open(gate, true); });
    this.prepare();
    this.lit = {};                        // rows of the dark tree that shine, and since when
    for (let row = 0; row < plan.rows; row++) if (plan.dark && (kept.done || row < this.litRow())) this.lit[row] = -9;
    this.level.wheels.forEach(wheel => wheel.seats.forEach(seat => { seat.order = wheel.order; }));
    this.movers = this.level.trains.concat(this.level.baskets, this.level.bridges.map(bridge => bridge.bar), ...this.level.wheels.map(wheel => wheel.seats));
    this.gust = 0;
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
    this.goal = this.held(this.goal);
    this.spark.x = place.x + 120;
    this.spark.y = place.y - 260;
  }

  lanternPlace() {
    const limb = this.level.limbs.filter(item => item.lantern === this.kept.lantern && !item.crown)[0];
    if (limb) return { x: limb.x, y: limb.y, surface: limb };
    return { x: this.level.start.x, y: 0, surface: this.floor };
  }

  /** The row of the last lantern. */
  litRow() {
    const limb = this.level.limbs.filter(item => item.lantern === this.kept.lantern)[0];
    return limb && !limb.crown ? limb.row : -1;
  }

  // ---- the tree that she decorates herself ----------------------------------------------------

  /** Hangs what was chosen before; the other hooks are empty. */
  prepare() {
    const plan = this.level.plan;
    if (!plan.build) return;
    this.built = this.kept.built = this.kept.built || {};
    this.decks = { plain: [], lift: [] };
    this.trays = { plain: [], lift: [] };
    this.hanging = [];                    // [seconds, hook, ornament]: what will hang soon
    const lit = this.litRow();
    for (const item of this.level.ornaments) {
      const type = this.built[item.id] || (this.kept.done || rowOf(item) <= lit ? this.deal(item.lift ? 'lift' : 'plain') : '');
      if (type) this.hang(item, type, true);
      else { item.empty = true; item.gone = Infinity; }
    }
    for (const kind of ['plain', 'lift']) for (let k = 0; k < 4; k++) this.trays[kind].push(this.deal(kind));
  }

  /** The next ornament from a shuffled pile; never one that is already offered. */
  deal(kind) {
    const deck = this.decks[kind];
    if (deck.length < 5) deck.push(...this.level.plan.build[kind].map(type => [Math.random(), type]).sort((a, b) => a[0] - b[0]).map(pair => pair[1]).filter(type => deck.indexOf(type) < 0));
    const place = deck.findIndex(type => this.trays[kind].indexOf(type) < 0);
    return deck.splice(Math.max(0, place), 1)[0];
  }

  /** The nearest empty hook on the way. */
  hookAhead() {
    if (!this.level.plan.build) return null;
    const way = this.level.way, from = Math.max(1, way.indexOf(this.goal));
    for (let k = from; k < Math.min(from + 3, way.length); k++) if (way[k].surface.empty) return way[k].surface;
    return null;
  }

  /** What can be chosen now, or null. */
  get tray() {
    const hook = this.hookAhead();
    return hook && this.trays[hook.lift ? 'lift' : 'plain'];
  }

  /** The child chose one from the tray: it goes to the nearest hook, and to the one after it in the same row. */
  choose(slot) {
    const hook = this.hookAhead(), tray = this.tray;
    if (!hook || !tray[slot]) return false;
    const type = tray[slot];
    this.hang(hook, type);
    const other = this.hookAhead();
    if (other && !hook.lift && !other.lift && rowOf(other) === rowOf(hook) && !other.stair === !hook.stair) this.hang(other, type);
    tray[slot] = this.deal(hook.lift ? 'lift' : 'plain');
    // When the way through a row is ready, the rest of the row fills up with the same ornaments.
    const row = hook.row, mine = this.level.way.map(node => node.surface).filter(item => item.row === row && item.hookX !== undefined);
    if (row === undefined || mine.some(item => item.empty)) return true;
    const kinds = mine.filter(item => !item.lift).map(item => item.type);
    this.level.ornaments.filter(item => item.row === row && item.empty).sort((a, b) => Math.abs(a.x - hook.x) - Math.abs(b.x - hook.x))
      .forEach((item, k) => this.hanging.push([0.5 + k * 0.16, item, kinds.length ? kinds[k % kinds.length] : this.deal('plain')]));
    return true;
  }

  /** An ornament on a hook. Its thread is as long as it has to be, so that she stands where the hook was meant for. */
  hang(item, type, before) {
    const what = KINDS[type];
    Object.assign(item, { type, half: what.half, bounce: !!what.bounce, crumble: 0, empty: false, gone: 0, angle: 0, turning: 0, thread: item.y - item.hookY - what.top });
    this.built[item.id] = type;
    if (before) return;
    item.grow = 0.4;
    this.breaking.push(item);
    this.tell('hang', item, this);
  }

  // ---- gates --------------------------------------------------------------------------------

  /** In the dark tree a whole row begins to shine. */
  lightRow(row) {
    if (!this.level.plan.dark || row === undefined || this.lit[row] !== undefined) return;
    this.lit[row] = this.time;
    this.tell('row', row, this);
  }

  /** What waited for a gate appears. `before`: it was opened in an earlier visit. */
  open(gate, before) {
    gate.done = true;
    if (gate.box && before) { gate.box.x = gate.goal; gate.box.y = gate.box.rest; }
    for (const item of gate.opens) {
      item.gone = 0;
      if (before) continue;
      item.grow = 0.4;
      this.breaking.push(item);
    }
  }

  /** The way does not go on past a closed gate: what is still to be done there comes first. */
  held(goal) {
    const place = this.level.way.indexOf(goal);
    for (const gate of this.level.gates) if (!gate.done && place >= gate.from) return this.nearer(gate, this.level.way[gate.from + gate.next]);
    return goal;
  }

  /** In a tune of bells: one that is too far for a jump is reached over the bells in between. */
  nearer(gate, wanted) {
    const here = this.bubu.x, far = wanted.x - here;
    if (!gate.list || Math.abs(far) < 640) return wanted;
    let best = wanted;
    for (const node of this.level.way.slice(gate.from, gate.from + gate.order.length)) {
      const way = (node.x - here) * Math.sign(far);
      if (way > 140 && way < Math.abs(best.x - here)) best = node;
    }
    return best;
  }

  /** Boxes stand in the way; from the board they are pushed, slowly. */
  against(bubu, ask, time) {
    for (const box of this.level.boxes) {
      const side = bubu.x < box.x ? -1 : 1, reach = box.half + 46;
      if (Math.abs(bubu.x - box.x) >= reach || bubu.y < box.y + 26 || bubu.y > box.y + box.tall + 60) continue;
      if (bubu.on && ask.way === -side && !box.vy) {
        const before = box.x;
        this.shove(box, -side * 215 * time);
        if (box.x !== before && !box.told) { box.told = true; this.tell('push', box, this); }
      }
      bubu.x = box.x + side * reach;
      bubu.vx = 0;
    }
  }

  /** Moves a box between the two ends of its path; at the end of a ledge it falls. */
  shove(box, by) {
    const gate = box.gate;
    if (gate.done) return;
    box.x = clamp(box.x + by, Math.min(gate.goal, gate.back), Math.max(gate.goal, gate.back));
    if (gate.edge !== undefined && (box.x - gate.edge) * gate.side > 0) box.vy = 1;
    else if (box.x === gate.goal) this.settled(gate);
  }

  /** The box is where it helps: it stays there, and from now on the way goes over it. */
  settled(gate) {
    if (gate.done) return;
    gate.done = true;
    this.tell('box', gate, this);
    this.goal = this.level.way[gate.from];
  }

  /** A bell of a tune was touched. */
  ring(item) {
    const gate = this.level.gates.filter(one => one.list && one.list.indexOf(item) >= 0)[0];
    const right = !gate.done && gate.order[gate.next] === item;
    if (right) gate.next++;
    this.tell('chime', { item, right, gate }, this);
    if (!right || gate.next < gate.order.length) return;
    this.open(gate);
    this.tell('melody', gate, this);
  }

  // ---- places -------------------------------------------------------------------------------

  near(x, y) {
    const band = Math.floor(y / BAND);
    const found = y > -200 ? [this.floor] : [];
    for (let k = band - 1; k <= band + 1; k++) {
      const list = this.bands[k];
      if (list) for (const item of list) if (!item.gone && Math.abs(item.x - x) < item.half + 190) found.push(item);
    }
    for (const item of this.movers) if (Math.abs(item.x - x) < item.half + 190 && Math.abs(item.y - y) < 200) found.push(item);
    if (this.helper) found.push(this.helper);
    return found;
  }

  /** A ring she can sit down in: they are easy to catch. */
  hoopAt(bubu) {
    for (const hoop of this.level.hoops) {
      if (Math.abs(hoop.x - bubu.x) < 112 && bubu.y > hoop.y - 160 && bubu.y < hoop.y + 100 && !(hoop === bubu.leftHoop && bubu.air < 1.5)) return hoop;
    }
    return null;
  }

  /** The wind at a place, if any. */
  windAt(x, y) {
    for (const wind of this.level.winds) if (x > wind.x0 && x < wind.x1 && y > wind.y0 && y < wind.y1) return wind;
    return null;
  }

  surfaceX(item) {
    return item.still || item.moves ? item.x : item.hookX + Math.sin(item.angle) * (item.thread + KINDS[item.type].top);
  }

  surfaceY(item, x) {
    if (item.floor) return 0;
    if (item.moves) return item.y;
    if (item.seesaw) return item.y + Math.tan(item.tilt) * (x - item.x);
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
    if (what === 'bounce' && thing.seesaw) { thing.toss = 0; thing.snap = 0.5; }
    this.tell(what, thing, this);
  }

  orderOf(ride) {
    const way = this.level.way;
    for (let k = 0; k < way.length; k++) if (way[k].surface.ride === ride) return k;
    return this.at;
  }

  push(item, power) {
    if (item.still || item.moves) return;
    item.turning += power;
    if (this.moving.indexOf(item) < 0) this.moving.push(item);
  }

  /** Everything that hangs around a place starts to swing. */
  swing(x, y) {
    const band = Math.floor(y / BAND);
    for (let k = band - 4; k <= band + 3; k++) for (const item of this.bands[k] || []) if (!item.still && Math.abs(item.x - x) < 1500) this.push(item, (Math.random() < 0.5 ? -1 : 1) * (0.7 + Math.random() * 0.4));
  }

  landed(item) {
    const before = this.support;
    if (before && before !== item && item.y - before.y > (before.moves ? 560 : 330) && !this.carry) this.fell(before);
    this.support = item;
    if (item.order !== undefined && !item.floor) this.at = item.order;
    if (item.note) this.ring(item);
    // A box with a spring helps from anywhere, and whoever got past a box needs it no more.
    for (const gate of this.level.gates) if (gate.box && !gate.done && (item === gate.box ? item.bounce : item.order > gate.from)) this.settled(gate);
    if (item.leave || item.limb) this.lightRow(item.row);
    if (item.trail) item.trail.next = Math.max(item.trail.next, item.place + 1);
    if (item.bubble) this.goal = item.next;
    else this.aim();
    this.goal = this.held(this.goal);
    this.push(item, clamp(this.bubu.vx / 2600 + (this.bubu.x - this.surfaceX(item)) / -900, -0.3, 0.3));
    if (item.crumble && !item.crack) {
      item.crack = item.crumble;
      this.breaking.push(item);
      this.tell('crack', item, this);
    }
    if (item.seesaw && !item.toss) {
      item.side = this.bubu.x >= item.x ? 1 : -1;
      item.toss = 0.62;
      this.tell('seesaw', item, this);
    }
    if (item.train) item.goal = Math.abs(item.x - item.x0) < Math.abs(item.x - item.x1) ? item.x1 : item.x0;
    if (item.train || item.type === 'seat') this.tell(item.train ? 'train' : 'wheel', item, this);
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
    if (next.surface.type === 'biscuit') return;      // a bubble would only be in the way
    const x = (from.x + next.x) / 2, y = from.y - Math.max(40, Math.min(210, rise / 2));
    // Never on top of an ornament: it would cover it.
    if (this.near(x, y).some(item => !item.floor && !item.bubble && Math.abs(item.x - x) < item.half + 60 && Math.abs(item.y - y) < 110)) return;
    this.helper = { still: true, bubble: true, x, y, half: 88, order: undefined, next, born: this.time };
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

  /** Where the next place of the way is now: things move, and a wheel has many seats. */
  spot() {
    const goal = this.goal, thing = goal.surface;
    if (thing.box) {
      // First behind the box, then along with it, at last on top of it.
      const gate = thing.gate, behind = (this.bubu.x - thing.x) * gate.side < 0;
      if (gate.done) return { x: thing.x, y: thing.y };
      return behind ? { x: thing.x + gate.side * 330, y: thing.y + thing.tall } : { x: thing.x - gate.side * 165, y: thing.y + thing.tall };
    }
    if (thing.wheel) {
      // The seat that comes up from below.
      return thing.seats.reduce((best, seat) => {
        const low = seat.y - Math.abs(seat.x - thing.x) * 0.6;
        return !best || low > best.low ? { low, x: seat.x, y: seat.y } : best;
      }, null);
    }
    if (thing.moves) return { x: thing.x, y: thing.y };
    return { x: thing.still || !thing.type ? goal.x : this.surfaceX(thing), y: goal.y };
  }

  /** Trains, wheels, see-saws, wind and all that breaks. */
  machines(time) {
    const bubu = this.bubu, level = this.level;
    for (const wheel of level.wheels) {
      wheel.turn += wheel.way * 0.5 * time;
      for (const seat of wheel.seats) this.move(seat, wheel.x + Math.cos(seat.angle + wheel.turn) * wheel.radius, wheel.y + Math.sin(seat.angle + wheel.turn) * wheel.radius);
    }
    for (const train of level.trains) {
      if (bubu.on === train) train.away = 0;
      else if ((train.away += time) > 1.4) train.goal = Math.abs(bubu.x - train.x0) < Math.abs(bubu.x - train.x1) ? train.x0 : train.x1;
      const left = train.goal - train.x, far = Math.abs(left);
      if (far < 1) { train.speed = 0; continue; }
      train.speed = Math.min(train.speed + 520 * time, 560, Math.sqrt(2 * 620 * far) + 12);
      this.move(train, train.x + Math.sign(left) * Math.min(far, train.speed * time), train.y);
    }
    for (const basket of level.baskets) {
      // Up with her, and down again when she is gone.
      const up = bubu.on === basket;
      basket.away = up ? 0 : basket.away + time;
      const left = (up ? basket.y1 : basket.away > 1.2 ? basket.y0 : basket.y) - basket.y, far = Math.abs(left);
      if (far < 1) {
        basket.speed = 0;
        if (up && basket.limb) { bubu.on = basket.limb; this.happen('land', bubu, basket.limb); }
        continue;
      }
      basket.speed = Math.min(basket.speed + 700 * time, 480, Math.sqrt(2 * 900 * far) + 14);
      this.move(basket, basket.x, basket.y + Math.sign(left) * Math.min(far, basket.speed * time));
    }
    for (const bridge of level.bridges) {
      const bar = bridge.bar;
      if (bridge.open >= 1 || bubu.on !== bar) continue;
      bridge.open = Math.min(1, bridge.open + time / 1.15);
      this.move(bar, bar.x, mix(bar.y0, bar.y1, ease(bridge.open)));
      if (bridge.open < 1) continue;
      bridge.deck.gone = 0;
      this.tell('bridge', bridge, this);
    }
    for (const hoop of level.hoops) {
      const before = hoop.x;
      hoop.angle = 0.60 * Math.sin(this.time * 1.75 + hoop.phase);
      this.move(hoop, hoop.hookX + Math.sin(hoop.angle) * (hoop.long + hoop.seat), hoop.hookY + Math.cos(hoop.angle) * (hoop.long + hoop.seat));
      hoop.vx = time ? (hoop.x - before) / time : 0;
    }
    for (const item of level.seesaws) {
      if (item.snap) item.snap = Math.max(0, item.snap - time);
      const goal = item.snap ? -item.side * 0.16 : item.toss ? item.side * 0.16 : item.tilt < 0 ? -0.16 : 0.16;
      item.tilt += (goal - item.tilt) * (1 - Math.exp(-time * (item.snap ? 40 : 13)));
      if (item.toss) {
        item.toss = Math.max(0, item.toss - time);
        if (!item.toss) { if (bubu.on === item) bubu.throwUp(item); else item.snap = 0.5; }
      }
      if (bubu.on === item) bubu.y = this.surfaceY(item, bubu.x);
    }
    for (const box of level.boxes) {
      if (!box.vy) continue;
      box.vy += 2300 * time;
      box.y += box.vy * time;
      box.x += clamp(box.gate.goal - box.x, -430 * time, 430 * time);
      if (bubu.on === box) bubu.y = Math.min(box.y, box.rest);
      if (box.y < box.rest) continue;
      box.y = box.rest;
      box.x = box.gate.goal;
      box.vy = 0;
      this.tell('thump', box, this);
      this.settled(box.gate);
    }
    for (const trail of level.trails) {
      // The star goes to the next place and waits there; under it a step begins to shine.
      const step = trail.list[trail.next], to = step ? { x: step.x, y: step.y - 270 } : trail.end, star = trail.star;
      const dx = to.x - star.x, dy = to.y - star.y, far = Math.hypot(dx, dy);
      if (far > 1) {
        const part = Math.min(1, Math.max(90, Math.min(760, far * 3.4)) * time / far);
        star.x += dx * part;
        star.y += dy * part;
      }
      if (step && step.gone && far < 40) { step.gone = 0; step.grow = 0.4; this.breaking.push(step); }
    }
    for (let k = this.breaking.length - 1; k >= 0; k--) {
      const item = this.breaking[k];
      if (item.crack > 0) {
        item.crack -= time;
        if (item.crack > 0) continue;
        item.crack = -1;
        item.gone = 2.6;
        if (bubu.on === item) bubu.drop();
        this.tell('crumble', item, this);
      } else if (item.gone > 0) {
        item.gone = Math.max(0, item.gone - time);
        if (!item.gone) { item.grow = 0.4; }
      } else {
        item.grow = Math.max(0, item.grow - time);
        if (!item.grow) { item.crack = 0; this.breaking.splice(k, 1); }
      }
    }
    if (level.plan.sway) {
      // A gust moves everything that hangs around her.
      this.gust += time;
      if (this.gust > level.plan.sway) {
        this.gust = 0;
        const way = Math.random() < 0.5 ? -1 : 1, band = Math.floor(bubu.y / BAND);
        for (let k = band - 4; k <= band + 3; k++) for (const item of this.bands[k] || []) if (!item.still && Math.abs(item.x - bubu.x) < 1500) this.push(item, way * (0.45 + Math.random() * 0.35));
        this.tell('gust', way, this);
      }
    }
  }

  /** Moves a thing, and Bubu with it when she stands on it. */
  move(item, x, y) {
    if (this.bubu.on === item) {
      this.bubu.x += x - item.x;
      this.bubu.y = y;
    }
    item.x = x;
    item.y = y;
  }

  update(time, ask) {
    this.time += time;
    const bubu = this.bubu;
    this.machines(time);
    if (this.hanging) for (let k = this.hanging.length - 1; k >= 0; k--) {
      const soon = this.hanging[k];
      if ((soon[0] -= time) > 0) continue;
      this.hanging.splice(k, 1);
      if (soon[1].empty) this.hang(soon[1], soon[2]);
    }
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
    for (const ride of this.level.rides) {
      if (!ride.stars.length || Math.abs(ride.stars[2].y - bubu.y) > 700) continue;
      for (const star of ride.stars) if (Math.abs(star.x - bubu.x) < 100 && Math.abs(star.y - bubu.y + 80) < 130) this.star(star.id, null, star.x, star.y);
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
    const spark = this.spark, bubu = this.bubu, next = this.spot();
    let dx = next.x - bubu.x, dy = next.y - 175 - (bubu.y - 90);
    const far = Math.hypot(dx, dy) || 1, reach = Math.min(far, 430);
    dx *= reach / far;
    dy *= reach / far;
    const x = bubu.x + dx + Math.sin(this.time * 1.7) * 14, y = bubu.y - 90 + dy + Math.sin(this.time * 2.6) * 16;
    const pull = 1 - Math.exp(-time * 3.2);
    spark.x += (x - spark.x) * pull;
    spark.y += (y - spark.y) * pull;
  }
}
