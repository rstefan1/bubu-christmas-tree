// What every ornament is like. Heights are measured down from its ring, in units of the game.
//   top: from the ring to the place where Bubu stands; half: half of the width she can stand on;
//   size: the radius of what is seen, for its light; middle: from the ring to the middle.
//   bounce: it throws Bubu up; crumble: seconds until it breaks under her.
const SOFT = 2.2;

export const KINDS = {
  // The grandparents' house
  red: { top: 86, half: 128, size: 190, middle: 262, name: 'Globul mare, roșu' },
  ruby: { top: 66, half: 96, size: 142, middle: 196, name: 'Globul trandafiriu' },
  honey: { top: 68, half: 99, size: 146, middle: 201, name: 'Globul ca mierea' },
  plum: { top: 62, half: 90, size: 134, middle: 185, name: 'Globul mov' },
  ivory: { top: 55, half: 80, size: 118, middle: 163, name: 'Globul alb' },
  blue: { top: 64, half: 98, size: 138, middle: 190, bounce: true, name: 'Globul săltăreț' },
  bell: { top: 52, half: 74, size: 100, middle: 140, name: 'Clopoțelul' },
  house: { top: 55, half: 134, size: 165, middle: 190, name: 'Căsuța' },
  // The snowy forest
  frost: { top: 68, half: 99, size: 146, middle: 201, name: 'Globul de gheață' },
  pinecone: { top: 46, half: 82, size: 135, middle: 175, name: 'Conul de brad' },
  robin: { top: 68, half: 86, size: 122, middle: 160, name: 'Măcăleandrul' },
  icicle: { top: 34, half: 82, size: 120, middle: 130, name: 'Țurțurii' },
  mitten: { top: 54, half: 82, size: 140, middle: 190, name: 'Mănușa' },
  // Gingerbread: what is baked breaks, what is sugar holds
  heart: { top: 86, half: 98, size: 125, middle: 160, crumble: SOFT, name: 'Inima de turtă' },
  cookie: { top: 71, half: 90, size: 120, middle: 179, crumble: SOFT, name: 'Turta cu fulg' },
  man: { top: 57, half: 76, size: 142, middle: 185, crumble: SOFT, name: 'Omulețul de turtă' },
  cane: { top: 33, half: 78, size: 130, middle: 150, name: 'Bastonașul' },
  candy: { top: 69, half: 88, size: 112, middle: 142, name: 'Bomboana roșie' },
  mint: { top: 61, half: 82, size: 104, middle: 127, name: 'Bomboana verde' },
  cabin: { top: 58, half: 116, size: 160, middle: 190, bounce: true, name: 'Căsuța cu lumină' },
  'cabin-dark': { top: 58, half: 116, size: 160, middle: 190, name: 'Căsuța închisă' },
  // The workshop
  horse: { top: 116, half: 88, size: 135, middle: 165, name: 'Căluțul' },
  drum: { top: 70, half: 104, size: 120, middle: 145, name: 'Toba' },
  spinner: { top: 112, half: 88, size: 125, middle: 165, name: 'Titirezul' },
  cube: { top: 63, half: 96, size: 122, middle: 155, name: 'Cubul' },
  soldier: { top: 39, half: 60, size: 155, middle: 190, name: 'Soldățelul' },
  musicbox: { top: 75, half: 104, size: 138, middle: 170, name: 'Cutia muzicală' },
  // The bells
  goldbell: { top: 55, half: 70, size: 125, middle: 135, name: 'Clopotul de aur' },
  silverbell: { top: 51, half: 65, size: 116, middle: 126, name: 'Clopotul de argint' },
  whitebell: { top: 53, half: 67, size: 120, middle: 130, name: 'Clopotul alb' },
  chime: { top: 66, half: 84, size: 148, middle: 160, name: 'Clopotul cu sunet' },
  trio: { top: 72, half: 92, size: 122, middle: 150, name: 'Zurgălăii' },
  whitebow: { top: 56, half: 104, size: 130, middle: 135, name: 'Funda albă' },
  pearl: { top: 66, half: 96, size: 140, middle: 193, name: 'Globul de sidef' },
  harp: { top: 66, half: 84, size: 130, middle: 145, bounce: true, name: 'Harpa' },
  sash: { top: 12, half: 136, size: 140, middle: 45, name: 'Drumul de mătase' },
  // The dark tree; `on`: there is a second picture, for when it shines
  'lamp-red': { top: 34, half: 62, size: 130, middle: 175, on: true, name: 'Becul roșu' },
  'lamp-amber': { top: 34, half: 62, size: 130, middle: 175, on: true, name: 'Becul galben' },
  'lamp-green': { top: 34, half: 62, size: 130, middle: 175, on: true, name: 'Becul verde' },
  'lamp-blue': { top: 34, half: 62, size: 130, middle: 175, on: true, name: 'Becul albastru' },
  paperstar: { top: 60, half: 72, size: 130, middle: 175, on: true, name: 'Steaua de hârtie' },
  moon: { top: 180, half: 84, size: 130, middle: 205, on: true, name: 'Luna de hârtie' },
  beacon: { top: 31, half: 80, size: 130, middle: 145, on: true, bounce: true, name: 'Lampionul' },
  // The presents
  boxwine: { top: 72, half: 108, size: 125, middle: 165, name: 'Cutia roșie' },
  boxblue: { top: 66, half: 98, size: 125, middle: 165, name: 'Cutia albastră' },
  boxgold: { top: 76, half: 112, size: 125, middle: 150, name: 'Cutia aurie' },
  hatbox: { top: 72, half: 110, size: 125, middle: 150, name: 'Cutia rotundă' },
  pouch: { top: 58, half: 58, size: 130, middle: 180, name: 'Săculețul' },
  velvet: { top: 66, half: 96, size: 142, middle: 197, name: 'Globul de catifea' },
  redbow: { top: 56, half: 104, size: 130, middle: 135, name: 'Funda roșie' },
  jack: { top: 60, half: 92, size: 135, middle: 160, bounce: true, name: 'Cutia cu arc' },
  kitten: { top: 34, half: 56, size: 140, middle: 170, name: 'Pisicuța' },
  // Straw, string and linen
  strawstar: { top: 82, half: 74, size: 130, middle: 158, name: 'Steaua de paie' },
  stringball: { top: 60, half: 84, size: 126, middle: 182, name: 'Globul de sfoară' },
  redball: { top: 54, half: 76, size: 112, middle: 163, name: 'Globul roșu de sfoară' },
  linenheart: { top: 48, half: 92, size: 118, middle: 138, name: 'Inima de pânză' },
  linenbird: { top: 90, half: 98, size: 120, middle: 143, name: 'Pasărea de pânză' },
  spool: { top: 45, half: 92, size: 120, middle: 140, name: 'Mosorul' },
  jarlamp: { top: 78, half: 62, size: 115, middle: 170, name: 'Lumânarea din borcan' },
  mouse: { top: 72, half: 54, size: 130, middle: 165, name: 'Șoricelul de pânză' },
  // The orchard
  apple: { top: 66, half: 94, size: 118, middle: 168, name: 'Mărul roșu' },
  goldapple: { top: 60, half: 86, size: 108, middle: 154, name: 'Mărul de aur' },
  pear: { top: 57, half: 62, size: 118, middle: 190, name: 'Para' },
  walnut: { top: 58, half: 64, size: 105, middle: 164, name: 'Nuca aurită' },
  orange: { top: 40, half: 72, size: 110, middle: 145, name: 'Felia de portocală' },
  cinnamon: { top: 82, half: 106, size: 110, middle: 138, name: 'Scorțișoara' },
  hopper: { top: 70, half: 90, size: 118, middle: 180, bounce: true, name: 'Mărul săltăreț' },
  hedgehog: { top: 84, half: 66, size: 130, middle: 170, name: 'Ariciul' },
};

