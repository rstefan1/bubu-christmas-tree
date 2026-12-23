// Starts the game and leads from one part to the next: title, tree, story, end.
//
// For testing (nothing is saved): ?test all lamps and buttons at hand, ?lantern=5 starts at a lantern,
// ?top starts under the story globe, ?perf shows the speed, ?plain draws without WebGL, ?webgl always with it.
import { Audio } from './audio/audio.js';
import { houseSong, storySong } from './audio/songs.js';
import { part, picture } from './core/assets.js';
import { createGfx } from './core/gfx.js';
import { Input } from './core/input.js';
import { save } from './core/save.js';
import { tellStory } from './story/globe.js';
import { Far } from './tree/far.js';
import { KINDS } from './tree/kinds.js';
import { Scenery } from './tree/scenery.js';
import { smallArt, View } from './tree/view.js';
import { World } from './tree/world.js';
import cottage from './trees/cottage.js';
import { ui, wait } from './ui/ui.js';
import { visitNook } from './ui/nook.js';

const { $, make } = ui;
const query = new URLSearchParams(location.search);
const testing = ['test', 'lantern', 'top', 'fresh'].some(word => query.has(word));
if (testing) save.forget();

const plan = cottage, canvas = $('game'), sound = new Audio();
const kept = save.tree(plan.id);
const gfx = createGfx(canvas, query.has('plain'));
const input = new Input($('pad'), $('jump'));
const game = { mode: 'loading', world: null, view: null, far: null, slow: 0, quality: 1 };
let art = null, sheets = null, last = 0;

sound.on = save.data.sound !== false;
sound.nook = name => {
  const now = sound.context && sound.context.currentTime, plate = /plate(\d)/.exec(name);
  if (!sound.context || !sound.on) return;
  if (plate) sound.box([72, 76, 79, 84][+plate[1]], now, 1, sound.effects);
  else if (name === 'stove') sound.noise(now, 0.9, 300, 700, 0.16, 0.8);
  else if (name === 'window') [84, 88, 91, 96].forEach((note, k) => sound.box(note, now + k * 0.07, 0.4, sound.effects));
  else sound.effect('item');
};
ui.onButton = () => { sound.wake(); sound.effect('button'); };

// ---- loading ----------------------------------------------------------------------------------

async function load() {
  let done = 0;
  const jobs = [
    picture(plan.folder + '/boughs'), picture(plan.folder + '/sprites'), picture('bubu/bubu'),
    picture(plan.folder + '/room.jpg'), picture(plan.folder + '/floor.jpg'),
    import('../assets/' + plan.folder + '/boughs.js'), import('../assets/' + plan.folder + '/sprites.js'), import('../assets/bubu/bubu.js'),
  ];
  const bar = document.querySelector('#bar span');
  jobs.forEach(job => job.then(() => { bar.style.width = 100 * ++done / (jobs.length + 1) + '%'; }));
  const [boughs, sprites, bubu, room, floor, boughPlaces, spritePlaces, bubuPlaces] = await Promise.all(jobs);
  sheets = { boughs, boughPlaces: boughPlaces.default, sprites, spritePlaces: spritePlaces.default, floor, bubu, bubuPlaces: bubuPlaces.default };
  ui.sheet = { image: sprites, places: sheets.spritePlaces };
  ui.fillPictures();
  if (document.fonts && document.fonts.load) await Promise.race([document.fonts.load('700 20px "Baloo 2"', 'aă'), wait(1.5)]);
  await wait(0.03);
  art = Object.assign({
    room: gfx.texture(room), sprites: gfx.texture(sprites), bubu: gfx.texture(bubu),
    spritePlaces: sheets.spritePlaces, bubuPlaces: sheets.bubuPlaces,
  }, smallArt(gfx));
}

// ---- the screen -------------------------------------------------------------------------------

