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
// New carols, composed for this game in the manner of the old ones: small steps, short lines, a refrain.

const F = [53, 57, 60], Bb = [46, 58, 65], Dm = [50, 57, 65], Gm = [43, 58, 62], CC = [48, 58, 64];

// In grandmother's house: an evening carol in F, rocking gently.
const HOUSE_CAROL = [[65, 2], [67, 1], [69, 3], [72, 2], [69, 1], [69, 3], [70, 2], [72, 1], [74, 3], [72, 2], [70, 1], [69, 3],
  [67, 2], [69, 1], [70, 3], [69, 1], [67, 1], [65, 1], [62, 3], [64, 2], [65, 1], [67, 3], [67, 4], [0, 2],
  [69, 2], [70, 1], [72, 3], [74, 3], [70, 3], [72, 2], [69, 1], [65, 3], [69, 3], [62, 2], [64, 1],
  [67, 1], [69, 1], [70, 1], [70, 2], [69, 1], [67, 2], [65, 1], [64, 3], [65, 2], [67, 1], [65, 3], [65, 4], [0, 2]];
export const houseCarol = song(0.27, 6, [F, F, Bb, F, Gm, Dm, CC, CC, F, Bb, F, Dm, Gm, CC, F, F], HOUSE_CAROL,
  (audio, note, when, long) => { audio.box(note + 12, when, 0.5, audio.music); audio.flute(note, when, long, 0.35); },
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.harp(chord[0], when, 0.8, audio.music);
    if (part === 2 || part === 4) audio.harp(chord[part / 2] + 12, when, 0.34, audio.music);
    if (part === 0) for (const tone of chord) audio.strings(tone + 12, when, 6 * 0.27, 0.5);
  }, 1);

// On the way through the forest: a carol in E minor, in lines of five bars, as the old ones often have.
const PATH_A = [[76, 2], [76, 1], [78, 1], [79, 2], [78, 1], [76, 1], [78, 2], [74, 2], [76, 3], [71, 1], [76, 4]];
const PATH_B = [[76, 2], [76, 1], [78, 1], [79, 2], [81, 1], [83, 1], [81, 2], [78, 2], [78, 1], [76, 1], [74, 1], [78, 1], [76, 4]];
const PATH_C = [[83, 2], [83, 1], [81, 1], [81, 2], [78, 1], [79, 1], [79, 2], [76, 2], [79, 1], [78, 1], [79, 1], [81, 1], [78, 4],
  [83, 2], [81, 1], [79, 1], [79, 1], [81, 1], [79, 1], [76, 1], [72, 2], [76, 2], [74, 1], [76, 1], [78, 1], [74, 1], [76, 4]];
const PATH_CHORDS = [Em, G, D, Bm, Em];
export const forestCarol = song(0.25, 4, [Em, G, D, Em, Em].concat(PATH_CHORDS, [G, D, C, G, D, G, C, Am, Bm, Em], PATH_CHORDS, [Em, Em]),
  PATH_A.concat(PATH_B, PATH_C, PATH_B, [[0, 8]]),
  (audio, note, when, long) => audio.flute(note, when, long, 0.75),
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.harp(chord[0], when, 0.7, audio.music);
    if (part === 2) audio.harp(chord[1], when, 0.4, audio.music);
    if (part === 1 || part === 3) audio.harp(chord[2] + (part === 3 ? 12 : 0), when, 0.26, audio.music);
    if (part === 0 && bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 8 * 0.25, 0.5);
  }, 1);

// In the kitchen: a merry carol in C, for small steps around the table.
const TABLE = [[72, 1], [74, 1], [76, 1], [79, 1], [81, 2], [77, 2], [79, 1], [79, 1], [76, 2], [74, 3], [0, 1],
  [72, 1], [74, 1], [76, 1], [79, 1], [81, 1], [79, 1], [76, 2], [77, 1], [76, 1], [74, 1], [77, 1], [79, 3], [0, 1],
  [81, 1], [81, 1], [84, 2], [79, 1], [79, 1], [84, 2], [77, 1], [81, 1], [77, 1], [74, 1], [79, 2], [74, 2],
  [81, 1], [79, 1], [77, 1], [81, 1], [79, 1], [76, 1], [72, 2], [74, 1], [76, 1], [74, 1], [71, 1], [72, 3], [0, 1]];