/** Tones of the light around a touched ornament. */
export const LIGHTS = {
  red: [1, 0.55, 0.34], ruby: [1, 0.5, 0.6], honey: [1, 0.74, 0.32], plum: [0.82, 0.56, 1], ivory: [1, 0.84, 0.6],
  blue: [0.45, 0.72, 1], bell: [1, 0.78, 0.36], house: [1, 0.7, 0.36],
  frost: [0.6, 0.85, 1], pinecone: [1, 0.76, 0.46], robin: [1, 0.62, 0.34], icicle: [0.6, 0.86, 1], mitten: [1, 0.5, 0.45],
  heart: [1, 0.68, 0.36], cookie: [1, 0.72, 0.4], man: [1, 0.7, 0.4], cane: [1, 0.56, 0.5], candy: [1, 0.5, 0.46], mint: [0.5, 1, 0.66], cabin: [1, 0.76, 0.36], 'cabin-dark': [0.8, 0.7, 1],
  horse: [1, 0.76, 0.42], drum: [1, 0.6, 0.45], spinner: [1, 0.8, 0.4], cube: [1, 0.82, 0.4], soldier: [1, 0.6, 0.5], musicbox: [1, 0.8, 0.5],
  goldbell: [1, 0.78, 0.36], silverbell: [0.75, 0.86, 1], whitebell: [1, 0.92, 0.76], chime: [1, 0.8, 0.4], trio: [1, 0.8, 0.45], whitebow: [0.9, 0.93, 1], pearl: [1, 0.9, 0.75], harp: [1, 0.8, 0.4], sash: [0.95, 0.95, 1],
  'lamp-red': [1, 0.36, 0.28], 'lamp-amber': [1, 0.72, 0.3], 'lamp-green': [0.36, 1, 0.6], 'lamp-blue': [0.36, 0.68, 1], paperstar: [1, 0.82, 0.5], moon: [1, 0.82, 0.5], beacon: [1, 0.7, 0.34],
  boxwine: [1, 0.56, 0.42], boxblue: [0.7, 0.62, 1], boxgold: [1, 0.8, 0.4], hatbox: [0.7, 0.62, 1], pouch: [0.4, 1, 0.68], velvet: [1, 0.6, 0.45], redbow: [1, 0.55, 0.45], jack: [0.8, 0.66, 1], kitten: [1, 0.76, 0.46],
  strawstar: [1, 0.84, 0.44], stringball: [1, 0.78, 0.42], redball: [1, 0.56, 0.4], linenheart: [1, 0.86, 0.66], linenbird: [0.6, 0.8, 1], spool: [1, 0.58, 0.46], jarlamp: [1, 0.74, 0.34], mouse: [0.9, 0.84, 1],
  apple: [1, 0.5, 0.36], goldapple: [1, 0.8, 0.38], pear: [0.76, 1, 0.42], walnut: [1, 0.8, 0.4], orange: [1, 0.66, 0.26], cinnamon: [1, 0.62, 0.38], hopper: [0.7, 1, 0.44], hedgehog: [1, 0.76, 0.5],
};