function resize() {
  const width = innerWidth, height = innerHeight, small = Math.min(width, height);
  if (game.far && (game.mode === 'title' || game.mode === 'end')) game.far.aside = width > height ? 0.72 : 0.5;
  document.documentElement.style.setProperty('--text', Math.max(13, Math.min(26, small / 27 + 3)).toFixed(1) + 'px');
  // No more than 1080 lines: the pictures have no more detail than that.
  const ratio = Math.min(window.devicePixelRatio || 1, 2, Math.max(1, 1080 / Math.min(height, width * 1.4))) * game.quality;
  gfx.resize(Math.round(width * ratio), Math.round(height * ratio));
  game.ratio = ratio;
  if (game.view) {
    game.view.resize(canvas.width, canvas.height);
    placeCounter();
  }
}

function placeCounter() {
  const box = $('counter').getBoundingClientRect();
  if (box.width) game.view.counter = { x: (box.left + 28) * game.ratio, y: (box.top + box.height / 2) * game.ratio };
}

function touchButtons(shown) {
  const touch = game.touch || (window.matchMedia && matchMedia('(pointer: coarse)').matches);
  $('pad').hidden = $('jump').hidden = !(shown && touch);
}
addEventListener('touchstart', () => { if (!game.touch) { game.touch = true; touchButtons(game.mode === 'play'); } }, { passive: true });

let resizing = 0;
addEventListener('resize', () => { clearTimeout(resizing); resizing = setTimeout(resize, 120); });
addEventListener('orientationchange', () => setTimeout(resize, 350));
for (const kind of ['touchend', 'mousedown', 'keydown']) addEventListener(kind, () => sound.wake(), { passive: true });
document.addEventListener('visibilitychange', () => {
  sound.hush(document.hidden);
  if (document.hidden) { save.write(); if (game.mode === 'play') pause(); }
  last = 0;
  game.skip = 40;
});
document.addEventListener('contextmenu', event => event.preventDefault());
document.addEventListener('gesturestart', event => event.preventDefault());

// ---- what happens in the tree -----------------------------------------------------------------

const surprises = {
  birds: thing => { game.view.birds(thing.x, thing.y - 60); sound.effect('birds'); sound.effect('item'); save.data.album.birds = 1; ui.caption('O surpriză: păsări de hârtie!', 3); },
  room: () => { ui.caption('O căsuță în care poți intra!', 3); sound.effect('item'); save.data.album.room = 1; },
};

// Jumps, landings and stars are silent on purpose: heard hundreds of times they would tire.
function listen(what, thing, world) {
  const view = game.view, bubu = world.bubu;
  if (!view || game.mode !== 'play') return;
  if (what === 'star') {
    if (thing.thing) save.data.album[thing.thing.type] = 1;
    view.star(thing.x, thing.y, () => {
      game.shown = Math.min(world.count, (game.shown || 0) + 1);
      $('count').textContent = game.shown;
      const counter = $('counter');
      counter.classList.remove('hop');
      void counter.offsetWidth;
      counter.classList.add('hop');
    });
    game.dirty = true;
  } else if (what === 'land') hint(world, thing);
  else if (what === 'helper') sound.effect(what);
  else if (what === 'bounce') { view.burst(bubu.x, bubu.y, 14, [0.5, 0.75, 1], 300, 14); }
  else if (what === 'ride') sound.effect('ride');
  else if (what === 'lantern') {
    sound.effect('lantern');
    view.burst(thing.x - 139, thing.y - 160, 24, [1, 0.75, 0.4], 320, 17);
    view.jolly = 0.9;
    save.write();
  } else if (what === 'rescue') sound.effect('rescue');
  else if (what === 'item') {
    sound.effect('item');
    view.burst(thing.x, thing.y, 34, [1, 0.92, 0.7], 380, 18);
    view.jolly = 1.2;
    const found = Object.keys(world.kept.items).length;
    ui.caption(['', 'Ai găsit ceva pentru poveste!', 'Încă un lucru pentru poveste!', 'Ai găsit tot. Urcă până în vârf!'][found], 3.4);
    save.write();
  } else if (what === 'surprise') surprises[thing.surprise](thing);
  else if (what === 'crown') reachTop(world);
}

