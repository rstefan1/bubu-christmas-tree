// Starts the game and leads from one part to the next: title, tree, story, end.
//
// For testing (nothing is saved): ?test all lamps and buttons at hand, ?lantern=5 starts at a lantern,
// ?top starts under the story globe, ?tree=3 opens a tree, ?perf shows the speed, ?plain draws without WebGL, ?webgl always with it.
import { Audio } from './audio/audio.js';
import { SONGS } from './audio/songs.js';
import { part, picture } from './core/assets.js';
import { createGfx } from './core/gfx.js';
import { Input } from './core/input.js';
import { Pace } from './core/pace.js';
import { save } from './core/save.js';
import { tellStory } from './story/globe.js';
import { orderStory } from './story/order.js';
import { LAST, STORIES } from './story/texts.js';
import { Far } from './tree/far.js';
import { KINDS } from './tree/kinds.js';
import { Scenery } from './tree/scenery.js';
import { smallArt, View } from './tree/view.js';
import { World } from './tree/world.js';
import { COUNT, TREES } from './trees/index.js';
import { ui, wait } from './ui/ui.js';
import { news, visitLittle } from './ui/little.js';
import { visitNook } from './ui/nook.js';

const { $, make } = ui;
const query = new URLSearchParams(location.search);
const testing = ['test', 'lantern', 'top', 'fresh', 'tree'].some(word => query.has(word));
if (testing) save.forget();

const canvas = $('game'), sound = new Audio();
let plan = null, kept = null;         // the tree she is in, and what was done in it
const gfx = createGfx(canvas, query.has('plain'));
const input = new Input($('pad'), $('jump'));
const game = { mode: 'loading', world: null, view: null, far: null };

/** What a slow device draws: fewer pixels and fewer sparks. */
const pace = new Pace(2);
const detail = () => [
  { sharp: 1, effort: 1 },
  { sharp: 0.72, effort: 0.6 },
  { sharp: 0.5, effort: 0 }
][pace.level];
/** The least pixels: a laptop shows large ones, so it keeps more of them than a phone. */
const LEAST = matchMedia('(pointer: coarse)').matches ? 0 : 640000;
let art = null, sheets = null, bubu = null, last = 0;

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

const opened = id => testing || id === 1 || save.tree(id - 1).done;

/** Loads the pictures of a tree and grows it. Only one tree is kept in memory. */
async function openTree(id) {
  const next = TREES.filter(tree => tree.id === id)[0];
  let done = 0;
  const jobs = [
    picture(next.folder + '/boughs'), picture(next.folder + '/sprites'), bubu ? bubu.image : picture('bubu/bubu'),
    picture(next.folder + '/room.jpg'), picture(next.folder + '/floor.jpg'),
    import('../assets/' + next.folder + '/boughs.js'), import('../assets/' + next.folder + '/sprites.js'), import('../assets/bubu/bubu.js'),
    next.grand ? picture(next.folder + '/room-lit.jpg') : null,
  ].map(job => Promise.resolve(job));
  const bar = document.querySelector('#bar span');
  jobs.forEach(job => job.then(() => { bar.style.width = 100 * ++done / (jobs.length + 1) + '%'; }));
  bar.style.width = '4%';
  const [boughs, sprites, bubuImage, room, floor, boughPlaces, spritePlaces, bubuPlaces, lit] = await Promise.all(jobs);
  sheets = { boughs, boughPlaces: boughPlaces.default, sprites, spritePlaces: spritePlaces.default, floor, bubu: bubuImage, bubuPlaces: bubuPlaces.default };
  ui.sheet = { image: sprites, places: sheets.spritePlaces };
  if (!bubu) ui.fillPictures();
  if (document.fonts && document.fonts.load) await Promise.race([document.fonts.load('700 20px "Baloo 2"', 'aă'), wait(1.5)]);
  await wait(0.03);
  if (!bubu) bubu = Object.assign({ image: bubuImage, bubu: gfx.texture(bubuImage), bubuPlaces: sheets.bubuPlaces }, smallArt(gfx));
  if (game.far) {
    game.far.free();
    game.scenery.drop();
    gfx.free(art.room);
    if (art.lit) gfx.free(art.lit);
    gfx.free(art.sprites);
  }
  art = { room: gfx.texture(room), lit: lit && gfx.texture(lit), sprites: gfx.texture(sprites), spritePlaces: sheets.spritePlaces, bubu: bubu.bubu, bubuPlaces: bubu.bubuPlaces, cord: bubu.cord, shade: bubu.shade };
  plan = next;
  kept = save.tree(id);
  if (query.has('lantern')) kept.lantern = +query.get('lantern');
  if (query.has('top')) kept.lantern = 6;
  save.data.tree = id;
  game.told = {};
  buildTree();
  game.view.effort = detail().effort;
  game.view.grown = TREES.filter(tree => save.tree(tree.id).done).length;
  resize();
}

