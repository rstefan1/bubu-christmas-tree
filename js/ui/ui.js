// Cards, captions and small pictures in the page.
const $ = id => document.getElementById(id);

export const ui = {
  $,
  sheet: null,          // {image, places} of the ornaments

  /** Makes an element: make('button.big', 'Joacă', onClick) or with a list of children. */
  make(what, inside, click) {
    const [tag, ...classes] = what.split('.');
    const node = document.createElement(tag);
    if (classes.length) node.className = classes.join(' ');
    if (typeof inside === 'string') node.textContent = inside;
    else if (inside) for (const child of inside) if (child) node.appendChild(child);
    if (click) node.addEventListener('click', event => { event.stopPropagation(); if (ui.onButton) ui.onButton(); click(event); });
    return node;
  },

  /** A glass globe that is a button. */
  ball(color, text, click) {
    return ui.make('button.ball.' + color, [ui.make('span', text)], click);
  },

  /** Globes that hang from a snowy branch. */
  hang(balls) {
    return ui.make('div.hung', [ui.make('div.branch'), ui.make('div.balls', balls)]);
  },

  /** An ornament from the sheet, on a canvas of its own. */
  picture(name, height) {
    const place = ui.sheet.places[name], canvas = document.createElement('canvas');
    const k = Math.min(1, (height || 120) * 2 / place[3]);
    canvas.width = Math.ceil(place[2] * k);
    canvas.height = Math.ceil(place[3] * k);
    canvas.getContext('2d').drawImage(ui.sheet.image, place[0], place[1], place[2], place[3], 0, 0, canvas.width, canvas.height);
    if (height) canvas.style.height = height + 'px';
    return canvas;
  },

  /** Puts the drawings in the places marked with .pic. */
  fillPictures() {
    for (const node of Array.from(document.querySelectorAll('.pic'))) {
      const name = node.classList.contains('star') ? 'star' : 'spark';
      const picture = ui.picture(name, name === 'star' ? 40 : 90);
      picture.style.display = 'block';
      node.appendChild(picture);
    }
  },

  card(name, children) {
    ui.close();
    const card = ui.make('div.card.' + name, children);
    $('cards').appendChild(card);
    return card;
  },

  close() {
    $('cards').textContent = '';
  },

  /** Writes a text whose words with a hyphen are never broken in two lines. */
  say(node, text) {
    node.textContent = '';
    text.split(' ').forEach((word, k) => {
      if (k) node.appendChild(document.createTextNode(' '));
      const part = document.createElement('span');
      part.textContent = word;
      if (word.indexOf('-') > 0) part.style.whiteSpace = 'nowrap';
      node.appendChild(part);
    });
  },

  caption(text, seconds) {
    const node = $('caption');
    clearTimeout(ui.captionTimer);
    node.hidden = true;
    if (!text) return;
    ui.say(node, text);
    void node.offsetWidth;            // starts the animation again
    node.hidden = false;
    if (seconds) ui.captionTimer = setTimeout(() => { node.hidden = true; }, seconds * 1000);
  },

  curtain(open) {
    $('curtain').classList.toggle('open', open);
    return new Promise(resolve => setTimeout(resolve, 460));
  },
};

export const wait = seconds => new Promise(resolve => setTimeout(resolve, seconds * 1000));
