// Grows the plan of a tree: which ornaments hang in it, where, and the way to its top.
//
// The tree has rows of ornaments, very long at its foot and short near the top. From every row
// something leads to the next one: a bouncing globe under a thick branch, or two ornaments like stairs.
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
  const level = { plan, height, half, ornaments: [], limbs: [], garlands: [], gifts: [], items: [], way: [], crown: null };
  let last = '';

  function kind() {
    let chosen = last;
    while (chosen === last) chosen = plan.kinds[Math.floor(next() * plan.kinds.length)];
    last = chosen;
    return chosen;
  }
  function ornament(type, x, up, extra) {
    const what = KINDS[type];
    const item = Object.assign({ id: 0, type, x, y: -up, thread: spread(92, 138), half: what.half, bounce: !!what.bounce }, extra);
    // The hook in the branch: everything swings around it.
    item.hookX = x;
    item.hookY = -up - what.top - item.thread;
    level.ornaments.push(item);
    return item;
  }
  const step = (surface, how) => level.way.push({ x: surface.x, y: surface.y, surface, how: how || 'jump' });

  // Gifts on the floor, the first steps.
  for (const [x, type, up, wide] of plan.gifts) level.gifts.push({ type, x, y: -up, half: wide, still: true });
  const doorway = level.gifts[0];
  level.start = { x: doorway.x - plan.side * 620, y: 0 };
  step({ x: level.start.x, y: 0, half: 1e6, floor: true });
  step(doorway);

  let at = doorway.x + plan.side * 60, way = plan.side, came = 'floor', from = null;
  for (let row = 0; row < plan.rows; row++) {
    const up = plan.first + plan.step * row;
    const wide = half(up);
    const slide = plan.garlands.indexOf(row) >= 0;
    const top = row === plan.rows - 1;
    const column = mix(LOW, HIGH, up / height), stair = column * 0.5;
    // Where the way leaves this row: a whole number of jumps away.
    if (came === 'steps') at = from + way * column * 0.6;
    const across = Math.min(wide * 0.5 + Math.abs(at), slide ? 2300 : plan.across);
    const lead = came === 'bounce' ? BESIDE : column;
    const jumps = Math.max(0, Math.round((Math.min(across, wide * 0.62 - at * way) - lead) / column));
    let leave = top ? 0 : at + way * (lead + jumps * column);
    if (!top && Math.abs(leave) > wide) leave = at - way * lead;
    const taken = [];           // stretches of the row that stay free: [from, to]
    const fixed = [];           // ornaments whose place is decided: {x, type}

    if (came === 'bounce') {
      const limb = { type: row % 4 ? 'limb1' : 'limb2', x: at, y: -up, half: row % 4 ? 372 : 342, limb: true, still: true, row };
      level.limbs.push(limb);
      taken.push([at - 600, at + 600]);
      step(limb, 'bounce');
    } else if (came === 'steps') {
      const first = ornament('bell', from - way * stair, up - plan.step * 0.66, { stair: true });
      const second = ornament('ivory', from - way * 6, up - plan.step * 0.33, { stair: true, thread: 70 });
      second.hookY = second.y - KINDS.ivory.top - 70;
      step(first);
      step(second);
      const aside = from - way * (stair + 230);
      taken.push([Math.min(aside, from - 270), Math.max(aside, from + 270)]);
      if (Math.abs(leave - at) >= column * 0.7) fixed.push({ x: at });
      else leave = at;
    }
    if (slide) {
      // A garland to slide on, from above the branch to the place where the row is left.
      const start = at + way * 150, end = leave - way * 150, rise = up + 250, low = up + 96;
      const points = [];
      for (let k = 0; k <= 40; k++) {
        const t = k / 40;
        points.push([start + (end - start) * t, -(rise + (low - rise) * t) + Math.sin(Math.PI * t) * 74]);
      }
      const garland = { points, way, row, stars: [] };
      level.garlands.push(garland);
      taken.push([Math.min(start, end) - 60, Math.max(start, end) - 0]);
      step({ x: points[2][0], y: points[2][1], half: 60, garland }, 'jump');
    }
    const bounce = !top && row % 2 === 1;
    fixed.push({ x: leave, type: bounce || top ? 'blue' : undefined, leave: true });

    // The rest of the row, on both sides of the fixed ornaments.
    const columns = [];
    const free = x => Math.abs(x) <= wide && fixed.every(f => Math.abs(f.x - x) > column * 0.86) &&
      taken.every(([a, b]) => x < a || x > b) && columns.every(c => Math.abs(c.x - x) > column * 0.86);
    for (const f of fixed) columns.push({ x: f.x, type: f.type, fixed: true, leave: f.leave });
    if (came === 'bounce') for (const side of [-1, 1]) if (free(at + side * BESIDE)) columns.push({ x: at + side * BESIDE });
    for (const f of fixed) {
      for (const side of [-1, 1]) for (let x = f.x + side * column; Math.abs(x) <= wide; x += side * column) if (free(x)) columns.push({ x });
    }
    for (let x = -wide; x <= wide; x += 40) if (free(x)) columns.push({ x });
    columns.sort((a, b) => a.x - b.x);
    const made = columns.map(place => ornament(place.type || kind(), place.x + (place.fixed ? 0 : spread(-30, 30)),
      up + (place.fixed ? 0 : spread(row ? -64 : 0, 64)), { row, leave: place.leave }));

    // The way through the row.
    if (!slide) {
      const low = Math.min(at, leave) - 30, high = Math.max(at, leave) + 30;
      const passed = made.filter(item => item.x >= low && item.x <= high);
      if (way < 0) passed.reverse();
      passed.forEach(item => step(item));
    } else {
      step(made.filter(item => item.leave)[0], 'slide');
    }
    from = leave;
    came = bounce ? 'bounce' : 'steps';
    if (bounce) at = clamp(leave, -wide, wide);
    way = leave > 0 ? -1 : leave < 0 ? 1 : -way;
  }

  const crown = { type: 'limb2', x: 0, y: -(height + plan.step + 45), half: 342, limb: true, still: true, crown: true, row: plan.rows };
  level.limbs.push(crown);
  step(crown, 'bounce');
  level.crown = { x: 0, y: crown.y };
  level.tip = crown.y - 790;

  // Two bouncing globes must not wait next to each other, and none in the middle of the way by mistake.
  level.ornaments.forEach((item, id) => { item.id = id; });
  level.garlands.forEach((garland, g) => {
    for (let k = 1; k <= 5; k++) {
      const point = garland.points[Math.round(k * 40 / 6)];
      garland.stars.push({ id: 'g' + g + '-' + k, x: point[0], y: point[1] - 88 });
    }
  });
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
  level.stars = level.ornaments.length + level.garlands.length * 5;
  return level;
}