/** Goes to the title with another tree behind it. */
async function change(id) {
  await ui.curtain(false);
  game.mode = 'loading';
  try {
    await openTree(id);
  } catch (error) {
    console.error(error);
    ui.caption('Bradul nu s-a încărcat. Mai încearcă!', 4);
  }
}

// ---- the screen -------------------------------------------------------------------------------

function resize() {
  const width = innerWidth, height = innerHeight, small = Math.min(width, height);
  if (game.far && (game.mode === 'title' || game.mode === 'end')) game.far.aside = width > height ? 0.72 : 0.5;
  document.documentElement.style.setProperty('--text', Math.max(13, Math.min(26, small / 27 + 3)).toFixed(1) + 'px');
  // No more than 1080 lines: the pictures have no more detail than that.
  const whole = Math.min(window.devicePixelRatio || 1, 2, Math.max(1, 1080 / Math.min(height, width * 1.4)));
  const ratio = whole * Math.max(detail().sharp, Math.min(1, Math.sqrt(LEAST / (width * height)) / whole));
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

const touchScreen = () => game.touch || !!(window.matchMedia && matchMedia('(pointer: coarse)').matches);

function touchButtons(shown) {
  $('pad').hidden = $('jump').hidden = !(shown && touchScreen());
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
  pace.rest(4);
});
document.addEventListener('contextmenu', event => event.preventDefault());
document.addEventListener('gesturestart', event => event.preventDefault());

// ---- what happens in the tree -----------------------------------------------------------------

