// The fifth tree: the bells. Three times a tune has to be rung; then a way of white silk opens.
export default {
  id: 5,
  name: 'Clopoțeii',
  folder: 'tree-5',
  seed: 88,
  rows: 16, first: 440, step: 640,
  base: 4300, top: 430, slope: 1.22,
  across: 2400,
  side: 1,
  kinds: ['goldbell', 'pearl', 'whitebow', 'silverbell', 'trio', 'whitebell', 'pearl', 'goldbell'],
  gifts: [[-2300, 'gift1', 150, 118], [-3300, 'gift2', 140, 92], [-900, 'gift3', 160, 130], [700, 'gift2', 140, 92], [2100, 'gift1', 150, 118], [3200, 'gift3', 160, 130]],
  lift: 'harp', stairs: ['whitebow', 'pearl'],
  // Bells along the way with their notes; `order` says which one is rung first; `phrase` is heard at the end.
  cross: { kind: 'melody', rows: [2, 6, 10], tunes: [
    { notes: [64, 69, 71, 72], order: [0, 1, 2, 3], phrase: [[64, 2], [69, 2], [71, 2], [72, 2], [71, 1], [72, 1], [71, 1], [64, 1], [69, 4]] },
    { notes: [72, 74, 76, 71], order: [0, 2, 1, 3], phrase: [[72, 1], [76, 3], [74, 1], [71, 1], [72, 1], [74, 1], [72, 2], [76, 1], [74, 1], [72, 1], [71, 1], [69, 2]] },
    { notes: [73, 76, 69, 74], order: [1, 3, 0, 2], phrase: [[69, 1], [73, 1], [74, 1], [76, 1], [78, 2], [76, 1], [73, 1], [71, 1], [74, 1], [73, 1], [71, 1], [69, 4]] },
  ] },
  bulbs: ['warm', 'amber', 'warm'],
  items: [['sheep', 1], ['glory', 4], ['manger', 6]],
  surprises: [['doves', 3, 1], ['carillon', 8, -1]],
  album: ['goldbell', 'silverbell', 'whitebell', 'trio', 'whitebow', 'pearl', 'harp', 'chime'],
  found: { doves: ['bird-up', 'Surpriză: porumbeii'], carillon: ['trio', 'Surpriză: toți clopoții'] },
  song: 'bells',
  intro: ['Aici fiecare clopot are un sunet.', 'Sună-i pe rând și ascultă!'],
  hints: { melody: 'Sari pe clopotul care strălucește!', harp: 'Harpa te aruncă sus!', sash: 'S-a deschis drumul. Urcă!' },
};
