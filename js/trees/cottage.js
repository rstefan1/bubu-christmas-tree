// The first tree: the grandparents' house. Globes that throw Bubu up, garlands to slide on.
export default {
  id: 1,
  name: 'Casa bunicilor',
  folder: 'tree-1',
  seed: 24,
  rows: 16, first: 440, step: 640,
  base: 4300, top: 430, slope: 1.22,
  across: 2500,             // the longest walk along one row
  side: 1,                  // the way starts towards the right
  kinds: ['ruby', 'honey', 'plum', 'ivory', 'red', 'bell', 'ruby', 'honey'],
  gifts: [[-2300, 'gift1', 150, 96], [-3300, 'gift2', 132, 80], [-900, 'gift3', 172, 108], [700, 'gift2', 132, 80], [2100, 'gift1', 150, 96], [3200, 'gift3', 172, 108]],
  lift: 'blue', stairs: ['bell', 'ivory'],
  cross: { kind: 'garland', rows: [2, 6, 10] },
  bulbs: ['warm'],
  items: [['wing', 1], ['house', 4], ['scroll', 6]],
  surprises: [['birds', 3, -1], ['room', 7, 1, 'house']],
  album: ['red', 'ruby', 'honey', 'plum', 'ivory', 'blue', 'bell'],
  found: { room: ['house', 'Surpriză: căsuța'], birds: ['bird-up', 'Surpriză: păsările'] },
  song: 'house',
  hints: { gift: 'Sari pe globuri și adună steluțe!' },
};
