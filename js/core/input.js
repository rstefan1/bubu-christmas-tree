// Arrows and Space on a keyboard; two arrows and a big button on a touch screen.
const LEFT = ['ArrowLeft', 'KeyA'], RIGHT = ['ArrowRight', 'KeyD'], JUMP = ['Space', 'ArrowUp', 'KeyW'], DOWN = ['ArrowDown', 'KeyS'];

export class Input {
  constructor(pad, jump) {
    this.keys = {};
    this.touch = { way: 0, jump: false };
    this.pressed = false;     // a jump asked for since the last step
    this.pad = pad;
    this.jumpButton = jump;
    this.enabled = true;
    addEventListener('keydown', event => {
      const code = event.code || event.key;
      if (LEFT.concat(RIGHT, JUMP, DOWN).indexOf(code) < 0) return;
      if (event.target && /^(BUTTON|INPUT)$/.test(event.target.tagName) && code === 'Space' && !this.enabled) return;
      if (this.enabled) event.preventDefault();
      if (!event.repeat && JUMP.indexOf(code) >= 0) this.pressed = true;
      this.keys[code] = true;
    });
    addEventListener('keyup', event => { this.keys[event.code || event.key] = false; });
    addEventListener('blur', () => this.release());
    const follow = event => this.fingers(event);
    for (const area of [pad, jump]) {
      for (const kind of ['touchstart', 'touchmove', 'touchend', 'touchcancel']) area.addEventListener(kind, follow, { passive: false });
    }
    // A mouse can press the same buttons.
    pad.addEventListener('mousedown', event => { this.touch.way = this.side(event.clientX); });
    jump.addEventListener('mousedown', () => { this.touch.jump = true; this.pressed = true; });
    addEventListener('mouseup', () => { this.touch.way = 0; this.touch.jump = false; });
  }

  side(x) {
    const box = this.pad.getBoundingClientRect();
    return x < box.left + box.width / 2 ? -1 : 1;
  }

  fingers(event) {
    event.preventDefault();
    let way = 0, jump = false;
    for (const finger of Array.from(event.touches)) {
      if (this.pad.contains(finger.target)) way = this.side(finger.clientX);
      if (this.jumpButton.contains(finger.target)) jump = true;
    }
    if (jump && !this.touch.jump) this.pressed = true;
    this.touch.way = way;
    this.touch.jump = jump;
    this.pad.setAttribute('data-way', way);
    this.jumpButton.classList.toggle('held', jump);
  }

  release() {
    this.keys = {};
    this.touch.way = 0;
    this.touch.jump = false;
    this.pressed = false;
  }

  any(list) {
    return list.some(code => this.keys[code]);
  }

  /** What is asked for now. */
  read() {
    if (!this.enabled) { this.pressed = false; return { way: 0, jump: false, pressed: false, down: false }; }
    const way = (this.any(RIGHT) ? 1 : 0) - (this.any(LEFT) ? 1 : 0) || this.touch.way;
    const pressed = this.pressed;
    this.pressed = false;
    return { way, jump: this.any(JUMP) || this.touch.jump, pressed, down: this.any(DOWN) };
  }
}
