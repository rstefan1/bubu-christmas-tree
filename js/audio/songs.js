// The tunes of the game, composed for it. A song plays one small step at a time.
//
// Melodies are written as [note, steps]; 0 is a rest. Notes are MIDI numbers.

function spreadOut(melody) {
  const steps = [];
  for (const [note, long] of melody) {
    steps.push(note);
    for (let k = 1; k < long; k++) steps.push(0);
  }
  return steps;
}

// In grandmother's house: an unhurried waltz in F, six quick steps to the bar.
const HOUSE_CHORDS = [[53, 57, 60], [50, 57, 62], [46, 58, 62], [48, 58, 64], [53, 57, 60], [45, 57, 60], [46, 58, 62], [48, 55, 64],
  [46, 58, 65], [45, 60, 65], [43, 58, 62], [48, 58, 64], [50, 57, 65], [46, 58, 62], [48, 58, 64], [53, 57, 60]];
const HOUSE_A = spreadOut([[72, 3], [69, 1], [72, 2], [74, 4], [72, 2], [70, 3], [69, 1], [70, 2], [67, 6],
  [69, 3], [67, 1], [69, 2], [72, 4], [77, 2], [74, 3], [72, 1], [70, 2], [72, 6]]);
const HOUSE_B = spreadOut([[74, 2], [77, 2], [74, 2], [72, 4], [69, 2], [70, 2], [74, 2], [70, 2], [67, 6],
  [69, 2], [74, 2], [77, 2], [74, 3], [72, 1], [70, 2], [69, 2], [70, 2], [67, 2], [65, 6]]);
const HOUSE = HOUSE_A.concat(HOUSE_B);

export const houseSong = {
  pace: 0.235,
  steps: 32 * 6,
  step(audio, beat, when) {
    const bar = Math.floor(beat / 6) % 32, part = beat % 6, chord = HOUSE_CHORDS[bar % 16];
    // The second time round only the harp plays, so that the tune does not tire.
    const sings = bar < 16;
    const note = HOUSE[beat % HOUSE.length];
    if (sings && note) audio.box(note, when, 0.62, audio.music);
    if (part === 0) audio.harp(chord[0] - (bar % 2 ? 0 : 12), when, 0.8, audio.music);
    if (part === 2 || part === 4) audio.harp(chord[part / 2], when, 0.42, audio.music);
    if (!sings && (part === 1 || part === 3 || part === 5)) audio.harp(chord[(part + bar) % 3] + 12, when, 0.34, audio.music);
    if (part === 0 && bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 6 * 2 * this.pace, sings ? 0.5 : 0.8);
  },
};

// While a story is told: slow chords and a few high notes, like light falling through a window.
const STORY_CHORDS = [[50, 57, 62, 66], [47, 59, 62, 66], [43, 55, 59, 62], [45, 57, 61, 64], [50, 57, 62, 66], [42, 57, 61, 66], [43, 59, 62, 67], [45, 57, 64, 69]];
const STORY_HIGH = [78, 0, 0, 74, 0, 76, 0, 0, 73, 0, 0, 74, 0, 0, 0, 0, 71, 0, 74, 0, 0, 78, 0, 0, 76, 0, 0, 0, 0, 0, 73, 0];

export const storySong = {
  pace: 0.42,
  step(audio, beat, when) {
    const bar = Math.floor(beat / 8), chord = STORY_CHORDS[bar % 8], part = beat % 8;
    if (part === 0) for (const tone of chord) audio.strings(tone, when, 8 * this.pace, 1.25);
    if (part < 4) audio.harp(chord[part], when, 0.5, audio.music);
    const high = STORY_HIGH[beat % 32];
    if (high) audio.box(high, when, 0.36, audio.music);
  },
};

/**
 * Most songs are made alike: a melody over chords, one chord for a bar. With two `rounds` the melody sings
 * only in the first one, so that the tune does not tire. A melody may have notes shorter than a step.
 */
function song(pace, bar, chords, melody, sing, others, rounds) {
  const count = chords.length, long = count * bar, tune = [];
  for (let k = 0; k < long; k++) tune.push([]);
  let at = 0;
  for (const [note, steps] of melody) {
    if (note) tune[Math.floor(at)].push([note, at % 1, steps]);
    at += steps;
  }
  if (at !== long) console.warn('a melody of ' + at + ' steps for ' + long);
  return {
    pace,
    steps: long * (rounds || 2),
    step(audio, beat, when) {
      const place = beat % this.steps, sings = place < long;
      if (sings) for (const [note, late, steps] of tune[place]) sing(audio, note, when + late * pace, steps * pace);
      others(audio, chords[Math.floor(place / bar) % count], place % bar, Math.floor(place / bar), when, sings);
    },
  };
}

