// How Bubu moves: she walks, jumps, glides on her small wings and slides on garlands.
import { clamp } from '../core/random.js';

const GRAVITY = 2550, RUN = 610, JUMP = 1400, BOUNCE = 2060;
const GLIDE = 235, FALL = 1150;       // the fastest she comes down, with and without wings
const LATE = 0.13, EARLY = 0.16;      // a jump asked for a bit too late or too early still counts
const EDGE = 46;                      // how far over the edge her feet still hold
const STEP = 1 / 120;

export class Bubu {
  constructor(world) {
    this.world = world;         // surfaces near a place, garlands, and what happens on them
    this.reset(0, 0);
  }

  reset(x, y) {
    this.x = x;
    this.y = y;
    this.vx = this.vy = 0;
    this.on = null;             // the surface under her feet
    this.ride = null;           // {garland, s, speed}
    this.wind = null;           // the wind she is in
    this.look = 1;
    this.air = 0;               // seconds since she left the ground
    this.wish = 9;              // seconds since a jump was asked for
    this.fallFrom = y;
    this.squash = 0;            // -1 pressed .. 1 stretched, with its speed
    this.squashSpeed = 0;
    this.gliding = false;
    this.jumped = false;
    this.locked = false;
    this.leftHoop = null;       // the ring she jumped from
    this.rest = 0;
    this.left = 0;
  }

  step(time, ask) {
    let rest = Math.min(time, 0.1) + this.left;
    while (rest >= STEP) {
      this.move(STEP, ask);
      ask = { way: ask.way, jump: ask.jump, down: ask.down, pressed: false };
      rest -= STEP;
    }
    this.left = rest;
  }

  move(t, ask) {
    this.squashSpeed += (-this.squash * 420 - this.squashSpeed * 17) * t;
    this.squash += this.squashSpeed * t;
    this.wish = ask.pressed ? 0 : this.wish + t;
    if (this.locked) return;
    if (this.ride) return this.slide(t);
    if (ask.way) this.look = ask.way;

    const wind = this.on ? null : this.world.windAt(this.x, this.y);
    if (wind !== this.wind) {
      this.wind = wind;
      if (wind) { this.jumped = false; this.world.happen('ride', this, wind); }
    }
    const goal = wind && wind.vx ? wind.vx : ask.way * RUN;
    const pull = (this.on ? (ask.way ? 4200 : 5200) : ask.way || wind ? 2900 : 1300) * t;
    this.vx += clamp(goal - this.vx, -pull, pull);
    this.x += this.vx * t;
    this.world.against(this, ask, t);
    const edge = this.world.level.plan.base + 260;
    if (Math.abs(this.x) > edge) { this.x = clamp(this.x, -edge, edge); this.vx = 0; }

    if (this.on) {
      this.air = 0;
      this.rest = Math.abs(this.vx) < 20 ? this.rest + t : 0;
      if (this.on.hoop) {
        // She sits in the ring and swings with it.
        this.x = this.on.x;
        this.y = this.on.y;
        this.vx = 0;
      } else if (Math.abs(this.x - this.world.surfaceX(this.on)) > this.on.half + EDGE) {
        this.fallFrom = this.y;
        this.on = null;
        this.vy = 0;
        this.jumped = false;
      } else this.y = this.world.surfaceY(this.on, this.x);
    } else this.air += t;

    if (this.wish < EARLY && (this.on || (this.air < LATE && !this.jumped))) { if (this.on && this.on.seesaw) this.throwUp(this.on); else this.jump(JUMP); }
    if (this.on) return;
    const hoop = this.vy > -900 && this.world.hoopAt(this);
    if (hoop) {
      this.x = hoop.x;
      this.y = hoop.y;
      this.vx = this.vy = 0;
      this.on = hoop;
      this.jumped = this.gliding = false;
      this.squash = -0.2;
      this.world.happen('land', this, hoop);
      return;
    }

    if (wind) {
      // The wind carries her: straight up, or along its line.
      const want = wind.vy || clamp((wind.line - this.y) * 3.2, -420, 420);
      this.vy += (want - this.vy) * (1 - Math.exp(-t * 7));
      this.y += this.vy * t;
      this.fallFrom = this.y;
      this.gliding = true;
      if (wind.vx) this.look = wind.way;
      return;
    }
    if (this.jumped && !ask.jump && this.vy < -520) this.vy = -520;
    this.vy += GRAVITY * t;
    const wasGliding = this.gliding;
    this.gliding = ask.jump && this.vy > 60;
    if (this.gliding && !wasGliding) this.world.happen('glide', this);
    const limit = this.gliding ? GLIDE : FALL;
    if (this.vy > limit) this.vy = Math.max(limit, this.vy - GRAVITY * 3 * t);
    const before = this.y;
    this.y += this.vy * t;
    if (this.vy > 0) this.land(before, ask);
  }

  jump(speed, quiet) {
    if (this.on) this.fallFrom = this.y;
    this.leftHoop = this.on && this.on.hoop ? this.on : null;
    if (this.leftHoop) this.vx = clamp(this.on.vx * 0.7 + this.look * 380, -RUN, RUN);
    this.on = null;
    this.vy = -speed;
    this.jumped = true;
    this.air = 1;
    this.wish = 9;
    this.squashSpeed = 7;
    this.rest = 0;
    if (!quiet) this.world.happen('jump', this);
  }

  /** High up, from something that bounces. */
  throwUp(thing) {
    this.jump(BOUNCE, true);
    this.jumped = false;       // a short press does not cut the flight
    this.world.happen('bounce', this, thing);
  }

  /** What she stood on is gone. */
  drop() {
    this.on = null;
    this.vy = 0;
    this.air = 0;
    this.jumped = false;
    this.fallFrom = this.y;
  }

  land(before, ask) {
    const surfaces = this.world.near(this.x, this.y);
    let best = null, height = Infinity;
    for (const surface of surfaces) {
      if (Math.abs(this.x - this.world.surfaceX(surface)) > surface.half + EDGE) continue;
      const y = this.world.surfaceY(surface, this.x);
      if (before <= y + (surface.moves ? 14 : 3) && this.y >= y && y < height) { best = surface; height = y; }
    }
    if (best) {
      const speed = this.vy;
      this.y = height;
      this.vy = 0;
      this.on = best;
      this.jumped = false;
      this.gliding = false;
      this.squash = -clamp(speed / 1600, 0.12, 0.5);
      this.squashSpeed = 0;
      this.world.happen('land', this, best);
      if (best.bounce) this.throwUp(best);
      return;
    }
    if (ask.down) return;
    for (const garland of this.world.level.garlands) {
      const place = this.world.onGarland(garland, this.x);
      if (!place || before > place.y + 6 || this.y < place.y) continue;
      this.ride = { garland, s: place.s, speed: Math.max(260, this.vx * garland.way) };
      this.gliding = false;
      this.world.happen('ride', this, garland);
      return;
    }
  }

  slide(t) {
    const ride = this.ride;
    ride.speed = Math.min(860, ride.speed + 620 * t);
    ride.s += ride.speed * t;
    this.look = ride.garland.way;
    const place = this.world.alongGarland(ride.garland, ride.s);
    this.x = place.x;
    this.y = place.y;
    this.slope = place.slope;
    if (this.wish < EARLY || place.end) {
      this.ride = null;
      this.vx = ride.garland.way * Math.min(RUN, ride.speed);
      this.jump(place.end && this.wish >= EARLY ? 560 : JUMP * 0.92, place.end);
      if (place.end) this.jumped = false;
      this.world.happen('leave', this, ride.garland);
    }
  }
}
