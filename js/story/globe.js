// The story globe on top of a tree. The child puts in it the things found on the way; the story lights up.
import { ui, wait } from '../ui/ui.js';
import { STORIES } from './texts.js';

const shuffled = list => list.map(item => [Math.random(), item]).sort((a, b) => a[0] - b[0]).map(pair => pair[1]);

/** Shows the story of a tree. Resolves when it was seen to its end. */
export function tellStory(tree, folder, sound) {
  const story = STORIES[tree];
  const pictures = {};
  for (const step of story.steps) for (const scene of step.scenes) {
    const image = pictures[scene.picture] = pictures[scene.picture] || new Image();
    image.src = 'assets/' + folder + '/story-' + scene.picture + '.jpg';
    image.alt = '';
  }
  return new Promise(resolve => {
    const view = ui.make('div.view'), slot = ui.make('div.slot'), glass = ui.make('div.glass');
    const globe = ui.make('div.globe', [view, slot, glass]);
    const words = ui.make('span', story.title), text = ui.make('p.tale', [words]), shelf = ui.make('div.shelf'), next = ui.make('button.big.next', 'Mai departe');
    const side = ui.make('div.side', [text, shelf, next]);
    ui.card('dim.story', [globe, side]);
    next.style.display = 'none';
    let shown = null;

    const buttons = shuffled(story.things).map(name => {
      const button = ui.make('button.thing', [ui.picture('item-' + name, 84)], () => offer(name, button));
      button.setAttribute('aria-label', story.names[name]);
      shelf.appendChild(button);
      return button;
    });
    let wanted = null, give = null;

    async function offer(name, button) {
      if (!wanted || button.disabled) return;
      if (name !== wanted) {
        sound.effect('wrong');
        button.classList.remove('no');
        void button.offsetWidth;
        button.classList.add('no');
        return;
      }
      button.disabled = true;
      wanted = null;
      sound.effect('item');
      const from = button.getBoundingClientRect(), to = slot.getBoundingClientRect();
      button.style.transform = 'translate(' + (to.left + to.width / 2 - from.left - from.width / 2) + 'px,' + (to.top + to.height / 2 - from.top - from.height / 2) + 'px) scale(1.25)';
      await wait(0.65);
      button.style.opacity = '0';
      give();
    }

    async function show(scene) {
      if (shown !== scene.picture) {
        const image = pictures[scene.picture];
        const old = view.querySelector('.now');
        image.className = '';
        view.appendChild(image);
        void image.offsetWidth;
        image.className = 'now';
        if (old && old !== image) setTimeout(() => { if (old.parentNode === view && old !== view.lastChild) view.removeChild(old); }, 1300);
        shown = scene.picture;
      }
      ui.say(words, scene.text);
      text.classList.remove('fresh');
      void text.offsetWidth;
      text.classList.add('fresh');
      // The button comes a little later: first the eyes, then the hand.
      await wait(1.6);
      next.style.display = '';
      await new Promise(done => { next.onclick = done; });
      sound.effect('button');
      next.style.display = 'none';
    }

    (async () => {
      for (const step of story.steps) {
        shelf.classList.remove('away');
        ui.say(words, step.ask);
        slot.textContent = '';
        slot.appendChild(ui.picture('item-' + step.needs, 110));
        slot.classList.add('open');
        if (shown) view.classList.add('dark');
        wanted = step.needs;
        await new Promise(done => { give = done; });
        slot.classList.remove('open');
        view.classList.remove('dark');
        shelf.classList.add('away');
        for (const scene of step.scenes) await show(scene);
      }
      ui.close();
      resolve();
    })();
  });
}