/** Several songs, one after another, with a short silence between them. */
function chain(...songs) {
  const REST = 6, all = songs.reduce((sum, one) => sum + one.steps + REST, 0);
  return {
    pace: songs[0].pace,
    step(audio, beat, when) {
      let place = beat % all, k = 0;
      while (place >= songs[k].steps + REST) place -= songs[k++].steps + REST;
      this.pace = songs[k].pace;
      if (place < songs[k].steps) songs[k].step(audio, place, when);
    },
  };
}

const higher = (melody, by) => melody.map(([note, long]) => [note && note + by, long]);

// In the snowy forest: a flute in the still air, in G.
const G = [55, 59, 62], Am = [57, 60, 64], Bm = [54, 59, 62], C = [48, 55, 64], D = [50, 57, 66], Em = [52, 59, 67];
export const forestSong = song(0.27, 8, [G, D, Em, C, G, Bm, C, D, Em, Bm, C, G, Am, D, G, G], [
  [79, 3], [78, 1], [79, 2], [83, 2], [81, 6], [0, 2], [79, 3], [78, 1], [76, 2], [79, 2], [76, 6], [0, 2],
  [74, 3], [76, 1], [79, 2], [83, 2], [78, 6], [0, 2], [76, 2], [79, 2], [84, 2], [83, 2], [81, 6], [0, 2],
  [83, 3], [81, 1], [79, 2], [76, 2], [78, 4], [74, 4], [76, 3], [78, 1], [79, 2], [84, 2], [83, 6], [0, 2],
  [81, 3], [79, 1], [76, 2], [72, 2], [78, 4], [81, 4], [79, 8], [0, 8]],
(audio, note, when, long) => audio.flute(note, when, long, 0.8),
(audio, chord, part, bar, when, sings) => {
  if (part === 0) audio.harp(chord[0], when, 0.7, audio.music);
  if (part % 2 === 0 && part) audio.harp(chord[(part / 2) % 3] + 12, when, 0.30, audio.music);
  if (!sings && (part === 3 || part === 7) && bar % 2 === 0) audio.box(chord[part % 3] + 24, when, 0.22, audio.music);
  if (part === 0 && bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 16 * 0.27, 0.6);
});

// In the kitchen: plucked strings that tiptoe, in C.
const c = [48, 60, 64], f = [53, 60, 65], g = [43, 59, 62], a = [45, 60, 64], d = [50, 57, 65];
export const kitchenSong = song(0.2, 8, [c, f, c, g, a, d, g, c, f, c, d, g, c, f, g, c], [
  [76, 2], [79, 2], [76, 1], [74, 1], [72, 2], [77, 2], [81, 2], [77, 1], [76, 1], [74, 2], [76, 1], [77, 1], [79, 2], [84, 2], [79, 2], [74, 1], [76, 1], [74, 1], [71, 1], [67, 4],
  [72, 2], [76, 2], [81, 2], [79, 2], [77, 1], [76, 1], [77, 1], [81, 1], [74, 4], [79, 1], [77, 1], [76, 1], [74, 1], [71, 2], [74, 2], [72, 4], [0, 4],
  [81, 2], [77, 1], [81, 1], [84, 2], [81, 2], [79, 2], [76, 1], [79, 1], [84, 4], [77, 2], [74, 1], [77, 1], [81, 2], [77, 2], [79, 6], [0, 2],
  [76, 2], [79, 2], [84, 1], [83, 1], [84, 2], [81, 2], [77, 2], [81, 1], [79, 1], [77, 2], [76, 1], [77, 1], [79, 1], [77, 1], [74, 2], [71, 2], [72, 6], [0, 2]],
(audio, note, when) => { audio.pluck(note, when, 0.75); audio.box(note, when, 0.22, audio.music); },
(audio, chord, part, bar, when, sings) => {
  if (part === 0) audio.pluck(chord[0], when, 0.9);
  if (part === 4) audio.pluck(chord[0] + 7, when, 0.6);
  if (part === 2 || part === 6) { audio.pluck(chord[1], when, 0.38); audio.pluck(chord[2], when, 0.38); }
  if (!sings && part % 2 && bar % 4 !== 3) audio.pluck(chord[(part >> 1) % 3] + 12, when, 0.30);
});

