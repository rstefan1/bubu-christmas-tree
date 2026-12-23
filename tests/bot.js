// A player without eyes: climbs a tree along its main way, to prove that its top can be reached.
import { World } from '../js/tree/world.js';

const STEP = 1 / 60;

/** Plays from the floor to the top. Returns how long it took and where it had trouble. */
export function climb(plan, clumsy) {
  const kept = { stars: {}, items: {}, lantern: -1, done: false };
  const count = {};
  const world = new World(plan, kept, what => { count[what] = (count[what] || 0) + 1; });
  const way = world.level.way, bubu = world.bubu, tries = {};
  let time = 0, stuck = 0, last = -1, held = false;
  while (!world.finished && time < 1500) {
    const next = world.target(), on = bubu.on;
    if (world.at !== last) { last = world.at; stuck = 0; }
    stuck += STEP;
    if (stuck > (clumsy ? 120 : 25)) return { ok: false, time, at: world.at, node: next, on: world.support, x: bubu.x, y: bubu.y, count };
    const nx = next.surface.still || !next.surface.type ? next.x : world.surfaceX(next.surface);
    const dx = nx - bubu.x, aim = Math.abs(dx) > (on ? 26 : 14) ? Math.sign(dx) : 0;
    let jump = false;
    if (on) {
      const edge = on.half - (bubu.x - world.surfaceX(on)) * Math.sign(dx);
      const reach = next.surface.garland ? 260 : 560;
      jump = !held && (Math.abs(dx) < reach || (edge < 20 && !on.floor)) && !(clumsy && Math.random() < 0.85);
      if (jump) tries[world.at] = (tries[world.at] || 0) + 1;
    } else if (!bubu.ride) jump = bubu.vy < 0 || Math.abs(dx) > 90;
    world.update(STEP, { way: bubu.ride ? 0 : aim, jump, pressed: jump && !held && !!on, down: false });
    held = jump;
    time += STEP;
  }
  const hard = Object.keys(tries).filter(k => tries[k] > 3).map(k => ({ at: +k, tries: tries[k] }));
  return { ok: !!world.finished, time: Math.round(time), nodes: way.length, stars: world.count, allStars: world.level.stars, ornaments: world.level.ornaments.length, items: Object.keys(kept.items).length, lantern: kept.lantern, count, hard };
}

/** Ornaments that nobody could stand on or that hang through another one. */
export function crowded(plan) {
  const world = new World(plan, { stars: {}, items: {}, lantern: -1 });
  const list = world.level.ornaments, found = [];
  for (const a of list) for (const b of list) {
    if (a.id >= b.id) continue;
    if (Math.abs(a.x - b.x) < 175 && Math.abs(a.y - b.y) < 215) found.push([a.type, b.type, Math.round(a.x - b.x), Math.round(a.y - b.y), a.row, b.row]);
  }
  // Every ornament needs a neighbour from which a jump reaches it.
  const all = list.concat(world.level.limbs, world.level.gifts, { x: 0, y: 0, half: 1e6 });
  const lonely = list.filter(b => !all.some(a => a !== b && a.y - b.y < (a.bounce ? 760 : 330) && a.y - b.y > -900 && Math.abs(a.x - b.x) - a.half - b.half < (a.y - b.y > 100 ? 480 : 700)))
    .map(item => [item.type, item.row, Math.round(item.x)]);
  const rows = {};
  for (const item of list) rows[item.row] = (rows[item.row] || 0) + 1;
  return { found, lonely, rows, surprises: list.filter(item => item.surprise).map(item => [item.surprise, item.row, Math.round(item.x)]) };
}
