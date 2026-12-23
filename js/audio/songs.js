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