// In the workshop: a small march with wooden hammers, in G.
export const workshopSong = song(0.21, 8, [G, G, C, D, G, Em, Am, D, C, G, Am, D, G, C, D, G], [
  [74, 2], [74, 1], [76, 1], [79, 2], [83, 2], [81, 1], [79, 1], [78, 1], [79, 1], [74, 4], [76, 2], [76, 1], [78, 1], [79, 2], [84, 2], [83, 1], [81, 1], [79, 1], [78, 1], [81, 4],
  [83, 2], [79, 1], [83, 1], [86, 2], [83, 2], [79, 2], [76, 1], [79, 1], [83, 4], [84, 1], [83, 1], [81, 1], [79, 1], [76, 2], [81, 2], [78, 6], [0, 2],
  [84, 2], [79, 2], [76, 2], [79, 2], [83, 2], [79, 2], [74, 4], [81, 2], [76, 2], [72, 2], [76, 2], [74, 1], [76, 1], [78, 1], [79, 1], [81, 4],
  [74, 2], [74, 1], [76, 1], [79, 2], [83, 2], [84, 1], [83, 1], [81, 1], [83, 1], [79, 4], [78, 2], [81, 2], [78, 2], [74, 2], [79, 6], [0, 2]],
(audio, note, when) => audio.box(note, when, 0.55, audio.music),
(audio, chord, part, bar, when, sings) => {
  if (part === 0 || part === 4) audio.harp(part ? chord[2] - 12 : chord[0] - 12, when, 0.75, audio.music);
  if (part === 2 || part === 6) for (const tone of chord) audio.pluck(tone, when, 0.26);
  if (part === 2 || part === 6 || (part === 7 && bar % 2)) audio.tick(when, sings ? 0.7 : 1);
  if (!sings && part % 2 === 0) audio.pluck(chord[(part / 2) % 3] + 12, when, 0.4);
});

// For the Birth of the Lord: a lullaby in F.
export const nativitySong = song(0.36, 6, [[41, 60, 69], [46, 58, 65], [41, 57, 60], [48, 55, 64], [50, 57, 65], [46, 58, 62], [48, 58, 64], [41, 57, 65]], [
  [69, 2], [70, 1], [72, 3], [74, 2], [72, 1], [70, 3], [69, 2], [72, 1], [77, 3], [76, 4], [0, 2],
  [77, 2], [76, 1], [74, 3], [74, 2], [72, 1], [70, 3], [67, 2], [70, 1], [72, 2], [70, 1], [69, 6]],
(audio, note, when, long) => audio.flute(note, when, long, 0.75),
(audio, chord, part, bar, when, sings) => {
  if (part === 0) for (const tone of chord) audio.strings(tone, when, 6 * 0.36, 1.1);
  if (part === 0 || part === 2 || part === 4) audio.harp(chord[part / 2] + (part ? 12 : 0), when, sings ? 0.34 : 0.5, audio.music);
});

// ---- carols -----------------------------------------------------------------------------------
// Old Romanian carols; only their melodies are taken over, the rest is made for this game.

const F = [53, 57, 60], Bb = [46, 58, 65], Dm = [50, 57, 65], Gm = [43, 58, 62], FC = [48, 57, 65], Am7 = [45, 60, 64], CC = [48, 58, 64];

// "Domnuleț și Domn din cer", after Gheorghe Cucu: in grandmother's house.
const LORD = [[69, 1], [72, 1], [67, 4], [67, 2], [65, 4], [69, 1], [72, 1], [72, 3], [70, 0.5], [69, 0.5], [67, 2], [65, 4], [65, 3], [67, 1], [65, 1], [64, 1], [62, 2], [62, 4], [67, 2], [69, 4]];
export const lordSong = song(0.27, 6, [Am7, F, F, Bb, Dm, Gm, FC, F, Am7, F, F, Bb, Dm, Gm, FC, F],
  LORD.concat([[69, 4], [0, 2]], LORD, [[67, 2], [65, 3], [0, 1]]),
  (audio, note, when, long) => { audio.box(note + 12, when, 0.5, audio.music); audio.flute(note, when, long, 0.35); },
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.harp(chord[0], when, 0.8, audio.music);
    if (part === 2 || part === 4) audio.harp(chord[part / 2] + 12, when, 0.34, audio.music);
    if (part === 0) for (const tone of chord) audio.strings(tone + 12, when, 6 * 0.27, 0.5);
  }, 1);