export const kitchenCarol = song(0.23, 4, [c, f, c, g, c, a, d, g, f, c, d, g, f, c, g, c], TABLE,
  (audio, note, when) => { audio.pluck(note, when, 0.7); audio.box(note, when, 0.36, audio.music); },
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.pluck(chord[0], when, 0.9);
    if (part === 2) audio.pluck(chord[0] + 7, when, 0.55);
    if (part === 1 || part === 3) { audio.pluck(chord[1], when, 0.34); audio.pluck(chord[2], when, 0.34); }
  }, 1);

// In the workshop: a carol in G that keeps time with the hammers; the second verse is an octave higher.
const BENCH = [[67, 2], [67, 1], [69, 1], [71, 2], [67, 2], [72, 1], [71, 1], [72, 1], [76, 1], [74, 2], [69, 2],
  [71, 1], [72, 1], [74, 2], [71, 2], [67, 2], [69, 1], [71, 1], [72, 1], [69, 1], [66, 2], [69, 2],
  [72, 1], [72, 1], [76, 2], [74, 1], [72, 1], [71, 2], [72, 1], [72, 1], [69, 2], [66, 1], [67, 1], [69, 2],
  [71, 2], [74, 2], [72, 1], [71, 1], [69, 1], [67, 1], [69, 1], [67, 1], [66, 2], [67, 3], [0, 1]];
const BENCH_CHORDS = [G, G, C, D, G, Em, Am, D, C, G, Am, D, G, C, D, G];
export const workshopCarol = song(0.26, 4, BENCH_CHORDS.concat(BENCH_CHORDS), BENCH.concat(higher(BENCH, 12)),
  (audio, note, when, long) => { audio.box(note < 74 ? note + 12 : note, when, 0.42, audio.music); if (note < 77) audio.flute(note, when, long, 0.4); },
  (audio, chord, part, bar, when) => {
    if (part === 0) audio.harp(chord[0] - 12, when, 0.75, audio.music);
    if (part === 2) audio.harp(chord[2] - 12, when, 0.55, audio.music);
    if (part % 2) for (const tone of chord) audio.pluck(tone, when, 0.22);
    if (part === 2 || (part === 3 && bar % 2)) audio.tick(when, 0.7);
  }, 1);

// For the Birth of the Lord: a calm carol in G, with a refrain.
const BIRTH = [[67, 2], [71, 1], [69, 1], [67, 2], [64, 2], [66, 1], [67, 1], [69, 2], [67, 4],
  [67, 2], [71, 1], [72, 1], [76, 2], [74, 1], [71, 1], [72, 2], [69, 1], [71, 1], [69, 4],
  [72, 2], [76, 2], [74, 2], [76, 1], [74, 1], [72, 2], [69, 2], [71, 1], [69, 1], [67, 2],
  [72, 2], [76, 1], [74, 1], [74, 2], [71, 1], [67, 1], [69, 1], [71, 1], [69, 1], [66, 1], [67, 4],
  [71, 1], [71, 1], [76, 2], [76, 1], [74, 1], [72, 2], [74, 1], [72, 1], [69, 2], [71, 4],
  [72, 1], [74, 1], [76, 2], [74, 1], [71, 1], [67, 2], [69, 2], [66, 2], [67, 4], [0, 4]];
