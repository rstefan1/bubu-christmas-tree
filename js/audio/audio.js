// All sounds are made here, from plain waves. Nothing is recorded or borrowed.
const RATE_LOOK = 0.18;     // seconds of music planned ahead

const hertz = note => 440 * Math.pow(2, (note - 69) / 12);
const LADDER = [0, 2, 4, 7, 9];

export class Audio {
  constructor() {
    this.context = null;
    this.on = true;
    this.song = null;
  }

  /** Browsers allow sound only after a touch or a key. */
  wake() {
    if (this.context) {
      if (this.context.state === 'suspended' && this.on && !document.hidden) this.context.resume();
      return;
    }
    const Context = window.AudioContext || window.webkitAudioContext;
    if (!Context) return;
    const context = this.context = new Context();
    this.master = context.createGain();
    this.master.gain.value = this.on ? 0.9 : 0;
    const guard = context.createDynamicsCompressor();
    guard.threshold.value = -14;
    guard.ratio.value = 5;
    this.master.connect(guard);
    guard.connect(context.destination);
    // A warm room: a few echoes that lose their brightness.
    this.room = context.createGain();
    this.room.gain.value = 0.34;
    for (const [time, back] of [[0.113, 0.42], [0.187, 0.36], [0.271, 0.28]]) {
      const delay = context.createDelay(0.5), soft = context.createBiquadFilter(), again = context.createGain();
      delay.delayTime.value = time;
      soft.type = 'lowpass';
      soft.frequency.value = 2300;
      again.gain.value = back;
      this.room.connect(delay);
      delay.connect(soft);
      soft.connect(again);
      again.connect(delay);
      soft.connect(this.master);
    }
    this.music = context.createGain();
    this.music.gain.value = 0.5;
    this.music.connect(this.master);
    this.music.connect(this.room);
    this.effects = context.createGain();
    this.effects.gain.value = 0.62;
    this.effects.connect(this.master);
    this.effects.connect(this.room);
    this.hiss = context.createBuffer(1, context.sampleRate, context.sampleRate);
    const data = this.hiss.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    if (context.state === 'suspended') context.resume();
    if (this.waiting) this.play(this.waiting);
  }

  toggle(on) {
    this.on = on;
    if (!this.context) return;
    this.master.gain.setTargetAtTime(on ? 0.9 : 0, this.context.currentTime, 0.05);
  }

  hush(hidden) {
    if (!this.context) return;
    if (hidden) this.context.suspend();
    else if (this.on) this.context.resume();
  }

  // ---- instruments --------------------------------------------------------------------------

  tone(kind, pitch, start, long, volume, into, bend) {
    const context = this.context, wave = context.createOscillator(), level = context.createGain();
    wave.type = kind;
    wave.frequency.setValueAtTime(pitch, start);
    if (bend) wave.frequency.exponentialRampToValueAtTime(bend, start + long);
    level.gain.setValueAtTime(0.0001, start);
    level.gain.exponentialRampToValueAtTime(volume, start + 0.006);
    level.gain.exponentialRampToValueAtTime(0.0001, start + long);
    wave.connect(level);
    level.connect(into);
    wave.start(start);
    wave.stop(start + long + 0.03);
  }

  /** A music box: a pure note with two small bright ones. */
  box(note, start, volume, into) {
    const pitch = hertz(note);
    this.tone('sine', pitch, start, 1.5, 0.30 * volume, into);
    this.tone('sine', pitch * 2.004, start, 0.8, 0.10 * volume, into);
    this.tone('sine', pitch * 5.41, start, 0.16, 0.05 * volume, into);
  }

  /** A small bell: its parts do not fit together quite, and the low ones last. */
  bell(note, start, volume, into) {
    const pitch = hertz(note);
    for (const [times, long, share] of [[0.5, 2.4, 0.10], [1, 2.6, 0.26], [2.39, 1.5, 0.10], [2.99, 1.1, 0.07], [4.2, 0.6, 0.05]]) this.tone('sine', pitch * times, start, long, share * volume, into);
  }

