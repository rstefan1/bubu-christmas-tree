// The first tree: the grandparents' house. Globes that throw Bubu up, garlands to slide on.
export default {
  id: 1,
  name: 'Casa bunicilor',
  folder: 'tree-1',
  seed: 24,
  rows: 18, first: 336, step: 540,
  base: 4300, top: 430, slope: 1.22,
  across: 2500,             // the longest walk along one row
  side: 1,                  // the way starts towards the right
  kinds: ['ruby', 'honey', 'plum', 'ivory', 'red', 'bell', 'ruby', 'honey'],
  gifts: [[-2300, 'gift1', 150, 96], [-3300, 'gift2', 132, 80], [-900, 'gift3', 172, 108], [700, 'gift2', 132, 80], [2100, 'gift1', 150, 96], [3200, 'gift3', 172, 108]],
  garlands: [2, 6, 10, 14],
  items: [['wing', 1], ['house', 4], ['scroll', 6]],
  surprises: [['birds', 3, -1], ['room', 7, 1, 'house']],
};
