#!/usr/bin/env python3
"""Plays like a child: title, introduction, keys or fingers, pause, a new visit. python3 tests/play.py [firefox]"""
import glob
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

CACHE = os.path.expanduser('~/.cache/ms-playwright/')
fox = 'firefox' in sys.argv
PORT = 8935 if fox else 8934
WHERE = '() => { const w = tree.game.world; return [Math.round(w.bubu.x), Math.round(w.bubu.y), w.count, w.kept.lantern]; }'
failed = []


def check(what, good, more=''):
    print('ok  ' if good else 'FAIL', what, more, flush=True)
    if not good:
        failed.append(what)


server = subprocess.Popen([sys.executable, 'serve.py', str(PORT)], stdout=subprocess.DEVNULL)
try:
    time.sleep(.5)
    with sync_playwright() as play:
        kind = play.firefox if fox else play.chromium
        path = sorted(glob.glob(CACHE + ('firefox-*/firefox/firefox' if fox else 'chromium_headless_shell-*/*/*headless*shell')))[-1]
        browser = kind.launch(executable_path=path)
        context = browser.new_context(viewport={'width': 960, 'height': 540})
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto('http://localhost:%d/?debug' % PORT)
        page.wait_for_function('window.tree && tree.game.mode === "title"', timeout=30000)
        page.click('text=Începe')
        page.wait_for_function('tree.game.mode === "play"', timeout=30000)
        check('introduction leads to the tree', page.evaluate('tree.sound.context !== null && tree.sound.song !== null'), 'with music')
        page.wait_for_timeout(800)
        check('the keys are drawn', page.is_visible('#keys .key.space'))
        x0, y0 = page.evaluate(WHERE)[:2]
        page.keyboard.down('ArrowRight')
        page.wait_for_timeout(700)
        x1 = page.evaluate(WHERE)[0]
        check('arrow walks', x1 > x0 + 100, (x0, x1))
        page.keyboard.up('ArrowRight')
        page.wait_for_timeout(400)
        page.keyboard.down('Space')
        page.wait_for_timeout(300)
        y1 = page.evaluate(WHERE)[1]
        check('space jumps', y1 < y0 - 100, (y0, y1))
        page.keyboard.up('Space')
        page.wait_for_timeout(1500)
        check('the drawn keys leave when they were tried', not page.is_visible('#keys'))
        # Along the way by itself, with the same questions as a player's.
        page.evaluate('''() => { const w = tree.game.world, node = w.level.way[2]; w.bubu.reset(node.x, node.y - 60); }''')
        try:
            page.wait_for_function('document.getElementById("count").textContent === "1"', timeout=3000)
        except Exception:
            pass
        check('a star is counted', page.inner_text('#count') == '1', page.inner_text('#count'))
        page.keyboard.press('Escape')
        check('escape stops', page.evaluate('tree.game.mode') == 'pause')
        page.click('text=Oprește sunetul')
        check('sound off', page.evaluate('tree.sound.on') is False)
        page.click('text=Joacă')
        page.evaluate('''() => { const w = tree.game.world, limb = w.level.limbs[1]; w.bubu.reset(limb.x, limb.y - 80); }''')
        page.wait_for_timeout(1200)
        kept = page.evaluate(WHERE)
        check('lantern lit', kept[3] == 1, kept)
        page.reload()
        page.wait_for_function('window.tree && tree.game.mode === "title"', timeout=30000)
        page.click('text=Continuă')
        page.wait_for_function('tree.game.mode === "play"', timeout=30000)
        again = page.evaluate(WHERE)
        check('a new visit goes on from the lantern', again[2:] == kept[2:] and abs(again[1] - kept[1]) < 60, again)
        check('sound stays off', page.evaluate('tree.sound.on') is False)
        # The room in the little house.
        page.evaluate('''() => { const w = tree.game.world, house = w.level.ornaments.filter(o => o.surprise === 'room')[0]; w.bubu.reset(house.x, house.y - 60); }''')
        page.wait_for_selector('#enter', state='visible', timeout=5000)
        page.keyboard.press('Enter')
        page.wait_for_selector('.nook', timeout=5000)
        page.click('text=Înapoi în brad')
        check('in and out of the little house', page.evaluate('tree.game.mode') == 'play')
        # Home and back, then the next tree, which opens only after this one.
        page.click('#home')
        page.wait_for_function('tree.game.mode === "title"', timeout=9000)
        check('the house leads to the menu', page.locator('.tree.open').count() == 1, 'one tree open')
        page.wait_for_timeout(600)
        page.click('text=Continuă')
        page.wait_for_function('tree.game.mode === "play"', timeout=30000)
        page.wait_for_timeout(700)
        page.evaluate('() => { const w = tree.game.world; w.bubu.reset(w.level.crown.x - 60, w.level.crown.y - 60); }')
        for _ in range(3):
            page.wait_for_function('document.querySelector(".slot.open")', timeout=15000)
            for thing in page.locator('.thing:not([disabled])').all():
                if page.evaluate('document.querySelector(".slot.open") !== null'):
                    thing.click()
                    page.wait_for_timeout(900)
            while page.evaluate('!document.querySelector(".slot.open") && !!document.querySelector(".story")'):
                page.wait_for_timeout(200)
                if page.is_visible('.next'):
                    page.click('.next')
        page.click('text=Următorul brad', timeout=30000)
        page.wait_for_function('tree.plan.id === 2 && tree.game.mode === "play"', timeout=30000)
        check('the story leads to the second tree', page.evaluate('tree.save.tree(1).done') is True)
        page.wait_for_timeout(700)
        page.click('#home')
        page.wait_for_function('tree.game.mode === "title"', timeout=9000)
        check('two trees are open now', page.locator('.tree.open').count() == 2)
        page.wait_for_timeout(600)
        page.click('[aria-label="Casa bunicilor"]')
        page.wait_for_function('tree.plan.id === 1 && tree.game.mode === "title"', timeout=30000)
        page.wait_for_timeout(900)
        page.click('text=Continuă')
        page.wait_for_function('tree.game.mode === "play"', timeout=30000)
        # Speed of the code alone, without the painting of the browser.
        work = page.evaluate('''() => { const g = tree.game, list = []; for (let k = 0; k < 200; k++) { const t = performance.now(); g.world.update(1 / 60, tree.input.read()); g.view.draw(1 / 60); list.push(performance.now() - t); } list.sort((a, b) => a - b); return [list[100], list[190], tree.gfx.kind]; }''')
        check('a picture is made quickly', work[0] < 8, work)
        check('no errors', not errors, errors[:3])
        # The last tree is empty: ornaments are chosen with keys. Its end lights the village.
        page = context.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto('http://localhost:%d/?test&tree=10' % PORT)
        page.wait_for_function('window.tree && tree.game.mode === "title"', timeout=30000)
        page.evaluate('tree.play()')
        page.wait_for_function('tree.game.mode === "play"', timeout=30000)
        page.wait_for_selector('#tray button')
        page.wait_for_timeout(500)
        bare = page.evaluate('tree.game.world.level.ornaments.every(item => item.empty)')
        page.keyboard.press('2')
        page.wait_for_timeout(300)
        check('a key hangs an ornament', bare and page.evaluate('tree.game.world.level.ornaments.filter(item => !item.empty).length') > 0)
        page.evaluate('() => { const w = tree.game.world; w.bubu.reset(w.level.crown.x - 60, w.level.crown.y - 60); }')
        page.wait_for_selector('.scene', timeout=15000)
        texts = page.evaluate('async () => (await import("/js/story/texts.js")).ORDER.map(one => one.text)')
        page.click('.scene[aria-label="%s"]' % texts[1])
        check('a wrong picture stays', page.locator('.frame.full').count() == 0)
        for k, text in enumerate(texts):
            page.wait_for_timeout(500)
            page.click('.scene[aria-label="%s"]' % text)
            page.wait_for_timeout(800)
            if k % 3 == 2:
                page.click('.order .big')
        page.click('.ending >> text=Brăduțul lui Bubu', timeout=60000)
        check('the last tree is done', page.evaluate('tree.save.tree(10).done') is True)
        page.wait_for_selector('.kind[data-name=top]')
        page.wait_for_timeout(500)
        thing, fir = page.locator('.kind[data-name=top]').bounding_box(), page.locator('.fir').bounding_box()
        page.mouse.move(thing['x'] + 20, thing['y'] + 20)
        page.mouse.down()
        page.mouse.move(fir['x'] + fir['width'] / 2, fir['y'] + fir['height'] * .1, steps=5)
        page.mouse.up()
        check('the little tree keeps its star', page.evaluate('tree.save.data.little.length') == 1)
        page.click('.little >> text=Înapoi')
        check('back to the menu', page.evaluate('tree.game.mode') == 'title')
        # Old devices: no WebGL.
        page = context.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto('http://localhost:%d/?test&plain' % PORT)
        page.wait_for_function('window.tree && tree.game.mode === "title"', timeout=30000)
        page.evaluate('tree.play()')
        page.wait_for_function('tree.game.mode === "play"', timeout=30000)
        page.evaluate('() => { tree.game.world.kept.lantern = 2; tree.game.world.home(); }')
        page.wait_for_timeout(1500)
        if len(sys.argv) > 1 and '/' in sys.argv[-1]:
            page.screenshot(path=sys.argv[-1])
        first = page.evaluate('() => { window.pictures = 0; const step = () => { pictures++; requestAnimationFrame(step); }; step(); return performance.now(); }')
        page.keyboard.down('ArrowRight')
        page.wait_for_timeout(3000)
        speed = page.evaluate('first => pictures / (performance.now() - first) * 1000', first)
        check('plain canvas draws', speed > 20 and not errors, '%.0f pictures a second %s' % (speed, errors[:2]))
        if not fox:
            page = browser.new_context(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True).new_page()
            page.goto('http://localhost:%d/?test' % PORT)
            page.wait_for_function('window.tree && tree.game.mode === "title"', timeout=30000)
            page.evaluate('tree.play()')
            page.wait_for_function('tree.game.mode === "play"', timeout=30000)
            page.wait_for_timeout(600)
            hand = page.context.new_cdp_session(page)
            pad, jump = page.locator('#pad').bounding_box(), page.locator('#jump').bounding_box()
            right = {'x': pad['x'] + pad['width'] * .75, 'y': pad['y'] + 40, 'id': 1}
            up = {'x': jump['x'] + 40, 'y': jump['y'] + 40, 'id': 2}
            start = page.evaluate(WHERE)
            hand.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [right]})
            page.wait_for_timeout(400)
            hand.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [right, up]})
            page.wait_for_timeout(300)
            now = page.evaluate(WHERE)
            hand.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
            check('two fingers walk and jump', now[0] > start[0] + 80 and now[1] < start[1] - 80, (start, now))
        browser.close()
finally:
    server.terminate()
sys.exit(bool(failed))