// "La Vitleem colo-n jos", from Suceava: on the way through the forest.
const DOWN = [[62, 2], [69, 2], [67, 2], [69, 2], [65, 2], [67, 2], [69, 2], [65, 2], [67, 3], [69, 1], [67, 2], [65, 2], [64, 2], [62, 2], [62, 2], [60, 2], [62, 1], [64, 1], [65, 1], [64, 1], [65, 3], [64, 1],
  [67, 3], [69, 1], [67, 2], [65, 2], [64, 2], [62, 2], [62, 4]];
const DOWN_CHORDS = [Dm, Dm, F, F, CC, CC, Am7, Dm, Dm, F, CC, CC, Am7, Dm], REST = [[0, 8]];
const lift = (chords, by) => chords.map(chord => chord.map(tone => tone + by));
export const downSong = song(0.25, 4, lift(DOWN_CHORDS.concat([Dm, Dm], [Dm, Dm, Dm, F, Bb, Bb, F, Gm, Dm, F, Am7, Am7], DOWN_CHORDS, [Dm, Dm]), 2),
  higher(DOWN.concat(REST, [[69, 2], [70, 2], [69, 2], [70, 2], [69, 2], [70, 2], [69, 4], [74, 6], [72, 1], [74, 1], [72, 4], [70, 4], [69, 2], [70, 2], [69, 2], [67, 2], [69, 7], [0, 1]], DOWN, REST), 14),
  (audio, note, when, long) => audio.flute(note, when, long, 0.75),
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.harp(chord[0], when, 0.7, audio.music);
    if (part === 2) audio.harp(chord[1], when, 0.4, audio.music);
    if (part === 1 || part === 3) audio.harp(chord[2] + (part === 3 ? 12 : 0), when, 0.26, audio.music);
    if (part === 0 && bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 8 * 0.25, 0.5);
  }, 1);

// "Praznic luminos": in the kitchen.
const FEAST = [[65, 1], [65, 1], [64, 1], [65, 1], [67, 4], [69, 1], [72, 1], [70, 1], [69, 1], [67, 3], [0, 1]];
export const feastSong = song(0.23, 4, lift([F, CC, F, CC, F, CC, F, CC, F, Bb, Bb, CC, Bb, CC, Bb, FC], -5),
  higher(FEAST.concat(FEAST, [[69, 1], [65, 1], [67, 1], [69, 1], [70, 3], [72, 1], [74, 1], [72, 1], [70, 1], [69, 1], [67, 1.5], [69, 0.5], [70, 1], [72, 1],
    [70, 2], [69, 2], [67, 1], [67, 1], [72, 2], [70, 2], [69, 2], [67, 1], [67, 1], [65, 2]]), 7),
  (audio, note, when) => { audio.pluck(note, when, 0.7); audio.box(note, when, 0.36, audio.music); },
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.pluck(chord[0], when, 0.9);
    if (part === 2) audio.pluck(chord[0] + 7, when, 0.55);
    if (part === 1 || part === 3) { audio.pluck(chord[1], when, 0.34); audio.pluck(chord[2], when, 0.34); }
  }, 1);

// "Astăzi s-a născut Hristos", after Timotei Popovici: in the workshop.
const TODAY = [[62, 1], [67, 1], [67, 1], [67, 1], [71, 1], [71, 1], [69, 2]];
const TODAY_ALL = TODAY.concat(TODAY, [[72, 1], [72, 1], [71, 2], [76, 1], [76, 1], [74, 2], [72, 1], [71, 1], [69, 1], [69, 1], [67, 3], [0, 1]]);
export const todaySong = song(0.26, 4, [G, G, G, G, C, C, Am, G, G, G, G, G, C, C, Am, G], TODAY_ALL.concat(higher(TODAY_ALL, 12)),
  (audio, note, when, long) => { audio.box(note < 74 ? note + 12 : note, when, 0.42, audio.music); if (note < 77) audio.flute(note, when, long, 0.4); },
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.harp(chord[0] - 12, when, 0.75, audio.music);
    if (part === 2) audio.harp(chord[2] - 12, when, 0.55, audio.music);
    if (part % 2) for (const tone of chord) audio.pluck(tone, when, 0.22);
    if (part === 2 || (part === 3 && bar % 2)) audio.tick(when, 0.7);
  }, 2);

