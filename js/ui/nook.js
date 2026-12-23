// The surprise: a room inside the little house. Whatever is touched answers.
import { ui } from './ui.js';

const PLACES = [
  ['window', 9, 24, 20, 36, 'Fereastra'], ['stove', 74, 20, 20, 60, 'Soba'], ['chest', 36, 60, 28, 20, 'Lada'],
  ...[0, 1, 2, 3].map(k => ['plate' + k, 38.2 + k * 6.6, 28, 6, 11, 'Farfuria ' + (k + 1)]),
];

export function visitNook(folder, bubuPicture, sound) {
  return new Promise(resolve => {
    const room = ui.make('div.nook');
    room.style.backgroundImage = 'url(assets/' + folder + '/nook.jpg)';
    for (const [name, left, top, width, height, label] of PLACES) {
      const spot = ui.make('button.spot.' + name.replace(/\d/, ''), null, () => {
        spot.classList.remove('on');
        void spot.offsetWidth;
        spot.classList.add('on');
        sound.nook(name);
        if (name === 'chest') fly(room);
      });
      spot.setAttribute('aria-label', label);
      spot.style.cssText = 'left:' + left + '%;top:' + top + '%;width:' + width + '%;height:' + height + '%';
      room.appendChild(spot);
    }
    bubuPicture.className = 'guest';
    room.appendChild(bubuPicture);
    ui.card('dim.inside', [room, ui.make('button.big', 'Înapoi în brad', () => { ui.close(); resolve(); })]);
  });
}

function fly(room) {
  for (let k = 0; k < 6; k++) {
    const star = ui.picture('star', 34);
    star.className = 'flyer';
    star.style.left = 42 + k * 3 + '%';
    star.style.animationDelay = k * 0.09 + 's';
    star.style.setProperty('--to', (k - 2.5) * 60 + 'px');
    room.appendChild(star);
    setTimeout(() => { if (star.parentNode) room.removeChild(star); }, 2400);
  }
}
