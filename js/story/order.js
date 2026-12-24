// At the top of the last tree: nine pictures of the whole story are put in order, three at a time.
import { ui, wait } from '../ui/ui.js';
import { ORDER } from './texts.js';

const mixed = list => {
  const other = list.map(item => [Math.random(), item]).sort((a, b) => a[0] - b[0]).map(pair => pair[1]);
  // Never in the right order from the beginning.
  return other.every((item, k) => item === list[k]) ? [other[1], other[2], other[0]] : other;
};

export async function orderStory(sound) {
  const image = one => {
    const picture = new Image();
    picture.src = 'assets/tree-' + one.tree + '/story-' + one.picture + '.jpg';
    picture.alt = '';
    return picture;
  };
  ORDER.forEach(image);           // so that they are there when they are needed
  for (let round = 0; round < 3; round++) {
    const three = ORDER.slice(round * 3, round * 3 + 3), ask = ui.make('h2', round ? 'Și ce a urmat?' : 'Ce a fost la început?');
    const places = three.map((one, k) => ui.make('div.place', [ui.make('div.frame', String(round * 3 + k + 1)), ui.make('p', '')]));
    const pool = ui.make('div.pool'), next = ui.make('button.big', round < 2 ? 'Mai departe' : 'Gata!');
    next.style.display = 'none';
    ui.card('dim.order', [ask, ui.make('div.places', places), pool, next]);
    await new Promise(done => {
      let at = 0;
      for (const one of mixed(three)) {
        const button = ui.make('button.scene', [image(one)], async () => {
          if (button.disabled) return;
          if (one !== three[at]) {
            sound.effect('wrong');
            button.classList.remove('no');
            void button.offsetWidth;
            button.classList.add('no');
            return;
          }
          button.disabled = true;
          const place = places[at++], frame = place.firstChild, from = button.getBoundingClientRect(), to = frame.getBoundingClientRect();
          sound.effect('item');
          button.style.transform = 'translate(' + (to.left + to.width / 2 - from.left - from.width / 2) + 'px,' + (to.top + to.height / 2 - from.top - from.height / 2) + 'px) scale(' + to.width / from.width + ')';
          await wait(0.6);
          button.style.visibility = 'hidden';
          frame.textContent = '';
          frame.appendChild(image(one));
          frame.classList.add('full');
          ui.say(place.lastChild, one.text);
          if (at < 3) ask.textContent = 'Și ce a urmat?';
          else { ask.textContent = round < 2 ? 'Foarte bine!' : 'Toată povestea e la locul ei!'; pool.style.display = 'none'; next.style.display = ''; }
        });
        button.setAttribute('aria-label', one.text);
        pool.appendChild(button);
      }
      next.onclick = () => { sound.effect('button'); done(); };
    });
  }
  ui.close();
}
