#!/usr/bin/env python3
"""Pictures of every screen of the game, on several devices at the same time.

  python3 tests/shots.py <folder> [firefox] [laptop phone ...] [2]     the number is the tree
"""
import glob
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

CACHE = os.path.expanduser('~/.cache/ms-playwright/')
DEVICES = {'laptop': (1366, 768, False), 'wide': (844, 390, True), 'phone': (390, 844, True), 'tablet': (820, 1180, True)}
FIND = '() => { const w = tree.game.world, l = w.level, b = w.bubu, to = (x, y) => { b.reset(x, y); tree.game.view.follow(0, true); }; %s }'
# What is special in every tree: (name, how to get there, seconds before the picture).
PLACES = {
    1: [('garland', 'const g = l.garlands[0].points[3]; to(g[0], g[1] - 60);', .8), ('birds', 'to(b.x, b.y); tree.game.view.birds(b.x, b.y);', .7)],
    2: [('draft', 'const d = l.winds.filter(o => o.draft)[0]; to((d.x0 + d.x1) / 2, d.y1 - 60);', .3),
        ('wind', 'const d = l.winds.filter(o => !o.draft)[0]; to(d.way > 0 ? d.x0 + 150 : d.x1 - 150, d.line);', .6), ('aurora', 'tree.game.view.aurora = 15;', 1.5)],
    3: [('biscuits', 'const d = l.biscuits[1]; to(d.x, d.y - 30);', .8), ('cabin', 'const d = l.ornaments.filter(o => o.type === "cabin")[0]; to(d.x, d.y - 60);', .5),
        ('sweets', 'tree.game.view.sweets(b.x, b.y);', 2)],
    4: [('train', 'const d = l.trains[0]; to(d.x, d.y - 30);', 1), ('wheel', 'const d = l.wheels[0]; to(d.seats[0].x, d.seats[0].y - 60);', .8),
        ('seesaw', 'const d = l.seesaws[0]; to(d.x + 120, d.y - 30);', .4)],
    5: [('bells', 'const d = l.ornaments.filter(o => o.bounce)[0]; to(d.x, d.y - 60);', .5)],
    6: [('lamps', 'const n = l.way[6]; to(n.x, n.y - 60);', .9), ('meteors', 'tree.game.view.meteors && tree.game.view.meteors(b.x, b.y);', .8)],
    7: [('push', 'const d = l.boxes[0]; to(d.x - 260 * Math.sign(d.gate.side || 1), d.y + d.tall - 40);', .6), ('drop', 'const d = l.boxes[1]; to(d.x, d.y - 60);', .6)],
    8: [('bridge', 'const d = l.bridges[0].bar || l.bridges[0]; to(d.x, (d.y || d.y0) - 60);', .8), ('basket', 'const d = l.baskets[0]; to(d.x, d.y - 60);', .6)],
    9: [('rings', 'const d = l.hoops[0]; to(d.x, d.y - 60);', .8), ('apples', 'tree.game.view.apples(b.x, b.y);', .9)],
    10: [('build', 'to(-2600, -30);', .6), ('hung', 'w.choose(1); to(-2300, -260);', .9), ('friends', 'tree.game.view.friends(b.x, b.y);', 1.2)],
}