/** Short advice, only in the first climb and only where it is needed. */
function hint(world, thing) {
  if (kept.done || game.hints > 5) return;
  const tell = (order, text) => { if (game.hints === order) { game.hints++; ui.caption(text, 4.5); } };
  if (thing.type && /^gift/.test(thing.type)) tell(1, 'Sari pe globuri și adună steluțe!');
  if (thing.type && KINDS[thing.type] && world.count > 5) tell(2, $('jump').hidden ? 'Ține apăsat Space ca să planezi.' : 'Ține apăsat butonul ca să planezi.');
  if (thing.limb && thing.lantern !== undefined) tell(3, 'Dacă aluneci, te întorci la felinar.');
}

// ---- the parts of the game --------------------------------------------------------------------

function buildTree() {
  game.world = new World(plan, kept, listen);
  const scenery = new Scenery(game.world.level, sheets);
  game.scenery = scenery;
  game.view = new View(gfx, game.world, scenery, art);
  game.far = new Far(gfx, game.world, scenery, art);
  gfx.onRestore = () => scenery.drop();
}

const TREE = '<svg viewBox="0 0 24 28"><path d="M12 3l-5 7h2l-4 6h2l-4 7h18l-4-7h2l-4-6h2zM12 23v4"/></svg>';
const LOCK = '<svg viewBox="0 0 24 28"><path d="M7 13V9a5 5 0 0 1 10 0v4M5 13h14v11H5z"/></svg>';

function title() {
  game.mode = 'title';
  game.far.goal = kept.done ? 1 : 0;
  game.far.fall = -1;
  game.far.aside = innerWidth > innerHeight ? 0.72 : 0.5;
  if (game.far.time === 0) game.far.middle = game.far.aside;
  hud(false);
  const started = kept.done || kept.lantern >= 0 || Object.keys(kept.stars).length;
  const heading = make('h1', 'Bubu');
  heading.appendChild(make('small', 'și steaua din vârful bradului'));
  const trees = make('div.trees');
  for (let k = 1; k <= 10; k++) {
    const tree = make('div.tree' + (k === 1 ? '.open' : ''));
    tree.innerHTML = k === 1 ? TREE : LOCK;
    tree.appendChild(make('b', String(k)));
    trees.appendChild(tree);
  }
  const buttons = [make('button.big', started ? 'Continuă' : 'Începe', () => started ? play() : intro()), make('button.big.calm', 'Ornamente', () => album(title))];
  ui.card('title', [heading, make('div', [trees, make('div.row', buttons)])]);
}

async function intro() {
  game.mode = 'intro';
  game.far.aside = 0.5;
  ui.close();
  sound.play(houseSong);
  ui.caption('E Ajunul Crăciunului.');
  game.far.star = 1;
  game.far.goal = 1;
  await wait(2.6);
  ui.caption('Steaua din brad se stinge!');
  game.far.goal = 0;
  await wait(2.8);
  ui.caption('Rămâne doar o scânteie mică.');
  game.far.fall = 0;
  await wait(3.2);
  ui.caption('Ajut-o pe Bubu să urce!');
  await wait(2.4);
  ui.caption('');
  await play();
}

function hud(shown) {
  $('hud').hidden = !shown;
  touchButtons(shown);
  if (!shown) $('enter').hidden = true;
}

async function play() {
  ui.close();
  await ui.curtain(false);
  sound.play(houseSong);
  if (game.quality && !game.view.width) resize();
  game.world.home();
  game.view.resize(canvas.width, canvas.height);
  game.shown = game.world.count;
  $('count').textContent = game.shown;
  hud(true);
  placeCounter();
  input.release();
  input.enabled = true;
  game.mode = 'play';
  game.skip = 40;
  await wait(0.1);
  ui.curtain(true);
  if (!kept.done && game.hints === 0) {
    game.hints = 1;
    ui.caption($('pad').hidden ? 'Mergi cu săgețile. Sari cu Space.' : 'Mergi cu săgețile. Sari cu butonul roșu.', 5);
  }
}

