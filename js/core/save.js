// What the child did, kept in the browser.
const KEY = 'bubu-christmas-tree:v1';
const EMPTY = () => ({ sound: true, trees: {}, album: {} });

let data = EMPTY();
let silent = false;

try {
  const kept = JSON.parse(localStorage.getItem(KEY));
  if (kept && typeof kept === 'object') data = Object.assign(data, kept);
} catch (error) { /* private window: the game works, only without a memory */ }

export const save = {
  get data() { return data; },
  /** Testing: nothing is read or written. */
  forget() { silent = true; data = EMPTY(); },
  tree(id) {
    if (!data.trees[id]) data.trees[id] = { stars: {}, items: {}, lantern: -1, done: false };
    return data.trees[id];
  },
  stars() {
    return Object.keys(data.trees).reduce((sum, id) => sum + Object.keys(data.trees[id].stars).length, 0);
  },
  write() {
    if (silent) return;
    try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (error) { /* no room or not allowed */ }
  },
};
