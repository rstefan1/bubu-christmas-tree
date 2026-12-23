# Bubu și steaua din vârful bradului

A Christmas game for the browser. The star of the village tree goes out; Bubu, a plush ladybug, climbs
decorated trees to light it again. On top of every tree a globe tells one event from the Gospels.

Plain HTML, CSS and JavaScript modules: no libraries, no build step, only relative paths. Any static server
will do.

    python3 serve.py            # then open http://localhost:8000

## Where things are

- `js/trees/` the plan of every tree; `js/tree/` how a tree grows, how Bubu moves, how all is drawn
- `js/story/texts.js` every religious sentence, with its verse
- `js/audio/` music and sounds, made from plain waves; every tree has its own tune and an old Romanian carol
- `js/core/` drawing (WebGL, or a plain canvas without it), input, saved progress
- `tools/` the scripts that paint the pictures; the game itself does not need them

## Addresses for testing

- `?test` starts from nothing, saves nothing and opens every tree; `?tree=3` opens the third one; `?lantern=3` starts at a lantern; `?top` below the last globe
- `?perf` shows the speed; `?plain` draws without WebGL

## Checks (need Python with Playwright)

    python3 tests/run.py            # two bots climb to the top; looks for crowded or unreachable ornaments
    python3 tests/play.py           # keys, fingers, pause, saved progress; add `firefox` for the other browser
    python3 tests/shots.py <folder> 2 # pictures of every screen of the second tree, on four devices

## Thanks

The melodies of the carols were read from the scores of Cătălin Frâncu (catalin.francu.com, CC BY 4.0).
Their harmony and sound are made for this game.