// "O, ce veste minunată", as sung with Dumitru Georgescu Kiriac: for the Birth of the Lord.
const NEWS = [[62, 1], [62, 1], [67, 2], [67, 2], [69, 2], [72, 2], [71, 4], [69, 2]];
const NEWS_END = [[74, 3], [71, 1], [72, 1], [71, 1], [69, 2], [71, 3], [72, 1], [71, 1], [69, 1], [67, 2], [66, 1], [67, 1], [69, 1], [71, 1], [69, 3], [67, 1]];
export const newsSong = song(0.36, 4, [G, G, Am, G, D, G, Am, G, D, G, Am, Em, G, D, D, G, G, Am, Em, G, D, D, G, G],
  [[0, 2]].concat(NEWS, NEWS.slice(0, -1), [[69, 4]], NEWS_END, [[71, 4]], NEWS_END, [[67, 4], [0, 4]]),
  (audio, note, when, long) => { audio.flute(note, when, long, 0.7); audio.box(note + 12, when, 0.22, audio.music); },
  (audio, chord, part, bar, when) => {
    if (part === 0) for (const tone of chord) audio.strings(tone, when, 4 * 0.36, 0.9);
    if (part === 0) audio.harp(chord[0], when, 0.55, audio.music);
    if (part === 1 || part === 2 || part === 3) audio.harp(chord[part === 2 ? 2 : 1] + 12, when, 0.22, audio.music);
  }, 1);

// ---- the bells --------------------------------------------------------------------------------

// Bells that go up and down, in D.
const bD = [50, 57, 66], bA = [45, 61, 64], bBm = [47, 59, 66], bFm = [54, 57, 61], bG = [43, 59, 62], bEm = [52, 55, 59];
export const bellsSong = song(0.22, 6, [bD, bA, bBm, bFm, bG, bD, bEm, bA, bD, bA, bBm, bFm, bG, bA, bD, bD], [
  [78, 2], [81, 2], [86, 2], [85, 2], [83, 1], [81, 3], [83, 2], [78, 2], [83, 2], [81, 2], [78, 1], [73, 3], [74, 2], [79, 2], [83, 2], [81, 2], [78, 1], [74, 3], [76, 2], [79, 1], [78, 1], [76, 2], [73, 1], [76, 1], [81, 4],
  [78, 2], [81, 2], [86, 2], [85, 2], [83, 1], [81, 3], [83, 2], [86, 2], [85, 1], [83, 1], [81, 2], [78, 1], [81, 3], [83, 1], [81, 1], [79, 2], [83, 2], [81, 1], [79, 1], [78, 1], [76, 3], [74, 2], [78, 2], [81, 2], [86, 4], [0, 2]],
(audio, note, when) => { audio.box(note, when, 0.5, audio.music); audio.bell(note, when, 0.16, audio.music); },
(audio, chord, part, bar, when, sings) => {
  if (part === 0) audio.harp(chord[0], when, 0.75, audio.music);
  if (part === 2 || part === 4) audio.harp(chord[part / 2], when, 0.36, audio.music);
  if (!sings && (part === 1 || part === 3 || part === 5)) audio.harp(chord[(part + bar) % 3] + 12, when, 0.34, audio.music);
  if (part === 0 && bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 12 * 0.22, 0.55);
});