  /** A soft harp for the low notes. */
  harp(note, start, volume, into) {
    const pitch = hertz(note);
    this.tone('triangle', pitch, start, 1.3, 0.26 * volume, into);
    this.tone('sine', pitch * 2, start, 0.7, 0.07 * volume, into);
  }

  /** Long, quiet strings. */
  strings(note, start, long, volume) {
    const context = this.context, level = context.createGain(), soft = context.createBiquadFilter();
    soft.type = 'lowpass';
    soft.frequency.value = 900;
    level.gain.setValueAtTime(0.0001, start);
    level.gain.linearRampToValueAtTime(0.045 * volume, start + long * 0.35);
    level.gain.linearRampToValueAtTime(0.0001, start + long * 1.1);
    for (const off of [-0.06, 0.05]) {
      const wave = context.createOscillator();
      wave.type = 'sawtooth';
      wave.frequency.value = hertz(note + off);
      wave.connect(soft);
      wave.start(start);
      wave.stop(start + long * 1.12);
    }
    soft.connect(level);
    level.connect(this.music);
  }

  /** A wooden flute that breathes. */
  flute(note, start, long, volume) {
    const context = this.context, pitch = hertz(note), level = context.createGain(), shake = context.createOscillator(), deep = context.createGain();
    level.gain.setValueAtTime(0.0001, start);
    level.gain.linearRampToValueAtTime(0.17 * volume, start + 0.07);
    level.gain.linearRampToValueAtTime(0.12 * volume, start + Math.max(0.1, long * 0.7));
    level.gain.linearRampToValueAtTime(0.0001, start + long + 0.12);
    shake.frequency.value = 4.6;
    deep.gain.setValueAtTime(0, start);
    deep.gain.linearRampToValueAtTime(pitch * 0.006, start + Math.max(0.2, long));
    shake.connect(deep);
    for (const [times, share] of [[1, 1], [2, 0.16], [3, 0.05]]) {
      const wave = context.createOscillator(), part = context.createGain();
      wave.frequency.value = pitch * times;
      part.gain.value = share;
      deep.connect(wave.frequency);
      wave.connect(part);
      part.connect(level);
      wave.start(start);
      wave.stop(start + long + 0.15);
    }
    shake.start(start);
    shake.stop(start + long + 0.15);
    level.connect(this.music);
  }

  /** A string plucked with a finger. */
  pluck(note, start, volume) {
    const pitch = hertz(note);
    this.tone('triangle', pitch, start, 0.34, 0.30 * volume, this.music);
    this.tone('sine', pitch * 3, start, 0.09, 0.07 * volume, this.music);
  }

  /** A small wooden hammer. */
  tick(start, volume) {
    this.tone('sine', 1250, start, 0.05, 0.10 * volume, this.music, 820);
    this.noise(start, 0.04, 2600, 1900, 0.06 * volume, 1.5, this.music);
  }

  noise(start, long, from, to, volume, narrow, into) {
    const context = this.context, source = context.createBufferSource(), band = context.createBiquadFilter(), level = context.createGain();
    source.buffer = this.hiss;
    source.loop = true;
    band.type = 'bandpass';
    band.Q.value = narrow || 1.2;
    band.frequency.setValueAtTime(from, start);
    band.frequency.exponentialRampToValueAtTime(to, start + long);
    level.gain.setValueAtTime(0.0001, start);
    level.gain.exponentialRampToValueAtTime(volume, start + long * 0.25);
    level.gain.exponentialRampToValueAtTime(0.0001, start + long);
    source.connect(band);
    band.connect(level);
    level.connect(into || this.effects);
    source.start(start, Math.random() * 0.5);
    source.stop(start + long + 0.02);
  }

  // ---- effects ------------------------------------------------------------------------------