const surprises = {
  birds: thing => { game.view.birds(thing.x, thing.y - 60); sound.effect('birds'); sound.effect('item'); save.data.album.birds = 1; ui.caption('O surpriză: păsări de hârtie!', 3); },
  room: () => { ui.caption('O căsuță în care poți intra!', 3); sound.effect('item'); save.data.album.room = 1; },
  squirrel: thing => { game.view.squirrel(thing.x, thing.y); surprise('squirrel', 'O surpriză: o veveriță!'); },
  aurora: () => { game.view.aurora = 16; surprise('aurora', 'O surpriză: lumini pe cer!'); },
  sweets: thing => { game.view.sweets(thing.x, thing.y); surprise('sweets', 'O surpriză: plouă cu bomboane!'); },
  dance: thing => { game.view.dance(thing.x, thing.y); surprise('dance', 'O surpriză: omuleții dansează!'); },
  plane: thing => { game.view.plane(thing.x, thing.y); surprise('plane', 'O surpriză: un avion de lemn!'); },
  doves: thing => { game.view.birds(thing.x, thing.y - 60); sound.effect('birds'); surprise('doves', 'O surpriză: porumbei albi!'); },
  meteors: () => { game.view.meteors(); surprise('meteors', 'O surpriză: stele căzătoare!'); },
  figure: () => { game.view.figure = 11; surprise('figure', 'O surpriză: o buburuză din stele!'); },
  kitten: thing => { game.view.burst(thing.x, thing.y, 30, [1, 0.8, 0.5], 380, 17); surprise('kitten', 'O surpriză: o pisicuță!', 'tune'); },
  mouse: thing => { game.view.burst(thing.x, thing.y, 30, [1, 0.85, 0.7], 380, 17); surprise('mouse', 'O surpriză: un șoricel de pânză!', 'tune'); },
  skylamps: () => { game.view.skylamps(); surprise('skylamps', 'O surpriză: felinare zburătoare!'); },
  hedgehog: thing => { game.view.burst(thing.x, thing.y, 30, [1, 0.7, 0.4], 380, 17); surprise('hedgehog', 'O surpriză: un arici!', 'tune'); },
  apples: () => { game.view.apples(); surprise('apples', 'O surpriză: plouă cu mere!'); },
  friends: thing => { game.view.friends(thing.x, thing.y); surprise('friends', 'O surpriză: toți prietenii dansează!', 'tune'); },
  bows: () => { game.view.bows(); surprise('bows', 'O surpriză: plouă cu funde!'); },
  carillon: thing => { game.world.swing(thing.x, thing.y); surprise('carillon', 'O surpriză: toți clopoții sună!', 'carillon'); },
  musicbox: thing => { game.view.burst(thing.x, thing.y, 40, [1, 0.8, 0.5], 420, 18); surprise('musicbox', 'O surpriză: cutia cântă!', 'tune'); },
};

function surprise(name, text, effect) {
  ui.caption(text, 3.2);
  sound.effect(effect || 'item');
  save.data.album[name] = 1;
}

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
    if (plan.snow) view.burst(thing.x, thing.y + 40, 14, [0.85, 0.93, 1], 230, 16);
    game.dirty = true;
  } else if (what === 'hang') {
    view.burst(thing.x, thing.y + 60, 10, GLITTER, 260, 13);
    game.dirty = true;
    if (thing === world.goal.surface) hint(world, thing);
  } else if (what === 'land') hint(world, thing);
  else if (what === 'crumble') view.crumble(thing);
  else if (what === 'gust') view.gust(thing);
  else if (what === 'train') sound.effect('train');
  else if (what === 'chime') {
    // Only the bells of the tune are heard, and only when it is their turn.
    if (thing.right || thing.gate.done) sound.effect('chime', thing.item.note);
    if (thing.right) view.burst(thing.item.x, thing.item.y + 60, 22, [1, 0.88, 0.5], 330, 15);
  } else if (what === 'melody') {
    setTimeout(() => sound.phrase(thing.phrase), 500);
    view.jolly = 1.6;
    for (const item of thing.opens) view.burst(item.x, item.y, 26, [0.9, 0.95, 1], 340, 16);
    advise('sash');
  } else if (what === 'thump') {
    sound.effect('thump');
    view.burst(thing.x, thing.y + thing.tall, 16, [1, 0.86, 0.6], 260, 13);
  } else if (what === 'bridge') {
    sound.effect('thump');
    view.burst(thing.deck.x, thing.deck.y, 26, [1, 0.86, 0.55], 380, 15);
    advise('crossed');
  } else if (what === 'box') {
    view.burst(thing.box.x, thing.box.y, 20, [1, 0.84, 0.5], 320, 15);
    advise(thing.box.bounce ? 'spring' : 'climb');
  } else if (what === 'row') { if (thing > 0) advise('row'); }
  else if (what === 'helper') sound.effect(what);
  else if (what === 'bounce') { view.burst(bubu.x, bubu.y, 14, [0.5, 0.75, 1], 300, 14); }
  else if (what === 'ride') { if (!thing.draft) sound.effect('ride'); }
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

const GLITTER = [1, 0.86, 0.5];

/** Says one of the hints of the tree, once, in the first climb. */
function advise(name) {
  const text = !kept.done && (plan.hints || {})[name];
  if (!text || game.told[name]) return;
  game.told[name] = 1;
  ui.caption(text, 4.5);
}