// "Mărire-ntru cele-nalte", after Nicolae Lungu: the song of the angels.
const GLORY_A = [[76, 3], [78, 1], [76, 1], [74, 1], [73, 1], [69, 1], [73, 2], [76, 1], [74, 1], [73, 2], [71, 2], [69, 3], [71, 1], [69, 2], [64, 2], [69, 2], [73, 1], [71, 1], [69, 2], [69, 2]];
const GLORY_B = [[64, 1], [69, 1], [69, 1], [72, 1], [71, 1], [69, 1], [71, 1], [69, 1]];
const gA = [45, 61, 64], gE = [52, 59, 64], gFm = [54, 57, 61], gAm = [45, 60, 64], gDm = [50, 57, 65];
export const glorySong = song(0.27, 4, [gA, gA, gA, gE, gFm, bD, gE, gA, gAm, gE, gAm, gE, gAm, gE, gAm, gDm, gE, gAm, gA, gA, gA, gE, gFm, bD, gE, gA],
  GLORY_A.concat(GLORY_B, GLORY_B, GLORY_B, [[72, 2], [76, 2], [74, 2], [72, 2], [71, 1], [69, 1], [76, 2], [69, 1], [69, 3]], GLORY_A),
  (audio, note, when, long) => { audio.box(note + 12, when, 0.34, audio.music); audio.flute(note, when, long, 0.55); },
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.harp(chord[0], when, 0.75, audio.music);
    if (part === 2) audio.harp(chord[2], when, 0.4, audio.music);
    if (part % 2) audio.harp(chord[1] + 12, when, 0.24, audio.music);
    if (part === 0 && bar % 2 === 0) for (const tone of chord) audio.strings(tone, when, 8 * 0.27, 0.6);
  }, 1);

// ---- the dark tree ------------------------------------------------------------------------------

// Stars that light up one by one, in E minor.
const nEm = [52, 59, 67], nC = [48, 55, 64], nG = [43, 59, 62], nD = [50, 57, 66], nAm = [45, 60, 64];
export const lampsSong = song(0.29, 8, [nEm, nC, nG, nD, nAm, nEm, nC, nD, nEm, nC, nG, nD, nAm, nC, nD, nEm], [
  [71, 3], [76, 1], [79, 4], [78, 2], [76, 2], [72, 4], [74, 3], [79, 1], [83, 4], [81, 2], [78, 2], [74, 4], [72, 2], [76, 2], [81, 4], [79, 2], [78, 1], [76, 1], [71, 4], [72, 2], [76, 2], [79, 2], [76, 2], [78, 6], [0, 2],
  [71, 3], [76, 1], [79, 4], [84, 2], [83, 1], [79, 1], [76, 4], [83, 3], [81, 1], [79, 4], [81, 2], [86, 2], [81, 4], [84, 2], [81, 2], [76, 4], [79, 2], [76, 2], [72, 4], [74, 2], [78, 2], [81, 2], [78, 2], [76, 6], [0, 2]],
(audio, note, when, long) => { audio.box(note, when, 0.46, audio.music); audio.flute(note - 12, when, long, 0.4); },
(audio, chord, part, bar, when, sings) => {
  if (part === 0) for (const tone of chord) audio.strings(tone + 12, when, 8 * 0.29, 0.6);
  if (part === 0) audio.harp(chord[0], when, 0.6, audio.music);
  if (part === 2 || part === 4 || part === 6) audio.harp(chord[(part / 2) % 3] + 12, when, 0.26, audio.music);
  if (!sings && (part === 3 || part === 7)) audio.box(chord[(part + bar) % 3] + 24, when, 0.24, audio.music);
});

// "Steaua sus răsare", after Ioan D. Chirescu.
const STAR = [[69, 1], [69, 1], [69, 1], [69, 1], [68, 1], [71, 1], [66, 1], [69, 1], [68, 1], [66, 1], [64, 1], [64, 1], [66, 1], [68, 1], [71, 2], [69, 2], [68, 1], [71, 1], [69, 1], [68, 1], [64, 1], [66, 1], [68, 1], [69, 2], [69, 2], [0, 3]];
const STAR_CHORDS = [gA, bD, gE, gE, gA, gE, gE, gA];
export const starSong = song(0.33, 4, STAR_CHORDS.concat(STAR_CHORDS, STAR_CHORDS), STAR.concat(higher(STAR, 12), STAR),
  (audio, note, when, long) => { audio.flute(note, when, long, 0.6); audio.box(note < 78 ? note + 12 : note, when, 0.3, audio.music); },
  (audio, chord, part, bar, when) => {
    if (part === 0) for (const tone of chord) audio.strings(tone, when, 4 * 0.33, 0.8);
    if (part === 0) audio.harp(chord[0], when, 0.6, audio.music);
    if (part) audio.harp(chord[part % 3] + 12, when, 0.24, audio.music);
  }, 1);

// ---- the gifts ---------------------------------------------------------------------------------

