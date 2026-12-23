// What every ornament is like. Heights are measured down from its ring, in units of the game.
//   top: from the ring to the place where Bubu stands; half: half of the width she can stand on;
//   size: the radius of what is seen, for its light; middle: from the ring to the middle.
export const KINDS = {
  red: { top: 86, half: 128, size: 190, middle: 262, name: 'Globul mare, roșu' },
  ruby: { top: 66, half: 96, size: 142, middle: 196, name: 'Globul trandafiriu' },
  honey: { top: 68, half: 99, size: 146, middle: 201, name: 'Globul ca mierea' },
  plum: { top: 62, half: 90, size: 134, middle: 185, name: 'Globul mov' },
  ivory: { top: 55, half: 80, size: 118, middle: 163, name: 'Globul alb' },
  blue: { top: 64, half: 98, size: 138, middle: 190, bounce: true, name: 'Globul săltăreț' },
  bell: { top: 52, half: 74, size: 100, middle: 140, ring: true, name: 'Clopoțelul' },
  house: { top: 55, half: 134, size: 165, middle: 190, name: 'Căsuța' },
};

/** Tones of the light around a touched ornament. */
export const LIGHTS = {
  red: [1, 0.55, 0.34], ruby: [1, 0.5, 0.6], honey: [1, 0.74, 0.32], plum: [0.82, 0.56, 1], ivory: [1, 0.84, 0.6],
  blue: [0.45, 0.72, 1], bell: [1, 0.78, 0.36], house: [1, 0.7, 0.36],
};
