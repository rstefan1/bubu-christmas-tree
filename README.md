# Bubu și steaua din vârful bradului

**A Christmas platform game for the browser, made for children who are just learning to read.**

The star of the village tree has gone out. Bubu, a plush ladybug, climbs ten decorated trees to light it again,
and at the top of the first nine a glass globe tells one part of the Nativity story. The game is in Romanian.

![The title screen, with the ten trees to choose from](docs/title.jpg)

| | |
|---|---|
| ![Bubu slides on a string of lights](docs/garland.jpg) | ![Bubu jumps among golden bells](docs/bells.jpg) |
| ![A lamp lights up under Bubu in the dark tree](docs/lamps.jpg) | ![Bubu swings in a wooden ring](docs/rings.jpg) |

## Highlights

- **Ten trees, ten ways to climb.** Each has its own ornaments, room, music and mechanic.
- **Made for small hands.** Checkpoints at every lantern, forgiving jumps, short hints, and no way to lose.
- **Works on laptops, tablets and phones**, in both orientations, with a keyboard or by touch.
- **Original music, made in code.** Every tune, carol and sound is synthesised with Web Audio; there are no recordings.
- **No dependencies and no build step.** Plain HTML, CSS and JavaScript modules, drawn with WebGL or, without it, a 2D canvas.
- **Private.** No accounts and no tracking; progress stays in the browser's local storage.

## Getting started

You need Python 3, only to serve the files.

```sh
git clone https://github.com/rstefan1/bubu-christmas-tree.git
cd bubu-christmas-tree
python3 serve.py
```

Open <http://localhost:8000>. To play on a phone or tablet in the same network, run `python3 serve.py 8000 0.0.0.0`
and open `http://<your computer's address>:8000` on it.

### Controls

| Action | Keyboard | Touch |
|---|---|---|
| Walk | <kbd>←</kbd> <kbd>→</kbd> or <kbd>A</kbd> <kbd>D</kbd> | the two arrows |
| Jump | <kbd>Space</kbd>, <kbd>↑</kbd> or <kbd>W</kbd> | the red button |
| Glide | hold jump while falling | hold the red button |

## The ten trees

Each tree opens when the one before it is finished.

| | Tree | What is new | Story |
|--:|---|---|---|
| 1 | Casa bunicilor | garlands to slide on | The Annunciation |
| 2 | Pădurea ninsă | wind that lifts and carries | The road to Bethlehem |
| 3 | Turta dulce | biscuits that break underfoot | No room at the inn |
| 4 | Atelierul | trains, wheels and see-saws | The Birth of Jesus |
| 5 | Clopoțeii | tunes to ring on bells | The angels and the shepherds |
| 6 | Bradul stins | lamps to light in the dark | The Magi set out |
| 7 | Darurile | boxes to push and climb | The gifts of the Magi |
| 8 | Pânză și sfoară | bridges and baskets | The flight into Egypt |
| 9 | Livada | swinging rings | The return to Nazareth |
| 10 | Bradul cel Mare | an empty tree, decorated by the child | The whole story, put in order |

The stars on the ornaments are optional. Together with the finished trees, they earn decorations for Bubu's own
little tree. Every line of the story is listed with its Gospel verse in [`js/story/texts.js`](js/story/texts.js).

## Project structure

```text
index.html, css/   the page and its style
js/main.js         starts the game and leads from one screen to the next
js/core/           drawing, input, loading, saved progress, adapting to slow devices
js/tree/           how a tree grows, how Bubu moves, how everything is shown
js/trees/          the plan of each tree
js/story/          story globes, texts and the final puzzle
js/audio/          instruments, sound effects and songs
js/ui/             cards, captions, the little tree, the hidden room
assets/            finished pictures and fonts
tests/             browser checks
tools/             scripts that paint and render the pictures
```

`js/tree/world.js` holds the rules of a tree and knows nothing about pictures or sound; `js/tree/view.js` only draws.
This is what lets the test bots climb without a screen. To change a tree, start from its plan in `js/trees/`.

## Development

There is nothing to compile: edit a file and reload the page.

### Testing addresses

Add these to the address, for example `http://localhost:8000/?tree=3&lantern=2`.

| Parameter | Effect |
|---|---|
| `test` | opens every tree and exposes the game as `window.tree` in the console |
| `tree=3` | opens the third tree |
| `lantern=3` | starts at a given lantern |
| `top` | starts just below the last globe |
| `perf` | shows the frame rate |
| `plain` | draws without WebGL |

With `test`, `tree`, `lantern` or `top`, saved progress is neither read nor changed.

### Checks

The checks play the game in a real browser through [Playwright](https://playwright.dev/python/).

```sh
pip install playwright
playwright install chromium firefox
```

| Command | What it checks |
|---|---|
| `python3 tests/run.py` | a skilled and a clumsy bot climb every tree; also lists crowded ornaments |
| `python3 tests/play.py [firefox]` | controls, pause, saved progress and the end of the game |
| `python3 tests/pace.py` | detail drops when the game is slow and returns when it is fast |
| `python3 tests/shots.py <folder> 2` | takes pictures of every screen of tree 2 on four devices |

`play.py` also measures speed, so run it while the computer is not busy.

### Pictures

The finished pictures are in `assets/`, so the game does not need these tools. The scripts in `tools/paint/` use NumPy,
OpenCV and Pillow; those in `tools/render/` run inside [Blender](https://www.blender.org/) and render Bubu.

```sh
python3 tools/paint/trees.py cottage     # paints and packs the first tree
```

## License

- **Code**, including the drawings and sound effects it makes: [MIT](LICENSE).
- **Pictures, music and texts:** [CC BY-NC-ND 4.0](LICENSE-CONTENT.txt). They may be shared with attribution, but not
  sold or published in a modified form.
- **Not covered:** the likeness of Bubu, which is based on a commercially sold plush toy; the Bible quotations; and the
  Baloo 2 font, which has [its own license](assets/fonts/OFL.txt).