// A small court dance, in F, with strings and a harpsichord-like pluck.
const dF = [53, 57, 60], dC = [48, 58, 64], dDm = [50, 57, 65], dBb = [46, 58, 62], dGm = [43, 58, 62], dAm = [45, 60, 64];
export const giftsSong = song(0.21, 6, [dF, dC, dDm, dAm, dBb, dF, dGm, dC, dF, dC, dDm, dAm, dBb, dC, dF, dF], [
  [77, 2], [76, 1], [77, 1], [81, 2], [79, 2], [76, 1], [79, 1], [84, 2], [81, 2], [79, 1], [77, 1], [74, 2], [76, 2], [72, 4], [74, 2], [77, 1], [79, 1], [82, 2], [81, 2], [79, 1], [77, 1], [72, 2], [74, 1], [76, 1], [77, 1], [79, 1], [82, 2], [79, 4], [0, 2],
  [77, 2], [76, 1], [77, 1], [81, 2], [79, 2], [76, 1], [79, 1], [84, 2], [86, 2], [84, 1], [82, 1], [81, 2], [81, 1], [82, 1], [84, 4], [86, 1], [84, 1], [82, 2], [77, 2], [79, 1], [81, 1], [82, 2], [76, 2], [77, 2], [81, 1], [79, 1], [77, 2], [77, 4], [0, 2]],
(audio, note, when) => { audio.pluck(note, when, 0.62); audio.pluck(note + 12, when, 0.18); audio.box(note, when, 0.24, audio.music); },
(audio, chord, part, bar, when, sings) => {
  if (part === 0) { audio.harp(chord[0], when, 0.8, audio.music); if (bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 12 * 0.21, 0.6); }
  if (part === 2 || part === 4) { audio.pluck(chord[1], when, 0.36); audio.pluck(chord[2], when, 0.36); }
  if (!sings && part % 2) audio.pluck(chord[(part + bar) % 3] + 12, when, 0.36);
});

// "Trei crai de la răsărit", after Anton Pann.
const KINGS = [[62, 1], [62, 1], [62, 2], [62, 2], [67, 1], [65, 1], [64, 1], [62, 1], [60, 1.5], [59, 0.5], [60, 1], [62, 1], [64, 1], [62, 1], [60, 1], [59, 1], [57, 1.5], [55, 0.5], [59, 1], [62, 1], [60, 1], [59, 1], [57, 2],
  [57, 1.5], [55, 0.5], [57, 1], [59, 1], [60, 3], [62, 1], [60, 1], [59, 1], [57, 2], [62, 1], [60, 1], [59, 1], [57, 1], [55, 1], [54, 1], [55, 2], [57, 2], [62, 2], [60, 1], [59, 1], [57, 2], [57, 4]];
const kG = [43, 59, 62], kAm = [45, 57, 60], kD = [50, 57, 66], kC = [48, 55, 64];
const KING_CHORDS = [kG, kG, kC, kAm, kC, kG, kG, kD, kAm, kC, kG, kD, kG, kC, kD, kD];
export const kingsSong = song(0.27, 4, KING_CHORDS.concat(KING_CHORDS), higher(KINGS.slice(0, -4).concat([[59, 1], [57, 3], [57, 2]]), 12).concat(higher(KINGS.slice(0, -4).concat([[59, 1], [57, 1], [55, 4]]), 12)),
  (audio, note, when, long) => { audio.flute(note, when, long, 0.55); audio.pluck(note, when, 0.3); },
  (audio, chord, part, bar, when) => {
    if (part === 0) { audio.harp(chord[0], when, 0.8, audio.music); for (const tone of chord) audio.strings(tone + 12, when, 4 * 0.27, 0.45); }
    if (part === 2) audio.harp(chord[0] + 7, when, 0.45, audio.music);
    if (part % 2) { audio.pluck(chord[1] + 12, when, 0.24); audio.pluck(chord[2] + 12, when, 0.24); }
  }, 1);

/** Every tree has its own tune and its own carol. */
export const SONGS = {
  house: chain(houseSong, lordSong), forest: chain(forestSong, downSong), kitchen: chain(kitchenSong, feastSong), workshop: chain(workshopSong, todaySong),
  bells: chain(bellsSong, glorySong),
  lamps: chain(lampsSong, starSong),
  gifts: chain(giftsSong, kingsSong),
  story: storySong, nativity: chain(newsSong, nativitySong),
};