function pause() {
  if (game.mode !== 'play') return;
  game.mode = 'pause';
  input.enabled = false;
  hud(false);
  ui.caption('');
  const music = make('button.big.calm', sound.on ? 'Oprește sunetul' : 'Pornește sunetul', () => {
    sound.toggle(!sound.on);
    save.data.sound = sound.on;
    save.write();
    music.textContent = sound.on ? 'Oprește sunetul' : 'Pornește sunetul';
  });
  ui.card('dim.pause', [make('h2', 'Pauză'), make('button.big', 'Joacă', resume), music,
    make('button.big.calm', 'Ornamente', () => album(() => { game.mode = 'play'; pause(); })),
    make('button.big.calm', 'Acasă', async () => { save.write(); ui.close(); await ui.curtain(false); title(); ui.curtain(true); })]);
}

function resume() {
  ui.close();
  hud(true);
  input.release();
  input.enabled = true;
  game.mode = 'play';
  last = 0;
}

function album(back) {
  const list = make('div.album');
  const add = (name, label, found) => {
    const box = make('div' + (found ? '' : '.hidden'), [ui.picture(name), make('span', found ? label : '?')]);
    list.appendChild(box);
  };
  for (const name of Object.keys(KINDS)) if (name !== 'house') add(name, KINDS[name].name, save.data.album[name]);
  add('house', 'Surpriză: căsuța', save.data.album.room);
  add('bird-up', 'Surpriză: păsările', save.data.album.birds);
  ui.card('dim', [make('h2', 'Ornamentele găsite'), list, make('button.big', 'Înapoi', () => back())]);
}

async function enterNook() {
  game.mode = 'nook';
  input.enabled = false;
  hud(false);
  const place = sheets.bubuPlaces['bubu-front'];
  await visitNook(plan.folder, part(sheets.bubu, place), sound);
  resume();
}
$('enter').addEventListener('click', () => { ui.onButton(); enterNook(); });
$('menu').addEventListener('click', () => { ui.onButton(); pause(); });
addEventListener('keydown', event => {
  if (event.repeat) return;
  if (event.code === 'Escape' || event.code === 'KeyP') { if (game.mode === 'play') pause(); else if (game.mode === 'pause') resume(); }
  if (event.code === 'Enter' && game.mode === 'play' && !$('enter').hidden) { event.preventDefault(); enterNook(); }
});

async function reachTop(world) {
  if (kept.done) return;
  input.enabled = false;
  sound.effect('crown');
  game.view.jolly = 3;
  game.view.burst(world.level.crown.x, world.level.crown.y - 190, 60, [1, 0.85, 0.5], 520, 20);
  // What was passed by is brought by the spark, so that the story is whole.
  const missing = world.level.items.filter(item => !kept.items[item.name]);
  for (const item of missing) kept.items[item.name] = 1;
  ui.caption(missing.length ? 'Scânteia a adus tot ce lipsea!' : 'Ai ajuns la globul-poveste!', 2.6);
  await wait(2.8);
  game.mode = 'story';
  hud(false);
  sound.play(storySong);
  await tellStory(plan.id, plan.folder, sound);
  kept.done = true;
  save.write();
  await finish(world);
}

/** "o steluță", "7 steluțe", "42 de steluțe" */
function stars(count) {
  const last = count % 100;
  return count === 1 ? 'o steluță' : count + (count === 0 || (last > 0 && last < 20) ? ' steluțe' : ' de steluțe');
}