def shoot(folder, name, fox, tree, port):
    width, height, touch = DEVICES[name]
    with sync_playwright() as play:
        kind = play.firefox if fox else play.chromium
        path = sorted(glob.glob(CACHE + ('firefox-*/firefox/firefox' if fox else 'chromium_headless_shell-*/*/*headless*shell')))[-1]
        browser = kind.launch(executable_path=path)
        page = browser.new_context(viewport={'width': width, 'height': height}, has_touch=touch).new_page()
        page.on('pageerror', lambda error: print('ERROR', name, tree, error, flush=True))
        page.on('console', lambda message: print(name, tree, message.text, flush=True) if message.type in ('error', 'warning') and 'WebGL' not in message.text and 'GPU' not in message.text else None)

        def shot(what, seconds=.7):
            page.wait_for_timeout(seconds * 1000)
            page.screenshot(path='%s/%d-%s-%s.jpg' % (folder, tree, name, what), type='jpeg', quality=85)

        def mode(what):
            page.wait_for_function('tree.game.mode === "%s"' % what, timeout=30000)

        page.goto('http://localhost:%d/?test&tree=%d' % (port, tree))
        page.wait_for_function('window.tree && tree.game.mode === "title"', timeout=30000)
        shot('1-title', 1)
        page.evaluate('touch => { tree.game.touch = touch; tree.play(); }', touch)
        mode('play')
        shot('2-start', 1.2)
        page.evaluate('() => { tree.game.hints = 9; tree.game.lesson.over = 9; document.getElementById("keys").hidden = true; tree.game.world.kept.lantern = 2; tree.game.world.home(); }')
        page.keyboard.down('ArrowRight')
        page.wait_for_timeout(500)
        page.keyboard.up('ArrowRight')
        shot('3-play', .8)
        for what, how, seconds in PLACES[tree]:
            page.evaluate(FIND % how)
            shot('3-' + what, seconds)
        page.evaluate('tree.pause()')
        shot('4-pause', .5)
        page.evaluate('() => { tree.plan.album.slice(0, 3).concat(Object.keys(tree.plan.found)[0]).forEach(name => { tree.save.data.album[name] = 1; }); tree.album(() => {}); }')
        shot('5-album', .5)
        if tree == 1:
            page.evaluate('() => { tree.enterNook(); }')
            page.wait_for_timeout(300)
            page.click('.spot.chest')
            shot('6-nook', .5)
            page.click('.inside .big')
        else:
            page.evaluate('() => { document.getElementById("cards").textContent = ""; tree.game.mode = "play"; }')
        page.evaluate('() => { const w = tree.game.world; w.bubu.reset(w.level.crown.x - 60, w.level.crown.y - 60); }')
        shot('7-top', 1.4)
        mode('story')
        if tree == 10:
            finale(page, shot)
            browser.close()
            return
        shot('8-ask', .6)
        steps = page.evaluate('async id => { const s = (await import("/js/story/texts.js")).STORIES[id]; return s.steps.map(step => [s.names[step.needs], step.scenes.length]); }', tree)
        for k, (label, scenes) in enumerate(steps):
            page.click('[aria-label="%s"]' % label)
            for scene in range(scenes):
                page.wait_for_selector('.next', state='visible', timeout=9000)
                shot('9-%d%d' % (k, scene), .2)
                page.click('.next')
                page.wait_for_timeout(200)
        page.wait_for_selector('.ending', timeout=30000)
        shot('9z-end', 1)
        browser.close()


def finale(page, shot):
    page.wait_for_selector('.scene')
    for k, text in enumerate(page.evaluate('async () => (await import("/js/story/texts.js")).ORDER.map(one => one.text)')):
        page.click('.scene[aria-label="%s"]' % text)
        page.wait_for_timeout(900)
        if k % 3 == 2:
            shot('8-order%d' % (k // 3), .3)
            page.click('.order .big')
            page.wait_for_timeout(300)
    for k in range(8):
        shot('9-end%d' % k, 3.3)
    page.wait_for_selector('.ending', timeout=30000)
    shot('9z-end', 1)
    page.click('text=Brăduțul lui Bubu')
    page.wait_for_selector('.kind')
    shot('9z-little', .8)


if __name__ == '__main__':
    folder = sys.argv[1]
    numbers = [int(word) for word in sys.argv[2:] if word.isdigit()]
    tree = numbers[0] if numbers else 1
    port = 8940 + tree + 20 * ('firefox' in sys.argv)
    if '--one' in sys.argv:
        shoot(folder, sys.argv[3], 'firefox' in sys.argv, tree, port)
        sys.exit()
    os.makedirs(folder, exist_ok=True)
    more = [str(tree)] + (['firefox'] if 'firefox' in sys.argv else [])
    names = [name for name in DEVICES if name in sys.argv[2:]] or list(DEVICES)
    server = subprocess.Popen([sys.executable, 'serve.py', str(port)], stdout=subprocess.DEVNULL)
    try:
        time.sleep(.5)
        jobs = [subprocess.Popen([sys.executable, __file__, folder, '--one', name] + more) for name in names]
        sys.exit(max(job.wait() for job in jobs))
    finally:
        server.terminate()