const BIRTH_CHORDS = [G, C, D, G, G, Em, Am, D, C, G, Am, Em, C, G, D, G, Em, Am, D, G, C, G, D, G, G];
export const birthCarol = song(0.36, 4, BIRTH_CHORDS, BIRTH,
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

// The song of the angels, in A: bright, then quiet, then bright again. The bells of the tree ring its three
// lines, so the `phrase`s of js/trees/bells.js are the same.
const ANGELS_A = [[69, 1], [73, 1], [74, 1], [76, 1], [78, 2], [76, 1], [73, 1], [71, 1], [74, 1], [73, 1], [71, 1], [69, 4]];
const ANGELS_B = [[64, 2], [69, 2], [71, 2], [72, 2], [71, 1], [72, 1], [71, 1], [64, 1], [69, 4],
  [72, 1], [76, 3], [74, 1], [71, 1], [72, 1], [74, 1], [72, 2], [76, 1], [74, 1], [72, 1], [71, 1], [69, 2]];
const gA = [45, 61, 64], gE = [52, 59, 64], gFm = [54, 57, 61], gAm = [45, 60, 64], gDm = [50, 57, 65];
const ANGELS_BRIGHT = [gA, gFm, gE, gA], ANGELS_QUIET = [gAm, gE, gE, gAm, gAm, gDm, gAm, gAm];
export const bellsCarol = song(0.27, 4, ANGELS_BRIGHT.concat(ANGELS_BRIGHT, ANGELS_QUIET, ANGELS_QUIET, ANGELS_BRIGHT),
  ANGELS_A.concat(ANGELS_A, ANGELS_B, ANGELS_B, ANGELS_A),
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

// A carol for the one star in the dark, in E minor; the second verse is an octave higher.
const NIGHT = [[64, 1], [67, 1], [71, 2], [69, 1], [71, 1], [69, 1], [66, 1], [67, 2], [71, 2], [69, 4],
  [72, 2], [71, 1], [69, 1], [71, 2], [67, 2], [66, 1], [67, 1], [69, 1], [66, 1], [64, 3], [0, 1]];
const NIGHT_CHORDS = [nEm, nD, nG, nD, nAm, nEm, nD, nEm];
export const lampsCarol = song(0.33, 4, NIGHT_CHORDS.concat(NIGHT_CHORDS, NIGHT_CHORDS), NIGHT.concat(higher(NIGHT, 12), NIGHT),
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

// The kings' carol: a stately walk in G, with the lowered seventh of the old tunes; a chord for every two steps.
const kG = [43, 59, 62], kAm = [45, 57, 60], kD = [50, 57, 66], kC = [48, 55, 64], kF = [41, 57, 60];
const KINGS_A = [[67, 1], [69, 1], [71, 2], [72, 1], [71, 1], [69, 2], [67, 1], [69, 1], [67, 1], [71, 1], [69, 4],
  [67, 1], [69, 1], [71, 1], [74, 1], [76, 2], [74, 1], [71, 1], [72, 1], [69, 1], [69, 1], [66, 1], [67, 4]];
const KINGS_B = [[76, 1.5], [74, 0.5], [72, 2], [74, 1], [71, 1], [67, 2], [69, 1], [72, 1], [69, 2], [71, 1], [69, 1], [67, 2],
  [76, 1.5], [74, 0.5], [72, 2], [74, 1], [71, 1], [67, 1], [71, 1], [72, 1], [71, 1], [69, 1], [66, 1], [67, 4]];
const KINGS_CHORDS = [kG, kG, kC, kF, kC, kG, kAm, kAm, kG, kG, kC, kG, kAm, kD, kG, kG];
export const giftsCarol = song(0.29, 2, KINGS_CHORDS.concat([kC, kC, kG, kG, kF, kF, kG, kG, kC, kC, kG, kG, kAm, kD, kG, kG], KINGS_CHORDS),
  higher(KINGS_A.concat(KINGS_B, KINGS_A), 12),
  (audio, note, when, long) => { audio.flute(note, when, long, 0.55); audio.pluck(note, when, 0.3); },
  (audio, chord, part, bar, when) => {
    if (part) { audio.pluck(chord[1] + 12, when, 0.22); audio.pluck(chord[2] + 12, when, 0.22); return; }
    audio.harp(chord[0], when, bar % 2 ? 0.5 : 0.8, audio.music);
    if (bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 4 * 0.29, 0.42);
  }, 1);

// ---- straw and string --------------------------------------------------------------------------

// A tune for the spinning wheel, in A minor; the wheel turns in the harp.
const lAm = [45, 60, 64], lF = [41, 57, 60], lC = [48, 55, 64], lG = [43, 59, 62], lDm = [50, 57, 65], lE = [40, 56, 59], lEm = [40, 55, 59];
export const linenSong = song(0.24, 6, [lAm, lF, lC, lG, lAm, lDm, lE, lAm, lC, lG, lAm, lEm, lF, lC, lE, lAm], [
  [69, 2], [72, 1], [76, 3], [77, 2], [76, 1], [72, 3], [76, 2], [74, 1], [72, 3], [74, 2], [71, 1], [67, 3], [69, 2], [72, 1], [76, 3], [77, 2], [74, 1], [81, 3], [80, 2], [76, 1], [74, 1], [71, 2], [72, 1], [71, 1], [69, 4],
  [79, 3], [76, 2], [79, 1], [74, 3], [79, 2], [77, 1], [76, 3], [72, 2], [76, 1], [71, 4], [0, 2], [72, 2], [69, 1], [77, 3], [76, 2], [72, 1], [79, 3], [77, 1], [76, 1], [74, 1], [71, 1], [74, 1], [80, 1], [69, 4], [0, 2]],
(audio, note, when, long) => { audio.pluck(note, when, 0.55); audio.flute(note, when, long, 0.30); },
(audio, chord, part, bar, when, sings) => {
  if (part === 0) { audio.harp(chord[0], when, 0.75, audio.music); if (bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 12 * 0.24, 0.55); }
  else audio.harp(chord[1 + part % 2] + (part > 3 ? 12 : 0), when, sings ? 0.20 : 0.36, audio.music);
});

// A carol for the long road, in A minor.
const ROAD = [[69, 2], [72, 1], [71, 1], [71, 1], [69, 1], [67, 2], [69, 1], [71, 1], [72, 1], [76, 1], [76, 4],
  [74, 2], [77, 1], [76, 1], [76, 1], [74, 1], [72, 2], [71, 1], [72, 1], [74, 1], [71, 1], [69, 4],
  [76, 2], [79, 1], [76, 1], [74, 2], [71, 2], [74, 1], [76, 1], [77, 1], [74, 1], [76, 4],
  [77, 1], [76, 1], [74, 2], [76, 1], [74, 1], [72, 2], [71, 1], [72, 1], [71, 1], [67, 1], [69, 4]];
const pAm = [45, 60, 64], pG = [43, 59, 62], pDm = [50, 57, 65], pC = [48, 55, 64], pEm = [40, 55, 59];
export const linenCarol = song(0.36, 4, [pAm, pG, pAm, pEm, pDm, pC, pG, pAm, pC, pG, pDm, pAm, pDm, pAm, pEm, pAm], ROAD,
  (audio, note, when, long) => audio.flute(note, when, long, 0.62),
  (audio, chord, part, bar, when, sings) => {
    if (part === 0) for (const tone of chord) audio.strings(tone + 12, when, 4 * 0.36, 0.62);
    audio.harp(part ? chord[part % 3] + 12 : chord[0], when, part ? 0.26 : 0.7, audio.music);
    if (!sings && part % 2 === 0) audio.box(chord[1 + part / 2] + 24, when, 0.2, audio.music);
  });

// ---- the orchard -------------------------------------------------------------------------------

// A merry walk among the apple trees, in G.
const oG = [43, 59, 62], oD = [50, 57, 66], oEm = [40, 55, 59], oC = [48, 55, 64], oAm = [45, 57, 60];
export const orchardSong = song(0.205, 8, [oG, oD, oEm, oC, oG, oC, oD, oG, oC, oG, oAm, oEm, oC, oG, oD, oG], [
  [67, 1], [71, 1], [74, 2], [71, 1], [74, 1], [79, 2], [78, 1], [76, 1], [74, 2], [69, 2], [0, 2], [71, 1], [74, 1], [76, 2], [74, 1], [71, 1], [67, 2], [69, 1], [71, 1], [72, 2], [76, 4],
  [74, 1], [76, 1], [74, 1], [71, 1], [67, 2], [71, 2], [72, 1], [74, 1], [76, 1], [79, 1], [76, 2], [72, 2], [74, 1], [72, 1], [71, 1], [69, 1], [66, 2], [69, 2], [67, 4], [0, 4],
  [76, 2], [79, 1], [76, 1], [72, 2], [76, 2], [74, 2], [79, 1], [74, 1], [71, 2], [74, 2], [72, 2], [76, 1], [72, 1], [69, 2], [72, 2], [71, 4], [0, 1], [67, 1], [69, 1], [71, 1],
  [72, 2], [76, 1], [79, 1], [84, 2], [79, 2], [83, 1], [79, 1], [74, 2], [79, 2], [74, 2], [78, 1], [76, 1], [74, 1], [72, 1], [71, 1], [69, 1], [66, 2], [67, 4], [0, 4]],
(audio, note, when, long) => { audio.box(note, when, 0.42, audio.music); audio.flute(note, when, Math.min(long, 2 * 0.205), 0.26); },
(audio, chord, part, bar, when, sings) => {
  if (part === 0 || part === 4) audio.harp(part ? chord[0] + 7 : chord[0], when, 0.7, audio.music);
  if (part === 2 || part === 6) { audio.pluck(chord[1], when, 0.4); audio.pluck(chord[2], when, 0.4); }
  if (!sings && part % 2) audio.pluck(chord[(part >> 1) % 3] + 12, when, 0.34);
  if (part === 0 && bar % 2 === 0) for (const tone of chord) audio.strings(tone + 12, when, 16 * 0.205, 0.32);
});

// In the orchard: a carol for a bright morning, in A.
const APPLES_A = [[69, 1], [71, 1], [73, 2], [74, 1], [73, 1], [74, 1], [78, 1], [76, 2], [73, 2], [71, 4]];
const APPLES_B = [[69, 1], [71, 1], [73, 2], [74, 1], [76, 1], [78, 1], [74, 1], [76, 1], [74, 1], [73, 1], [71, 1], [69, 4]];
const APPLES_C = [[73, 1], [73, 1], [78, 2], [76, 2], [71, 2], [74, 1], [76, 0.5], [74, 0.5], [73, 1], [74, 1], [76, 3], [73, 1],
  [74, 1], [73, 1], [71, 2], [73, 1], [71, 1], [69, 2], [71, 1], [73, 1], [71, 1], [68, 1], [69, 4]];
const rA = [45, 57, 61], rE = [40, 56, 59], rD = [50, 57, 62], rF = [42, 57, 61], rB = [47, 59, 62];
export const orchardCarol = song(0.32, 4, [rA, rD, rA, rE, rA, rD, rE, rA, rF, rE, rD, rA, rB, rF, rE, rA, rA, rD, rE, rA],
  APPLES_A.concat(APPLES_B, APPLES_C, APPLES_B),
  (audio, note, when, long) => { audio.box(note, when, 0.5, audio.music); audio.strings(note, when, long, 0.5); },
  (audio, chord, part, bar, when) => {
    if (part === 0) { audio.harp(chord[0], when, 0.8, audio.music); for (const tone of chord) audio.strings(tone + 12, when, 4 * 0.32, 0.36); }
    else audio.harp(chord[part % 3] + 12, when, 0.26, audio.music);
  }, 1);

// ---- the great tree ----------------------------------------------------------------------------

// Bells and strings, in C, for the last climb.
const gC = [48, 55, 64], gEm2 = [40, 55, 59], gF = [41, 57, 60], gG = [43, 59, 62], gAm2 = [45, 57, 60], gDm2 = [50, 57, 65];
export const greatSong = song(0.225, 8, [gC, gEm2, gF, gG, gAm2, gF, gDm2, gG, gC, gEm2, gF, gG, gAm2, gDm2, gG, gC], [
  [72, 3], [76, 1], [79, 4], [79, 2], [83, 2], [79, 4], [81, 3], [79, 1], [77, 2], [76, 2], [74, 6], [0, 2], [76, 3], [72, 1], [81, 4], [77, 2], [81, 2], [84, 4], [81, 2], [77, 2], [74, 2], [77, 2], [79, 6], [0, 2],
  [84, 3], [83, 1], [79, 4], [83, 2], [79, 2], [76, 4], [81, 3], [79, 1], [77, 2], [81, 2], [79, 6], [77, 1], [76, 1], [76, 2], [81, 2], [84, 2], [83, 2], [81, 3], [79, 1], [77, 4], [79, 2], [83, 2], [86, 2], [83, 2], [84, 6], [0, 2]],
(audio, note, when, long) => { audio.bell(note, when, 0.20, audio.music); audio.flute(note, when, long, 0.42); },
(audio, chord, part, bar, when, sings) => {
  if (part === 0) for (const tone of chord) audio.strings(tone + 12, when, 8 * 0.225, 0.7);
  if (part % 2 === 0) audio.harp(part === 0 ? chord[0] : chord[part / 2 % 3] + 12, when, part ? 0.32 : 0.8, audio.music);
  if (!sings && (part === 3 || part === 7)) audio.box(chord[bar % 3] + 24, when, 0.26, audio.music);
});

// For those who go from house to house: a walking carol in G.
const DOORS = [[67, 1], [71, 1], [74, 1], [71, 1], [76, 2], [72, 2], [74, 1], [74, 1], [71, 2], [69, 3], [0, 1],
  [67, 1], [71, 1], [74, 1], [71, 1], [76, 1], [79, 1], [76, 2], [74, 1], [72, 1], [69, 1], [72, 1], [74, 3], [0, 1],
  [79, 1], [79, 1], [76, 2], [76, 1], [74, 1], [72, 2], [74, 1], [72, 1], [69, 1], [66, 1], [67, 3], [0, 1]];
export const greatCarol = song(0.25, 4, [oG, oC, oG, oD, oG, oC, oD, oG, oEm, oC, oD, oG], DOORS,
  (audio, note, when, long) => { audio.box(note, when, 0.5, audio.music); audio.flute(note, when, long, 0.32); },
  (audio, chord, part, bar, when) => {
    if (part === 0) { audio.harp(chord[0], when, 0.8, audio.music); for (const tone of chord) audio.strings(tone + 12, when, 4 * 0.25, 0.4); }
    if (part === 2) { audio.pluck(chord[1], when, 0.4); audio.pluck(chord[2], when, 0.4); }
  });

// The carol of the Birth again, when the star burns again: with bells and all the strings.
export const grandCarol = song(0.34, 4, BIRTH_CHORDS, BIRTH,
  (audio, note, when, long) => { audio.bell(note + 12, when, 0.17, audio.music); audio.strings(note + 12, when, long, 0.9); audio.box(note + 12, when, 0.3, audio.music); },
  (audio, chord, part, bar, when) => {
    if (part === 0) { for (const tone of chord) audio.strings(tone, when, 4 * 0.34, 0.8); audio.harp(chord[0] - 12, when, 0.8, audio.music); }
    else audio.harp(chord[part % 3] + 12, when, 0.28, audio.music);
  }, 1);

/** Every tree has its own tune and its own carol. */
export const SONGS = {
  house: chain(houseSong, houseCarol), forest: chain(forestSong, forestCarol), kitchen: chain(kitchenSong, kitchenCarol), workshop: chain(workshopSong, workshopCarol),
  bells: chain(bellsSong, bellsCarol),
  lamps: chain(lampsSong, lampsCarol),
  gifts: chain(giftsSong, giftsCarol),
  linen: chain(linenSong, linenCarol),
  orchard: chain(orchardSong, orchardCarol),
  great: chain(greatSong, greatCarol),
  grand: chain(grandCarol, greatSong),
  story: storySong, nativity: chain(birthCarol, nativitySong),
};