/** Short advice, only in the first climb and only where it is needed. */
function hint(world, thing) {
  if (kept.done) return;
  const next = world.target().surface;
  if (thing.type && /^gift/.test(thing.type)) advise('gift');
  if (thing.crumble) advise('crumble');
  if (thing.leave && plan.lift === 'draft') advise('draft');
  if (next.ride && next.ride.kind === 'wind') advise('wind');
  if (next.train) advise('train');
  if (next.wheel) advise('wheel');
  if (next.seesaw) advise('seesaw');
  if (next.note) advise('melody');
  if (next.type === plan.lift) advise(plan.lift);
  if (next.trail) advise('trail');
  if (next.empty) advise(next.lift ? 'lift' : 'build');
  if (next.type === 'pull') advise('bridge');
  if (next.basket) advise('basket');
  if (next.hoop) advise('rings');
  if (next.box && !next.gate.done) advise(next.bounce ? 'spring' : next.gate.edge === undefined ? 'push' : 'drop');
  if (plan.id > 1 || game.hints > 5) return;
  const tell = (order, text) => { if (game.hints === order) { game.hints++; ui.caption(text, 4.5); } };
  if (thing.type && KINDS[thing.type] && world.count > 5) tell(1, $('jump').hidden ? 'Ține apăsat Space ca să planezi.' : 'Ține apăsat butonul ca să planezi.');
  if (thing.limb && thing.lantern !== undefined) tell(2, 'Dacă aluneci, te întorci la felinar.');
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
  for (let k = 1; k <= COUNT; k++) {
    const there = TREES.filter(tree => tree.id === k)[0], open = there && opened(k), done = there && save.tree(k).done;
    const color = done ? '.gold' : open ? ['.red', '.green', '.blue'][k % 3] : '.ice';
    const tree = make((open ? 'button' : 'div') + '.tree.ball' + color + (open ? '.open' : '') + (k === plan.id ? '.here' : ''), open ? String(k) : null, open ? async () => {
      if (k === plan.id) return;
      await change(k);
      title();
      ui.curtain(true);
    } : null);
    if (!open) tree.innerHTML = LOCK;
    if (open) tree.setAttribute('aria-label', there.name);
    trees.appendChild(tree);
  }
  const total = save.stars(), name = make('p.name', plan.name);
  if (total) name.appendChild(make('small', ' · ' + stars(total)));
  const own = ui.ball('gold', 'Brăduțul lui Bubu', little);
  if (news()) own.classList.add('fresh');
  const buttons = [ui.ball('red', started ? 'Continuă' : 'Începe', () => started || plan.id > 1 ? play(!started) : intro()), ui.ball('green', 'Ornamente', () => album(title)), own];
  ui.card('title', [heading, make('div.menu', [make('div', [name, make('div.branch'), trees]), make('div.balls', buttons)])]);
}

/** Bubu's own little tree. */
async function little() {
  game.mode = 'little';
  try {
    await visitLittle(part(sheets.bubu, sheets.bubuPlaces['bubu-front']), sound);
  } catch (error) {
    console.error(error);
    ui.caption('Brăduțul nu s-a încărcat. Mai încearcă!', 4);
  }
  title();
}

// ---- the tray of the last tree -----------------------------------------------------------------

/** Shows what can be hung on the next hook. */
function showTray(shown) {
  const box = $('tray'), world = game.world;
  if (!plan || !plan.build || !shown) { box.hidden = true; game.tray = ''; return; }
  const list = world.tray, now = list ? list.join(' ') : 'rest';
  box.hidden = false;
  if (now === game.tray) return;
  game.tray = now;
  box.classList.toggle('rest', !list);
  if (!list) return;
  box.textContent = '';
  list.forEach((type, k) => {
    const button = ui.make('button', [ui.picture(KINDS[type].on ? type + '-on' : type, 90), ui.make('b', String(k + 1))], () => { button.blur(); choose(k); });
    button.setAttribute('aria-label', KINDS[type].name);
    box.appendChild(button);
  });
}