async function finish(world) {
  await ui.curtain(false);
  game.mode = 'end';
  game.far.star = 0;
  game.far.goal = 0;
  game.far.aside = game.far.middle = innerWidth > innerHeight ? 0.72 : 0.5;
  ui.curtain(true);
  sound.play(houseSong);
  await wait(1.2);
  sound.effect('crown');
  game.far.goal = 1;
  ui.caption('Steaua s-a aprins din nou!', 3.4);
  await wait(3.6);
  const left = world.level.stars - world.count;
  ui.card('ending', [make('h2', 'Bravo, ai ajuns în vârf!'), make('p', left ? 'Ai adunat ' + stars(world.count) + '.' : 'Ai adunat toate steluțele!'),
    make('div.row', [make('button.big', left ? 'Mai caut în brad' : 'Mă plimb prin brad', stay), make('button.big.calm', 'Acasă', () => title())])]);
}

/** After the end the tree stays open: she can go anywhere. */
async function stay() {
  await play();
  ui.caption('Coboară și caută ce a rămas stins!', 4);
}

// ---- time -------------------------------------------------------------------------------------

const meter = query.has('perf') ? document.body.appendChild(make('pre')) : null;
if (meter) meter.style.cssText = 'position:absolute;right:8px;bottom:0;font:14px monospace;color:#fff;background:#000a;padding:4px;pointer-events:none';
const times = [];

/** Slow devices get fewer pixels: the time of the last hundred pictures decides. */
function watch(frame, work) {
  if (game.skip > 0) { game.skip--; return; }
  times.push(frame);
  game.work = (game.work || work) * 0.95 + work * 0.05;
  if (times.length < 100) return;
  times.sort((a, b) => a - b);
  const usual = times[50], slow = times[85];
  if (meter) meter.textContent = gfx.kind + ' ' + canvas.width + 'x' + canvas.height + '\n' + (1000 / usual).toFixed(0) + ' fps, slow ' + slow.toFixed(0) + ' ms, js ' + game.work.toFixed(1) + ' ms';
  times.length = 0;
  if (usual > 24 && game.quality > 0.5 && game.mode === 'play') {
    game.quality = game.quality > 0.8 ? 0.72 : 0.5;
    game.view.effort = game.quality < 0.6 ? 0 : 0.6;
    $('shade').hidden = game.quality < 0.6;
    try { localStorage.setItem('bubu-christmas-tree:quality', JSON.stringify([game.quality, Date.now()])); } catch (error) { /* only this time then */ }
    resize();
    game.skip = 60;
  }
}

function tick(now) {
  requestAnimationFrame(tick);
  if (gfx.lost || document.hidden) return;
  const frame = last ? now - last : 16;
  last = now;
  const time = Math.min(0.05, frame / 1000), before = performance.now();
  if (game.mode === 'play') {
    game.world.update(time, input.read());
    game.view.draw(time);
    const on = game.world.bubu.on;
    const door = !!(on && on.surprise === 'room');
    if ($('enter').hidden === door) $('enter').hidden = !door;
    if (game.dirty && (game.autosave = (game.autosave || 0) + time) > 4) { game.autosave = 0; game.dirty = false; save.write(); }
  } else if (game.mode === 'title' || game.mode === 'intro' || game.mode === 'end') game.far.draw(time, canvas.width, canvas.height);
  watch(frame, performance.now() - before);
}

async function start() {
  try {
    const slow = JSON.parse(localStorage.getItem('bubu-christmas-tree:quality'));
    if (slow && Date.now() - slow[1] < 30 * 864e5) game.quality = slow[0];
  } catch (error) { /* starts with full quality */ }
  await load();
  game.hints = 0;
  if (query.has('lantern')) kept.lantern = +query.get('lantern');
  if (query.has('top')) kept.lantern = 6;
  buildTree();
  game.view.effort = game.quality < 0.6 ? 0 : game.quality < 1 ? 0.6 : 1;
  resize();
  if (query.has('test') || query.has('debug')) window.tree = { game, save, input, gfx, sound, play, pause, title, album, enterNook, reachTop, finish };
  title();
  requestAnimationFrame(tick);
  ui.curtain(true);
}

start().catch(error => {
  console.error(error);
  $('loading').textContent = 'Jocul nu s-a încărcat. Reîncarcă pagina.';
});