  effect(name, more) {
    if (!this.context || !this.on || this.context.state !== 'running') return;
    const now = this.context.currentTime, into = this.effects;
    if (name === 'ride') { this.noise(now, 1.5, 700, 3000, 0.05, 2); for (let k = 0; k < 6; k++) this.box(74 + LADDER[k % 5] + 12 * Math.floor(k / 5), now + k * 0.13, 0.3, into); }
    else if (name === 'lantern') [60, 67, 72, 76].forEach((note, k) => this.harp(note, now + k * 0.09, 0.8, into));
    else if (name === 'item') [67, 72, 76, 79, 84].forEach((note, k) => this.box(note, now + k * 0.11, 0.8, into));
    else if (name === 'rescue') [84, 81, 79, 76, 79, 84].forEach((note, k) => this.box(note, now + k * 0.2, 0.32, into));
    else if (name === 'helper') this.tone('sine', 420, now, 0.5, 0.12, into, 900);
    else if (name === 'birds') for (let k = 0; k < 9; k++) this.noise(now + k * 0.11, 0.09, 1500, 900, 0.10, 0.8);
    else if (name === 'train') for (const [at, long] of [[0, 0.16], [0.22, 0.42]]) for (const note of [72, 76, 79]) this.tone('triangle', 440 * Math.pow(2, (note - 69) / 12), now + at, long, 0.05, into);
    else if (name === 'tune') [79, 84, 83, 84, 88, 86, 84, 81, 79, 76, 79, 84].forEach((note, k) => this.box(note, now + 0.3 + k * 0.24, 0.7, into));
    else if (name === 'thump') { this.tone('sine', 130, now, 0.22, 0.30, into, 62); this.noise(now, 0.10, 420, 200, 0.10, 0.9); }
    else if (name === 'chime') this.bell(more, now, 0.9, into);
    else if (name === 'carillon') [86, 83, 81, 79, 78, 76, 74, 81, 79, 78, 76, 74, 71, 74, 78, 81, 86].forEach((note, k) => this.bell(note, now + k * 0.17, 0.5, into));
    else if (name === 'button') this.box(79, now, 0.4, into);
    else if (name === 'wrong') this.tone('sine', 240, now, 0.22, 0.12, into, 190);
    else if (name === 'crown') [60, 64, 67, 72, 76, 79, 84, 88, 91].forEach((note, k) => { this.box(note, now + k * 0.1, 0.8, into); if (k < 4) this.harp(note - 12, now + k * 0.1, 0.8, into); });
  }

  /** The end of a tune that was rung; the music makes room for it. Notes are [note, eighths]. */
  phrase(notes) {
    if (!this.context || !this.on || this.context.state !== 'running') return;
    const pace = 0.27, long = notes.reduce((sum, note) => sum + note[1], 0) * pace;
    let when = this.context.currentTime + 0.1;
    this.music.gain.setTargetAtTime(0.10, when, 0.12);
    this.music.gain.setTargetAtTime(0.5, when + long + 0.4, 0.6);
    for (const [note, steps] of notes) {
      this.bell(note + 12, when, 0.55, this.effects);
      this.bell(note, when, 0.6, this.effects);
      when += steps * pace;
    }
  }

  // ---- music --------------------------------------------------------------------------------

  play(song) {
    this.waiting = song;
    if (!this.context) return;
    if (this.song === song) return;
    this.song = song;
    this.beat = 0;
    this.when = this.context.currentTime + 0.15;
    if (!this.timer) this.timer = setInterval(() => this.plan(), 60);
  }

  plan() {
    const song = this.song, context = this.context;
    if (!song || context.state !== 'running') return;
    if (this.when < context.currentTime - 1) this.when = context.currentTime + 0.1;
    while (this.when < context.currentTime + RATE_LOOK) {
      song.step(this, this.beat, this.when);
      this.beat++;
      this.when += song.pace;
    }
  }
}
