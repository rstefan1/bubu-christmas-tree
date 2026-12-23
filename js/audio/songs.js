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
 * Most songs are made alike: a melody over chords, one chord for a bar. The first time the melody sings,
 * the second time only the others play, so that the tune does not tire.
 */
function song(pace, bar, chords, melody, sing, others) {
  const tune = [];
  for (const [note, long] of melody) {
    tune.push([note, long]);
    for (let k = 1; k < long; k++) tune.push(null);
  }
  return {
    pace,
    step(audio, beat, when) {
      const count = chords.length, number = Math.floor(beat / bar) % (count * 2), sings = number < count;
      const now = tune[beat % tune.length];
      if (sings && now && now[0]) sing(audio, now[0], when, now[1] * pace);
      others(audio, chords[number % count], beat % bar, number, when, sings);
    },
  };
}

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

export const SONGS = { house: houseSong, forest: forestSong, kitchen: kitchenSong, workshop: workshopSong, story: storySong, nativity: nativitySong };
