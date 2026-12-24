// Bubu's own little tree. What was earned in the big trees is hung in it, wherever the child likes.
import { picture } from '../core/assets.js';
import { save } from '../core/save.js';
import { ui } from './ui.js';

// [name, how it is earned]: `tree` at the top of a tree, one of a kind; `stars` with so many stars, as many as she likes.
const THINGS = [
  ['house', { tree: 1 }], ['robin', { tree: 2 }], ['heart', { tree: 3 }], ['horse', { tree: 4 }], ['trio', { tree: 5 }], ['moon', { tree: 6 }], ['velvet', { tree: 7 }], ['linenbird', { tree: 8 }], ['hedgehog', { tree: 9 }], ['top', { tree: 10 }],
  ['ruby', { stars: 10 }], ['candy', { stars: 40 }], ['bow', { stars: 80 }], ['pinecone', { stars: 130 }], ['honey', { stars: 190 }], ['cane', { stars: 260 }], ['goldbell', { stars: 340 }], ['lamp', { stars: 430 }], ['paperstar', { stars: 530 }], ['boxwine', { stars: 640 }], ['strawstar', { stars: 760 }], ['apple', { stars: 880 }],
];
const MANY = 70, SIZE = 0.55 / 1080;      // pieces at most; how large they are next to the tree
let sheet = null, tree = null;

const earned = how => how.tree ? save.tree(how.tree).done : save.stars() >= how.stars;

/** What was not shown yet, for a mark on the button. */
export const news = () => THINGS.filter(([name, how]) => earned(how) && !(save.data.seen || {})[name]).length;

function draw(name) {
  const place = sheet.places[name], canvas = document.createElement('canvas');
  canvas.width = place[2];
  canvas.height = place[3];
  canvas.getContext('2d').drawImage(sheet.image, place[0], place[1], place[2], place[3], 0, 0, place[2], place[3]);
  return canvas;
}