function choose(slot) {
  if (game.mode === 'play' && plan.build) game.world.choose(slot);
}

// ---- the keys, drawn ---------------------------------------------------------------------------

const ARROWS = ['M15 5l-7 7 7 7', 'M9 5l7 7-7 7'];

/** Pictures of the keys, with what they do. */
function drawKeys() {
  const group = (name, keys, label) => make('div.key-group.' + name, [make('div', keys), make('span', label)]);
  const arrows = ARROWS.map((path, k) => {
    const key = make('span.key.' + (k ? 'right' : 'left'));
    key.innerHTML = '<svg viewBox="0 0 24 24"><path d="' + path + '"/></svg>';
    return key;
  });
  return make('div.keys', [group('walk', arrows, 'Mergi'), group('leap', [make('span.key.long.space', 'Space')], 'Sari')]);
}

/** At the first steps the keys stay on the screen until she has walked and jumped. */
function teach() {
  if (game.lesson) return;
  game.lesson = { walk: 0, leap: 0, over: 0 };
  $('keys').textContent = '';
  $('keys').appendChild(drawKeys());
  showLesson(true);
}

function showLesson(shown) {
  const lesson = game.lesson, on = shown && lesson && lesson.over < 1, touch = !$('pad').hidden;
  $('keys').hidden = !on || touch;
  $('pad').classList.toggle('learn', !!(on && touch && lesson.walk < 0.35));
  $('jump').classList.toggle('learn', !!(on && touch && !lesson.leap));
}

function learn(ask, time) {
  const lesson = game.lesson;
  if (!lesson || lesson.over >= 1) return;
  if (ask.way) lesson.walk += time;
  if (ask.jump) lesson.leap = 1;
  const light = (name, on, what) => { const node = $('keys').querySelector(name); if (node) node.classList.toggle(what, on); };
  light('.left', ask.way < 0, 'down');
  light('.right', ask.way > 0, 'down');
  light('.space', ask.jump, 'down');
  light('.walk', lesson.walk >= 0.35, 'done');
  light('.leap', !!lesson.leap, 'done');
  if (lesson.walk >= 0.35 && lesson.leap) lesson.over += time;
  showLesson(true);
}

async function intro() {
  game.mode = 'intro';
  game.far.aside = 0.5;
  ui.close();
  sound.play(SONGS.house);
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
  showLesson(shown);
  if (!shown) $('enter').hidden = true;
  showTray(shown);
}

