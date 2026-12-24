// The whole tree seen from far away: on the title, at the beginning and at the end.
import { clamp } from '../core/random.js';
import { KINDS, LIGHTS } from './kinds.js';

export class Far {
  constructor(gfx, world, scenery, art) {
    this.gfx = gfx;
    this.world = world;
    this.art = art;
    const small = scenery.overview(1024);
    this.small = { texture: gfx.texture(small.canvas), scale: small.scale, x: small.x, y: small.y };
    this.time = 0;
    this.star = world.kept.done ? 1 : 0;      // how strong the star burns
    this.goal = this.star;
    this.middle = this.aside = 0.5;           // where the tree stands across the screen
    this.fall = -1;                           // the spark on its way down: 0..1
    this.rise = -1;                           // the spark on its way up, at the end of the last tree: 0..1
    this.light = this.bright = this.star;     // how much of the village is lit, and how much it should be
    this.globes = 0;                          // story globes that shine
  }

  sprite(name, x, y, scale, alpha) {
    const place = this.art.spritePlaces[name], s = scale * place[6];
    this.gfx.draw(this.art.sprites, place[0], place[1], place[2], place[3], s, 0, 0, s, x - s * place[4], y - s * place[5], alpha === undefined ? 1 : alpha);
  }

  draw(time, width, height) {
    const gfx = this.gfx, room = this.art.room, small = this.small, level = this.world.level;
    this.time += time;
    this.star += clamp(this.goal - this.star, -time * 0.7, time * 0.7);
    this.middle += (this.aside - this.middle) * Math.min(1, time * 3);
    if (this.fall >= 0) this.fall = Math.min(1, this.fall + time / 2.6);
    gfx.begin(0, 0, 1);
    const cover = Math.max(width / room.width, height / room.height);
    gfx.draw(room, 0, 0, room.width, room.height, cover, 0, 0, cover, (width - room.width * cover) / 2, height - room.height * cover, 1);
    this.light += clamp(this.bright - this.light, -time * 0.4, time * 0.4);
    if (this.rise >= 0) this.rise = Math.min(1, this.rise + time / 3);
    const lit = this.art.lit;
    if (lit && this.light > 0) gfx.draw(lit, 0, 0, lit.width, lit.height, cover, 0, 0, cover, (width - lit.width * cover) / 2, height - lit.height * cover, this.light);
    const tall = small.texture.height, k = Math.min(height * (width > height ? 0.97 : 0.84) / tall, width * 1.25 / small.texture.width);
    const k0 = k;
    const left = width * this.middle - small.texture.width * k / 2, top = height - tall * k;
    const s = small.scale * k, px = x => left + (x + small.x) * s, py = y => top + (y + small.y) * s;
    const tx = px(0), ty = py(level.tip + 235);
    if (this.star > 0.02) gfx.glow(tx, ty, height * 0.75, [1, 0.74, 0.36], this.star * 0.55);
    gfx.draw(small.texture, 0, 0, small.texture.width, tall, k, 0, 0, k, left, top, 1);
    const stars = this.world.kept.stars;
    for (const item of level.ornaments) {
      if (item.empty) continue;
      const x = px(item.hookX), y = py(item.hookY + item.thread);
      if (stars[item.id]) gfx.glow(x, y + 190 * s, 620 * s, LIGHTS[item.type], 0.34 + 0.12 * Math.sin(this.time * 1.4 + item.id));
      this.sprite(KINDS[item.type].on && (stars[item.id] || this.star > 0.5) ? item.type + '-on' : item.type, x, y, s);
    }
    for (const garland of level.garlands) for (let i = 2; i < 40; i += 3) gfx.glow(px(garland.points[i][0]), py(garland.points[i][1]), 300 * s, [[1, 0.4, 0.3], [1, 0.75, 0.3], [0.4, 0.9, 0.6], [0.4, 0.7, 1]][i % 4], 0.6 + 0.3 * Math.sin(this.time * 2.4 + i));
    if (this.star > 0.01) gfx.glow(tx, ty, height * (0.20 + 0.012 * Math.sin(this.time * 2)), [1, 0.86, 0.5], this.star);
    const size = s * 1.9;
    this.sprite('top-off', tx, ty, size, 1);
    if (this.star > 0) this.sprite('top-on', tx, ty, size, this.star);
    const big = Math.min(height, width * 1.1) / 3300;
    for (let k = 0; k < this.globes; k++) {
      // The globes of the nine stories shine from both sides of the tree.
      const up = k / 8, side = k === 8 ? 0 : k % 2 ? 1 : -1, y = ty + (top + tall * k0 - ty) * (0.90 - 0.74 * up), half = (y - ty) * 0.42 + height * 0.05, x = clamp(tx + side * half, big * 300, width - big * 300);
      gfx.glow(x, y, big * 430, [1, 0.8, 0.42], 0.8 + 0.1 * Math.sin(this.time * 2 + k));
      this.sprite('story-globe', x, y, big, 1);
    }
    if (this.rise >= 0 && this.rise < 1) {
      const t = this.rise * this.rise * (3 - 2 * this.rise), x = tx + Math.sin(t * 12) * width * 0.07 * (1 - t), y = py(-120) + (ty - py(-120)) * t;
      gfx.glow(x, y, height * (0.12 + 0.12 * t), [1, 0.8, 0.4], 1);
      this.sprite('spark', x, y, height / 1100 * (1 + t), 1);
    }
    if (this.fall >= 0) {
      const t = this.fall, x = tx + Math.sin(t * 9) * width * 0.05 * (1 - t) + (px(level.start.x) - tx) * t * t, y = ty + (py(-120) - ty) * t * t;
      gfx.glow(x, y, height * 0.10, [1, 0.8, 0.4], 0.9);
      this.sprite('spark', x, y, height / 1500, 1);
    }
    // It snows in front of everything.
    for (let k = 0; k < 90; k++) {
      const near = 0.5 + (k % 6) * 0.2, size = height / 1000 * (5 + 7 * near);
      const x = (k * 173.3 * height / 700 + (Math.sin(this.time * 0.5 + k) * 26 + this.time * 14 * near) * height / 900) % (width + 40) - 20;
      const y = (k * 97.7 * height / 700 + this.time * height * 0.055 * near) % (height + 40) - 20;
      gfx.glow(x, y, size, [0.92, 0.96, 1], 0.55 + 0.3 * near);
    }
    gfx.end();
  }

  free() {
    this.gfx.free(this.small.texture);
  }
}
