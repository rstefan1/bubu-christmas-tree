// A player without eyes: climbs a tree along its main way, to prove that its top can be reached.
import { World } from '../js/tree/world.js';

const STEP = 1 / 60;

/** Plays from the floor to the top. Returns how long it took and where it had trouble. `watch` is told of every step. */
export function climb(plan, clumsy, watch) {
  const kept = { stars: {}, items: {}, lantern: -1, done: false };
  const count = {};
  const world = new World(plan, kept, what => { count[what] = (count[what] || 0) + 1; });
  const way = world.level.way, bubu = world.bubu, tries = {};
  let time = 0, stuck = 0, last = -1, held = false;
  while (!world.finished && time < 1500) {
    const next = world.target(), on = bubu.on;
    if (world.at !== last) { last = world.at; stuck = 0; }
    stuck += STEP;
    if (stuck > (clumsy ? 120 : 25)) return { ok: false, time, at: world.at, node: [next.surface.type, next.x, next.y], on: world.support && [world.support.type, world.support.x, world.support.y], x: bubu.x, y: bubu.y, count };
    if (next.surface.empty) world.choose(Math.floor(Math.random() * 4));
    const spot = world.spot(), dx = spot.x - bubu.x;
    let aim = Math.abs(dx) > (on ? 26 : 14) ? Math.sign(dx) : 0;
    let jump = false;
    if (on) {
      const edge = on.half - (bubu.x - world.surfaceX(on)) * Math.sign(dx);
      const reach = next.surface.ride && next.surface.ride.points ? 260 : 560;
      jump = !held && (Math.abs(dx) < reach || (edge < 20 && !on.floor)) && !(clumsy && Math.random() < 0.85);
    } else if (!bubu.ride) jump = bubu.vy < 0 || Math.abs(dx) > 90;
    if (on) {
      const rise = bubu.y - spot.y;
      // On a train until it stops, on the see-saw until it throws, on the wheel until it is high, in the basket; and a seat must come first.
      if ((on.train && Math.abs(on.goal - on.x) > 2) || on.seesaw || on.basket) { aim = 0; jump = false; }
      if (on.type === 'seat' && (rise > 290 || Math.abs(dx) > 640)) { aim = 0; jump = false; }
      if (next.surface.wheel && (rise > 290 || rise < -40 || Math.abs(dx) > 150)) { aim = Math.abs(bubu.x - world.surfaceX(on)) > 20 ? Math.sign(world.surfaceX(on) - bubu.x) : 0; jump = false; }
      if (next.surface.train && Math.abs(dx) > 700 && next.surface.speed) { aim = 0; jump = false; }
      if (next.surface.box && !next.surface.gate.done && on.type === 'board') {
        // Over the box to its far side, then push.
        const box = next.surface, side = box.gate.side, behind = (bubu.x - box.x) * side < 0, lower = bubu.y - box.y > box.tall + 60;
        aim = behind && !lower ? side : -side;
        jump = !held && (lower ? Math.abs(bubu.x - box.x) < 330 : !behind && Math.abs(bubu.x - box.x) < 230);
      } else if (next.surface.box && on === next.surface && !on.gate.done) { aim = -on.gate.side; jump = false; }
      if (next.surface.gone) { aim = Math.abs(bubu.x - world.surfaceX(on)) > 20 ? Math.sign(world.surfaceX(on) - bubu.x) : 0; jump = false; }
    }
    if (on && jump) tries[world.at] = (tries[world.at] || 0) + 1;
    world.update(STEP, { way: bubu.ride ? 0 : aim, jump, pressed: jump && !held && !!on, down: false });
    if (watch) watch(world, aim, jump, time);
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
  const all = list.concat(world.level.limbs, world.level.gifts, world.level.shelves, world.level.seesaws, world.level.biscuits, world.level.boards, world.level.boxes, ...world.level.trails.map(trail => trail.list), { x: 0, y: 0, half: 1e6 });
  const lonely = list.filter(b => !all.some(a => a !== b && a.y - b.y < (a.bounce ? 760 : 330) && a.y - b.y > -900 && Math.abs(a.x - b.x) - a.half - b.half < (a.y - b.y > 100 ? 480 : 700)))
    .map(item => [item.type, item.row, Math.round(item.x)]);
  const rows = {};
  for (const item of list) rows[item.row] = (rows[item.row] || 0) + 1;
  return { found, lonely, rows, surprises: list.filter(item => item.surprise).map(item => [item.surprise, item.row, Math.round(item.x)]) };
}