/** `first`: she sees this tree for the first time. */
async function play(first) {
  ui.close();
  await ui.curtain(false);
  sound.play(SONGS[plan.song]);
  if (!game.view.width) resize();
  game.world.home();
  game.view.resize(canvas.width, canvas.height);
  game.shown = game.world.count;
  $('count').textContent = game.shown;
  hud(true);
  placeCounter();
  input.release();
  input.enabled = true;
  game.mode = 'play';
  pace.rest(1);
  await wait(0.1);
  ui.curtain(true);
  teach();
  if (first === true && plan.intro) {
    const here = plan;
    for (const line of plan.intro) {
      if (plan === here && game.mode === 'play') ui.caption(line, 3.4);
      await wait(3.6);
    }
  }
  if (plan.id === 1 && !kept.done && game.hints === 0) {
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
  const music = ui.ball('blue', sound.on ? 'Oprește sunetul' : 'Pornește sunetul', () => {
    sound.toggle(!sound.on);
    save.data.sound = sound.on;
    save.write();
    music.firstChild.textContent = sound.on ? 'Oprește sunetul' : 'Pornește sunetul';
  });
  ui.card('dim.pause', [make('h2', 'Pauză'), ui.hang([ui.ball('red', 'Joacă', resume), music,
    ui.ball('green', 'Ornamente', () => album(() => { game.mode = 'play'; pause(); })),
    ui.ball('gold', 'Meniul principal', goHome)]), touchScreen() ? null : drawKeys()]);
}

/** Back to the title from anywhere in the tree; she goes on from her last lantern. */
async function goHome() {
  if (game.mode !== 'play' && game.mode !== 'pause') return;
  game.mode = 'leaving';
  input.enabled = false;
  save.write();
  ui.close();
  ui.caption('');
  await ui.curtain(false);
  title();
  ui.curtain(true);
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
    const box = make('div' + (found ? '' : '.hidden'), [ui.picture(KINDS[name] && KINDS[name].on ? name + '-on' : name), make('span', found ? label : '?')]);
    list.appendChild(box);
  };
  for (const name of plan.album) add(name, KINDS[name].name, save.data.album[name]);
  for (const name of Object.keys(plan.found)) add(plan.found[name][0], plan.found[name][1], save.data.album[name]);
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
$('home').addEventListener('click', () => { ui.onButton(); goHome(); });
$('menu').addEventListener('click', () => { ui.onButton(); pause(); });
addEventListener('keydown', event => {
  if (event.repeat) return;
  const digit = /^(?:Digit|Numpad)([1-4])$/.exec(event.code);
  if (digit) choose(digit[1] - 1);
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
  sound.play(SONGS[(STORIES[plan.id] || {}).song || 'story']);
  if (plan.grand) await orderStory(sound);
  else await tellStory(plan.id, plan.folder, sound);
  kept.done = true;
  save.write();
  await (plan.grand ? finale(world) : finish(world));
}

/** The end of the whole story: the spark becomes the star, and the village is full of light. */
async function finale(world) {
  const far = game.far;
  await ui.curtain(false);
  game.mode = 'end';
  far.star = far.goal = far.light = far.bright = far.globes = 0;
  far.rise = -1;
  far.aside = far.middle = 0.5;
  sound.play(null);
  ui.curtain(true);
  await wait(1.4);
  ui.caption('Scânteia a crescut mult.', 2.6);
  await wait(2.8);
  ui.caption('Acum urcă în vârf!', 2.8);
  far.rise = 0;
  await wait(3.1);
  sound.effect('crown');
  far.goal = 1;
  ui.caption('Scânteia s-a făcut stea!', 3.2);
  await wait(2.2);
  sound.play(SONGS.grand);
  far.bright = 1;
  await wait(1.6);
  ui.caption('Tot satul e plin de lumină!', 3.2);
  await wait(3);
  for (let k = 0; k < 9; k++) {
    far.globes = k + 1;
    await wait(0.42);
  }
  ui.caption('Toate poveștile strălucesc!', 3.2);
  await wait(3.8);
  for (const line of LAST) {
    ui.caption(line.text, 4.2);
    await wait(4.6);
  }
  far.aside = innerWidth > innerHeight ? 0.72 : 0.5;
  game.view.grown = TREES.length;
  const left = world.level.stars - world.count;
  ui.card('ending', [make('h2', 'Crăciun binecuvântat!'), make('p', 'Ai aprins steaua, Bubu îți mulțumește!'),
    make('div.balls', [ui.ball('red', 'Brăduțul lui Bubu', little), ui.ball('green', left ? 'Mai caut în brad' : 'Mă plimb prin brad', stay), ui.ball('gold', 'Meniul principal', () => title())])]);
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
  sound.play(SONGS[plan.song]);
  game.view.grown = TREES.filter(tree => save.tree(tree.id).done).length;
  await wait(1.2);
  sound.effect('crown');
  game.far.goal = 1;
  ui.caption('Steaua s-a aprins din nou!', 3.4);
  await wait(3.6);
  ui.caption('Și scânteia a crescut!', 3);
  await wait(3);
  const next = TREES.filter(tree => tree.id === plan.id + 1)[0];
  // The pictures of the next tree come meanwhile.
  if (next) for (const name of ['/boughs', '/sprites', '/room.jpg']) picture(next.folder + name).catch(() => {});
  const left = world.level.stars - world.count;
  ui.card('ending', [make('h2', 'Bravo, ai ajuns în vârf!'), make('p', left ? 'Ai adunat ' + stars(world.count) + '.' : 'Ai adunat toate steluțele!'),
    make('div.balls', [next && ui.ball('red', 'Următorul brad', async () => { await change(next.id); play(!Object.keys(kept.stars).length); }),
      ui.ball(next ? 'green' : 'red', left ? 'Mai caut în brad' : 'Mă plimb prin brad', stay), ui.ball('gold', 'Meniul principal', () => title())])]);
}

/** After the end the tree stays open: she can go anywhere. */
async function stay() {
  await play();
  ui.caption(plan.grand ? 'Plimbă-te prin bradul tău!' : 'Coboară și caută ce a rămas stins!', 4);
}

// ---- time -------------------------------------------------------------------------------------

const meter = query.has('perf') ? document.body.appendChild(make('pre')) : null;
if (meter) meter.style.cssText = 'position:absolute;right:8px;bottom:0;font:14px monospace;color:#fff;background:#000a;padding:4px;pointer-events:none';
const times = [];

/** For `?perf`: the speed of the last hundred pictures. */
function show(frame, work) {
  times.push(frame);
  game.work = (game.work || work) * 0.95 + work * 0.05;
  if (times.length < 100) return;
  times.sort((a, b) => a - b);
  const usual = times[50], slow = times[85];
  meter.textContent = gfx.kind + ' ' + canvas.width + 'x' + canvas.height + '\n' + (1000 / usual).toFixed(0) + ' fps, slow ' + slow.toFixed(0) + ' ms, js ' + game.work.toFixed(1) + ' ms';
  times.length = 0;
}

/** Slow devices draw less, until they are fast again. */
function watch(seconds) {
  if (game.mode !== 'play' || !pace.measure(seconds)) return;
  game.view.effort = detail().effort;
  $('shade').hidden = !detail().effort;
  resize();
}

function tick(now) {
  requestAnimationFrame(tick);
  if (gfx.lost || document.hidden) return;
  const frame = last ? now - last : 16;
  last = now;
  const time = Math.min(0.05, frame / 1000), before = performance.now();
  if (game.mode === 'play') {
    const ask = input.read();
    learn(ask, time);
    game.world.update(time, ask);
    game.view.draw(time);
    const on = game.world.bubu.on;
    const door = !!(on && on.surprise === 'room');
    if ($('enter').hidden === door) $('enter').hidden = !door;
    if (plan.build) showTray(true);
    if (game.dirty && (game.autosave = (game.autosave || 0) + time) > 4) { game.autosave = 0; game.dirty = false; save.write(); }
  } else if (game.mode === 'title' || game.mode === 'intro' || game.mode === 'end') game.far.draw(time, canvas.width, canvas.height);
  if (meter) show(frame, performance.now() - before);
  watch(frame / 1000);
}

async function start() {
  // Earlier versions remembered one slow moment for a month.
  try { localStorage.removeItem('bubu-christmas-tree:quality'); } catch (error) { /* nothing was remembered */ }
  game.hints = 0;
  const wanted = +query.get('tree') || save.data.tree || 1;
  await openTree(TREES.some(tree => tree.id === wanted) && opened(wanted) ? wanted : 1);
  if (query.has('test') || query.has('debug')) window.tree = { game, pace, save, input, gfx, sound, play, pause, title, album, enterNook, reachTop, finish, finale, little, change, get plan() { return plan; } };
  title();
  requestAnimationFrame(tick);
  ui.curtain(true);
}

start().catch(error => {
  console.error(error);
  $('loading').textContent = 'Jocul nu s-a încărcat. Reîncarcă pagina.';
});
