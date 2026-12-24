// Grows the plan of a tree: which ornaments hang in it, where, and the way to its top.
//
// The tree has rows of ornaments, very long at its foot and short near the top. From every row
// something leads to the next one, in turn: a lift under a thick branch (a bouncing globe, a wind that
// blows upwards, a house with a light, a see-saw) or two ornaments like stairs (or a wheel with seats).
// Some rows are crossed in a special way: on a garland, with the wind, over biscuits, by train, ringing bells, behind a star.
// A gate (a tune to ring) keeps the way closed: `held` ornaments show up only when it opens.
// The main way crosses the rows from one side to the other; the rest is for those who like to explore.
//
// x is 0 at the trunk; y is 0 on the floor and negative above it.
import { random, clamp, mix } from '../core/random.js';
import { KINDS } from './kinds.js';

const LOW = 680, HIGH = 520;   // from one ornament of a row to the next: airy at the foot, closer near the top
const BESIDE = 700;            // from the middle of a thick branch to the ornament next to it

export function growLevel(plan) {
  const next = random(plan.seed);
  const spread = (low, high) => low + (high - low) * next();
  const height = plan.first + plan.step * (plan.rows - 1);
  const half = up => plan.top + (plan.base - plan.top) * Math.pow(clamp(1 - up / height, 0, 1), plan.slope);
  const level = { plan, height, half, ornaments: [], limbs: [], garlands: [], gifts: [], items: [], way: [], crown: null,
    winds: [], wheels: [], trains: [], seesaws: [], biscuits: [], shelves: [], rides: [], gates: [], decor: [], trails: [], boards: [], boxes: [], baskets: [], bridges: [], hoops: [] };
  let last = '';

  function kind() {
    let chosen = last;
    while (chosen === last) chosen = plan.kinds[Math.floor(next() * plan.kinds.length)];
    last = chosen;
    return chosen;
  }
  /** What hangs until the gate of the row below opens. */
  const hide = (item, gate) => { item.gone = Infinity; item.held = gate; gate.opens.push(item); };

  function ornament(type, x, up, extra) {
    const what = KINDS[type];
    const item = Object.assign({ id: 0, type, x, y: -up, thread: spread(92, 138), half: what.half, bounce: !!what.bounce, crumble: what.crumble || 0 }, extra);
    // The hook in the branch: everything swings around it.
    item.hookX = x;
    item.hookY = -up - what.top - item.thread;
    level.ornaments.push(item);
    return item;
  }
  const step = (surface, how) => level.way.push({ x: surface.x, y: surface.y, surface, how: how || 'jump' });

  /** A stretch of a row that is crossed in a special way, with five stars along it. */
  function crossing(kind, at, leave, way, up, row, taken, came) {
    const ride = { kind, way, row, stars: [], opens: [] };
    const stars = (x0, x1, y) => { for (let k = 1; k <= 5; k++) ride.stars.push({ x: x0 + (x1 - x0) * k / 6, y: typeof y === 'function' ? y(k / 6) : y }); };
    level.rides.push(ride);
    if (kind === 'garland') {
      // From above the branch to the place where the row is left.
      const start = at + way * 150, end = leave - way * 150, rise = up + 250, low = up + 96;
      ride.points = [];
      for (let k = 0; k <= 40; k++) {
        const t = k / 40;
        ride.points.push([start + (end - start) * t, -(rise + (low - rise) * t) + Math.sin(Math.PI * t) * 74]);
      }
      for (let k = 1; k <= 5; k++) {
        const point = ride.points[Math.round(k * 40 / 6)];
        ride.stars.push({ x: point[0], y: point[1] - 88 });
      }
      level.garlands.push(ride);
      step({ x: ride.points[2][0], y: ride.points[2][1], half: 60, ride });
      taken.push([Math.min(start, end) - 60, Math.max(start, end)]);
      return;
    }
    const start = at + way * 330, end = leave - way * 210;
    taken.push([Math.min(start, end) - 120, Math.max(start, end) + 120]);
    if (kind === 'wind') {
      const line = -(up + 200);
      Object.assign(ride, { x0: Math.min(start, end), x1: Math.max(start, end), y0: line - 230, y1: -(up + 40), line, vx: way * 760, vy: 0 });
      level.winds.push(ride);
      stars(start + way * 200, end, line - 84);
      step({ x: at + way * 520, y: line, half: 60, ride });
    } else if (kind === 'biscuits') {
      const first = at + way * 545, last = leave - way * 330, count = Math.max(1, Math.round(Math.abs(last - first) / 205));
      ride.list = [];
      for (let k = 0; k <= count; k++) {
        const one = { type: 'biscuit', x: first + (last - first) * k / count, y: -up + Math.sin(k * 1.3) * 22, half: 82, still: true, crumble: 1.3 };
        level.biscuits.push(one);
        ride.list.push(one);
        step(one);
      }
      stars(first, last, -up - 150);
    } else if (kind === 'train') {
      const train = { type: 'train', train: true, moves: true, ride, way, half: 146, x0: at + way * 575, x1: leave - way * 650, y: -up - 4, speed: 0, away: 9 };
      train.x = train.goal = train.x0;
      ride.train = train;
      level.trains.push(train);
      stars(train.x0, train.x1, -up - 100);
      step(train);
    } else if (kind === 'melody') {
      // Bells with notes, the high ones a little higher; they are passed in the order of the tune.
      const tune = plan.cross.tunes[plan.cross.rows.indexOf(row)], count = tune.notes.length;
      const first = at + way * (came === 'bounce' ? 690 : 500), last = leave - way * 430, low = Math.min(...tune.notes);
      ride.list = tune.notes.map((note, k) => ornament('chime', first + (last - first) * k / (count - 1), up + (note - low) * 13 - 30, { row, note, tuned: k, thread: 96 }));
      Object.assign(ride, { order: tune.order.map(k => ride.list[k]), phrase: tune.phrase, done: false, next: 0, from: level.way.length });
      level.gates.push(ride);
      ride.order.forEach(item => step(item));
      for (const share of [0.17, 0.83]) level.decor.push({ name: 'angel', x: first + (last - first) * share, y: -(up + 455), row });
    } else if (kind === 'bridge') {
      // A bar that sinks under her and lets down a bridge, once or twice.
      const first = at + way * (came === 'bounce' ? 640 : 460), last = leave - way * 300, count = Math.max(1, Math.round(Math.abs(last - first) / 1150)), long = (last - first) / count;
      for (let k = 0; k < count; k++) {
        const x = first + long * k, x0 = x + way * 150, x1 = first + long * (k + 1) - (k < count - 1 ? way * 150 : 0);
        const bar = { type: 'pull', moves: true, half: 96, x, y: -up - 110, y0: -up - 110, y1: -up };
        const deck = { type: 'bridge', still: true, x: (x0 + x1) / 2, y: -up, half: Math.abs(x1 - x0) / 2, gone: Infinity };
        level.bridges.push({ bar, deck, open: 0, row });
        step(bar);
        step(deck);
      }
      stars(first, last, -up - 116);
    } else if (kind === 'rings') {
      // Wooden rings that swing on long ropes.
      const first = at + way * (came === 'bounce' ? 690 : 520), last = leave - way * 520, count = Math.max(1, Math.round(Math.abs(last - first) / 700));
      for (let k = 0; k <= count; k++) {
        const one = { type: 'hoop', hoop: true, moves: true, half: 60, hookX: first + (last - first) * k / count, hookY: -up - 600, long: 400, seat: 186, phase: k * 1.9 + row, angle: 0, ride };
        one.x = one.hookX;
        one.y = one.hookY + one.long + one.seat;
        level.hoops.push(one);
        step(one);
      }
      stars(first, last, t => -up - 230 - 40 * Math.sin(t * Math.PI));
    } else if (kind === 'trail') {
      // Steps of light: each shows up only when the star has come above it.
      const first = at + way * (came === 'bounce' ? 640 : 460), last = leave - way * 400, count = Math.max(2, Math.round(Math.abs(last - first) / 400));
      ride.list = [];
      for (let k = 0; k <= count; k++) {
        const one = { type: 'glim', x: first + (last - first) * k / count, y: -up - [0, 96, 20, 130, 60][k % 5], half: 88, still: true, gone: k ? Infinity : 0, trail: ride, place: k };
        ride.list.push(one);
        ride.stars.push({ x: one.x, y: one.y - 104 });
        step(one);
      }
      Object.assign(ride, { next: 0, star: { x: first, y: ride.list[0].y - 270 }, end: { x: leave, y: -up - 270 } });
      level.trails.push(ride);
    }
  }

  /** A board with a box to push. The way up hangs too high for a jump from the board. `s`: the side it is on. */
  function pushing(kind, x, up, s, row) {
    const board = { type: 'board', x, y: -up, half: 560, still: true, row };
    const gate = { row, kind: 'box', done: false, next: 0, from: level.way.length + 1, opens: [], side: s };
    // `goal`: where the box is wanted; `back`: how far it goes the wrong way, with room left behind it.
    let high = 0, start = x - s * 215;
    gate.goal = x + s * (kind === 'spring' ? 90 : 210);
    gate.back = x - s * 330;
    level.boards.push(board);
    step(board);
    if (kind === 'drop') {
      // On a ledge, too low for a jump to the way up; the box falls from its end to the right place.
      high = 130;
      gate.edge = x + s * 112;
      level.boards.push({ type: 'board', x: x - s * 172, y: -up - high, half: 284, still: true, row, ledge: high });
      start = x - s * 170;
      gate.back = x - s * 250;
    }
    const box = { type: kind === 'spring' ? 'springchest' : 'chest', x: start, y: -up - high - 190, half: 92, tall: 190, still: true, box: true, rest: -up - 190, vy: 0, gate, bounce: kind === 'spring' };
    level.boxes.push(box);
    Object.assign(gate, { box, board });
    level.gates.push(gate);
    step(box);
    return gate;
  }

  // Gifts on the floor, the first steps.
  for (const [x, type, up, wide] of plan.gifts) level.gifts.push({ type, x, y: -up, half: wide, still: true });
  const doorway = level.gifts[0];
  level.start = { x: doorway.x - plan.side * 620, y: 0 };
  step({ x: level.start.x, y: 0, half: 1e6, floor: true });
  step(doorway);

  let at = doorway.x + plan.side * 60, way = plan.side, came = 'floor', from = null, rails = 0;
  for (let row = 0; row < plan.rows; row++) {
    const up = plan.first + plan.step * row;
    const wide = half(up);
    const cross = plan.cross.rows.indexOf(row) >= 0 ? plan.cross.kind : '';
    const top = row === plan.rows - 1;
    const column = mix(LOW, HIGH, up / height), stair = column * 0.5;
    // Where the way leaves this row: a whole number of jumps away.
    if (came === 'steps') at = from + way * column * 0.6;
    if (came === 'wheel') at = from + way * 500;
    if (came === 'box') at = from + way * (380 + column * 0.8);
    const across = Math.min(wide * 0.5 + Math.abs(at), cross ? 2300 : plan.across);
    const lead = came === 'bounce' ? BESIDE : column;
    const jumps = Math.max(cross === 'melody' ? Math.ceil((2130 - lead) / column) : cross && cross !== 'garland' ? 2 : 0, Math.round((Math.min(across, wide * 0.62 - at * way) - lead) / column));
    let leave = top ? 0 : at + way * (lead + jumps * column);
    if (!top && Math.abs(leave) > wide) leave = at - way * lead;
    const taken = [];           // stretches of the row that stay free: [from, to]
    const fixed = [];           // ornaments whose place is decided: {x, type}

    if (came === 'bounce') {
      const limb = { type: row % 4 ? 'limb1' : 'limb2', x: at, y: -up, half: row % 4 ? 372 : 342, limb: true, still: true, row };
      level.limbs.push(limb);
      taken.push([at - 600, at + 600]);
      step(limb, 'bounce');
      if (plan.lift === 'basket') level.baskets[level.baskets.length - 1].limb = limb;
    } else if (came === 'steps') {
      // Never over the rails of a train.
      const aside = rails && rails === way ? way : -way;
      const gate = level.gates.filter(one => one.row === row - 1)[0], stairs = gate ? ['sash', 'sash'] : plan.stairs;
      const first = ornament(stairs[0], from + aside * stair, up - plan.step * 0.66, { stair: true, up: row });
      const second = ornament(stairs[1], from - way * 6, up - plan.step * 0.33, { stair: true, up: row, thread: 70 });
      second.hookY = second.y - KINDS[stairs[1]].top - 70;
      if (gate) { hide(first, gate); hide(second, gate); }
      step(first);
      step(second);
      const end = from + aside * (stair + 230);
      taken.push([Math.min(end, from - 270), Math.max(end, from + 270)]);
      if (Math.abs(leave - at) >= column * 0.7) fixed.push({ x: at });
      else leave = at;
    }
    if (came === 'box') {
      // One ornament above the box; its height is right only for somebody who stands on the box.
      const above = ornament(plan.stairs[0], from + way * 380, up - 112, { stair: true, thread: 80 });
      above.hookY = above.y - KINDS[plan.stairs[0]].top - 80;
      step(above);
      taken.push([from + way * 380 - 235, from + way * 380 + 235]);
      fixed.push({ x: at });
    }
    if (came === 'wheel') {
      const wheel = { wheel: true, x: from, y: -(up - plan.step / 2), radius: 215, turn: 0, way, half: 84, seats: [] };
      for (let k = 0; k < 4; k++) wheel.seats.push({ type: 'seat', of: wheel, angle: k * Math.PI / 2, half: 84, moves: true, x: from, y: wheel.y });
      level.wheels.push(wheel);
      step(wheel);
      taken.push([from - 450, from + 450]);
      fixed.push({ x: at });
    }
    if (cross) crossing(cross, at, leave, way, up, row, taken, came);

    const lift = !top && row % 2 === 0 ? '' : plan.lift, box = plan.boxes && plan.boxes[row];
    if (lift === 'basket') {
      const low = -up, high = -(up + plan.step + (top ? 45 : 0)) + 4;
      level.baskets.push({ type: 'basket', basket: true, moves: true, half: 96, x: leave, y: low, y0: low, y1: high, speed: 0, away: 9, side: leave > 0 ? -1 : 1 });
      fixed.push({ x: leave, empty: true });
    } else if (lift === 'seesaw') {
      // It stands on a thick branch of its own.
      level.shelves.push({ type: 'limb1', x: leave, y: -(up - 74), half: 372, limb: true, still: true, shelf: true });
      level.seesaws.push({ type: 'seesaw', seesaw: true, x: leave, y: -up, half: 205, still: true, tilt: 0.16, toss: 0, side: 1 });
      fixed.push({ x: leave, empty: true });
    } else if (box) {
      fixed.push({ x: leave, empty: true });
      taken.push([leave - 725, leave + 725]);
    } else fixed.push({ x: leave, type: KINDS[lift] ? lift : undefined, leave: true });
    if (lift === 'draft') level.winds.push({ draft: true, x0: leave - 205, x1: leave + 205, y0: -(up + plan.step + (top ? 45 : 0) - 8), y1: -(up + 46), vx: 0, vy: -780, row });

    // The rest of the row, on both sides of the fixed ornaments.
    const columns = [];
    const free = x => Math.abs(x) <= wide && fixed.every(f => Math.abs(f.x - x) > column * 0.86) &&
      taken.every(([a, b]) => x < a || x > b) && columns.every(c => Math.abs(c.x - x) > column * 0.86);
    for (const f of fixed) columns.push({ x: f.x, type: f.type, fixed: true, leave: f.leave, empty: f.empty });
    if (came === 'bounce') for (const side of [-1, 1]) if (free(at + side * BESIDE)) columns.push({ x: at + side * BESIDE });
    for (const f of fixed) {
      for (const side of [-1, 1]) for (let x = f.x + side * column; Math.abs(x) <= wide; x += side * column) if (free(x)) columns.push({ x });
    }
    for (let x = -wide; x <= wide; x += 40) if (free(x)) columns.push({ x });
    columns.sort((a, b) => a.x - b.x);
    if (lift === 'cabin') {
      // Many houses, and a light only in one.
      columns.filter(place => !place.leave).sort((a, b) => Math.abs(a.x - leave) - Math.abs(b.x - leave)).slice(0, 2).forEach(place => { place.type = 'cabin-dark'; });
    }
    const made = columns.filter(place => !place.empty).map(place => ornament(place.type || kind(), place.x + (place.fixed ? 0 : spread(-30, 30)),
      up + (place.fixed ? 0 : spread(row ? -64 : 0, 64)), { row, leave: place.leave }));

    // The way through the row.
    if (!cross) {
      const low = Math.min(at, leave) - 30, high = Math.max(at, leave) + 30;
      const passed = made.filter(item => item.x >= low && item.x <= high);
      if (way < 0) passed.reverse();
      passed.forEach(item => step(item));
    } else {
      const end = made.filter(item => item.leave)[0];
      if (end) step(end, 'slide');
    }
    if (lift === 'seesaw') step(level.seesaws[level.seesaws.length - 1]);
    if (lift === 'basket') step(level.baskets[level.baskets.length - 1]);
    if (box) pushing(box, leave, up, leave > 0 ? -1 : 1, row);
    from = leave;
    rails = cross === 'train' ? way : 0;
    came = lift ? 'bounce' : box ? 'box' : plan.wheels && plan.wheels.indexOf(row) >= 0 ? 'wheel' : 'steps';
    if (lift) at = clamp(leave, -wide, wide);
    way = leave > 0 ? -1 : leave < 0 ? 1 : -way;
  }

  const crown = { type: 'limb2', x: 0, y: -(height + plan.step + 45), half: 342, limb: true, still: true, crown: true, row: plan.rows };
  level.limbs.push(crown);
  step(crown, 'bounce');
  if (plan.lift === 'basket') level.baskets[level.baskets.length - 1].limb = crown;
  level.crown = { x: 0, y: crown.y };
  level.tip = crown.y - 790;

  // Two bouncing globes must not wait next to each other, and none in the middle of the way by mistake.
  level.ornaments.forEach((item, id) => { item.id = id; });
  level.rides.forEach((ride, g) => ride.stars.forEach((star, k) => { star.id = 'g' + g + '-' + (k + 1); }));
  // Things of the story wait on thick branches of the main way.
  plan.items.forEach(([name, order]) => {
    const limb = level.limbs[order];
    level.items.push({ name, x: limb.x + 150 * (limb.x > 0 ? -1 : 1), y: limb.y - 150 });
  });
  level.limbs.forEach((limb, order) => { if (!limb.crown) limb.lantern = order; });
  plan.surprises.forEach(([what, row, side, type]) => {
    const passed = level.way.map(node => node.surface);
    // Off the way, towards the end of its row; a row above or below will do when this one has none.
    const choice = [0, 1, -1, 2, -2].map(more => level.ornaments.filter(item => item.row === row + more && !item.leave && !item.surprise && passed.indexOf(item) < 0 && item.x * side > 0)
      .sort((a, b) => Math.abs(b.x) - Math.abs(a.x))).map(list => list[1] || list[0]).filter(Boolean)[0];
    if (!choice) return;
    choice.surprise = what;
    if (type) {
      const up = -choice.y;
      choice.type = type;
      choice.half = KINDS[type].half;
      choice.hookY = -up - KINDS[type].top - choice.thread;
    }
  });
  // In the tree that is still empty the hooks hang a little higher, there is room for anything.
  if (plan.build) for (const item of level.ornaments) { item.lift = item.bounce; item.thread += 30; item.hookY -= 30; }
  level.stars = level.rides.reduce((sum, ride) => sum + ride.stars.length, level.ornaments.length);
  return level;
}