/** Shows the little tree. Resolves when the child goes back. */
export async function visitLittle(bubuPicture, sound) {
  if (!sheet) {
    const [image, places, fir] = await Promise.all([picture('little/sprites'), import('../../assets/little/sprites.js'), picture('little/tree')]);
    sheet = { image, places: places.default };
    tree = fir;
  }
  const pieces = save.data.little = save.data.little || [], seen = save.data.seen = save.data.seen || {};
  const stage = ui.make('div.stage'), fir = ui.make('div.fir', [tree]), lights = ui.make('div.lights'), shelf = ui.make('div.things');
  let chosen = null, drag = null;
  bubuPicture.className = 'guest';
  fir.appendChild(lights);
  stage.appendChild(fir);
  stage.appendChild(bubuPicture);
  for (let row = 0; row < 7; row++) for (let k = 0; k <= 3 + row; k++) {
    // Small lamps on wires that hang from side to side.
    const t = k / (3 + row), wide = 0.10 + 0.115 * row, lamp = document.createElement('i');
    lamp.className = 'c' + (k + row) % 4;
    lamp.style.left = 50 + (t * 2 - 1) * wide * 50 + '%';
    lamp.style.top = 17 + row * 10 + Math.sin(Math.PI * t) * 2.6 + (row % 2 ? t : 1 - t) * 2.4 + '%';
    lamp.style.animationDelay = -(k * 0.37 + row * 0.6) + 's';
    lights.appendChild(lamp);
  }

  const box = () => fir.getBoundingClientRect();
  const spot = event => (event.changedTouches && event.changedTouches[0]) || event;

  /** Puts a piece on the page where it belongs. */
  function show(piece) {
    const node = piece.node = draw(piece.n), place = sheet.places[piece.n];
    node.className = 'piece';
    node.style.height = place[3] * SIZE * 100 + '%';
    move(node, piece);
    fir.appendChild(node);
    const take = event => {
      event.preventDefault();
      event.stopPropagation();
      choose(null);
      fir.appendChild(node);
      begin(piece, spot(event));
    };
    node.addEventListener('mousedown', take);
    node.addEventListener('touchstart', take, { passive: false });
  }
  const move = (node, piece) => { node.style.left = piece.x * 100 + '%'; node.style.top = piece.y * 100 + '%'; };
  const store = () => { save.data.little = pieces.map(one => ({ n: one.n, x: +one.x.toFixed(3), y: +one.y.toFixed(3) })); save.write(); };

  function begin(piece, at) {
    drag = { piece, x: at.clientX, y: at.clientY, far: 0 };
    piece.node.classList.add('held');
  }
  function follow(event) {
    if (!drag) return;
    event.preventDefault();
    const at = spot(event), area = box();
    drag.far = Math.max(drag.far, Math.hypot(at.clientX - drag.x, at.clientY - drag.y));
    if (drag.far < 7) return;
    drag.piece.x = (at.clientX - area.left) / area.width;
    drag.piece.y = (at.clientY - area.top) / area.height;
    move(drag.piece.node, drag.piece);
  }
  function drop() {
    if (!drag) return;
    const { piece, far, fresh } = drag;
    drag = null;
    piece.node.classList.remove('held');
    const inside = piece.x > -0.12 && piece.x < 1.12 && piece.y > -0.03 && piece.y < 1.02;
    if (fresh && far < 7) { away(piece); choose(piece.n); return; }      // only touched: the next touch on the tree puts it there
    if (!inside) away(piece);
    refresh();
    store();
  }
  function away(piece) {
    if (piece.node.parentNode) piece.node.parentNode.removeChild(piece.node);
    pieces.splice(pieces.indexOf(piece), 1);
  }

  function choose(name) {
    chosen = name;
    refresh();
  }
  const used = name => pieces.some(piece => piece.n === name);

  function refresh() {
    for (const node of Array.from(shelf.children)) {
      const name = node.getAttribute('data-name');
      node.classList.toggle('chosen', name === chosen);
      node.classList.toggle('used', node.hasAttribute('data-one') && used(name));
    }
  }

  function put(name, x, y) {
    if (pieces.length >= MANY) { ui.caption('Brăduțul e plin!', 2.5); return null; }
    const piece = { n: name, x, y };
    pieces.push(piece);
    show(piece);
    return piece;
  }

  for (const [name, how] of THINGS) {
    const open = earned(how), node = ui.make('div.kind' + (open ? '' : '.shut') + (open && !seen[name] ? '.new' : ''), [draw(name)]);
    node.setAttribute('data-name', name);
    if (how.tree) node.setAttribute('data-one', '');
    if (open) {
      seen[name] = 1;
      const take = event => {
        event.preventDefault();
        sound.wake();
        if (how.tree && used(name)) return;
        const at = spot(event), area = box(), piece = put(name, (at.clientX - area.left) / area.width, (at.clientY - area.top) / area.height);
        if (!piece) return;
        choose(null);
        begin(piece, at);
        drag.fresh = true;
      };
      node.addEventListener('mousedown', take);
      node.addEventListener('touchstart', take, { passive: false });
    } else node.appendChild(ui.make('b', how.tree ? 'Bradul ' + how.tree : how.stars + ' ★'));
    shelf.appendChild(node);
  }
  const touch = event => {
    if (!chosen) return;
    event.preventDefault();
    const at = spot(event), area = box();
    if (put(chosen, (at.clientX - area.left) / area.width, (at.clientY - area.top) / area.height)) store();
    if (THINGS.filter(one => one[0] === chosen)[0][1].tree) choose(null);
    refresh();
  };
  stage.addEventListener('mousedown', touch);
  stage.addEventListener('touchstart', touch, { passive: false });
  const ends = [['mousemove', follow], ['touchmove', follow], ['mouseup', drop], ['touchend', drop], ['touchcancel', drop]];
  for (const [kind, work] of ends) document.addEventListener(kind, work, { passive: false });

  return new Promise(resolve => {
    const lamp = ui.make('button.big.calm', save.data.lamps ? 'Stinge luminile' : 'Aprinde luminile', () => {
      save.data.lamps = !save.data.lamps;
      fir.classList.toggle('lit', save.data.lamps);
      lamp.textContent = save.data.lamps ? 'Stinge luminile' : 'Aprinde luminile';
      save.write();
    });
    const back = ui.make('button.big', 'Înapoi', () => {
      for (const [kind, work] of ends) document.removeEventListener(kind, work);
      store();
      ui.caption('');
      ui.close();
      resolve();
    });
    fir.classList.toggle('lit', !!save.data.lamps);
    ui.card('little', [stage, ui.make('div.chest', [ui.make('h2', 'Brăduțul lui Bubu'), shelf, ui.make('div.row', [lamp, back])])]);
    pieces.slice().forEach(piece => { if (sheet.places[piece.n]) show(piece); else pieces.splice(pieces.indexOf(piece), 1); });
    refresh();
    save.write();
    if (!pieces.length) ui.caption(THINGS.some(one => earned(one[1])) ? 'Trage un ornament în brăduț!' : 'Adună steluțe și primești ornamente!', 4.5);
  });
}
