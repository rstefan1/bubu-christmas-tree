#!/usr/bin/env python3
"""Pictures of every screen of the game, on several devices at the same time.

  python3 tests/shots.py <folder> [firefox] [laptop phone ...]
"""
import glob
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

PORT = 8932
CACHE = os.path.expanduser('~/.cache/ms-playwright/')
DEVICES = {'laptop': (1366, 768, False), 'wide': (844, 390, True), 'phone': (390, 844, True), 'tablet': (820, 1180, True)}


def shoot(folder, name, fox):
    width, height, touch = DEVICES[name]
    with sync_playwright() as play:
        kind = play.firefox if fox else play.chromium
        path = sorted(glob.glob(CACHE + ('firefox-*/firefox/firefox' if fox else 'chromium_headless_shell-*/*/*headless*shell')))[-1]
        browser = kind.launch(executable_path=path)
        page = browser.new_context(viewport={'width': width, 'height': height}, has_touch=touch).new_page()
        page.on('pageerror', lambda error: print('ERROR', name, error, flush=True))
        page.on('console', lambda message: print(name, message.text, flush=True) if message.type == 'error' else None)

        def shot(what, seconds=.7):
            page.wait_for_timeout(seconds * 1000)
            page.screenshot(path='%s/%s-%s.png' % (folder, name, what))

        def mode(what):
            page.wait_for_function('tree.game.mode === "%s"' % what, timeout=30000)

        page.goto('http://localhost:%d/?test' % PORT)
        page.wait_for_function('window.tree && tree.game.mode === "title"', timeout=30000)
        shot('1-title', 1)
        page.evaluate('touch => { tree.game.touch = touch; tree.play(); }', touch)
        mode('play')
        shot('2-start', 1.2)
        page.evaluate('() => { tree.game.hints = 9; tree.game.world.kept.lantern = 2; tree.game.world.home(); }')
        page.keyboard.down('ArrowRight')
        page.wait_for_timeout(500)
        page.keyboard.up('ArrowRight')
        shot('3-play', .8)
        page.evaluate('tree.pause()')
        shot('4-pause', .5)
        page.evaluate('() => { tree.save.data.album = {red: 1, honey: 1, birds: 1}; tree.album(() => {}); }')
        shot('5-album', .5)
        page.evaluate('() => { tree.enterNook(); }')
        page.wait_for_timeout(300)
        page.click('.spot.chest')
        shot('6-nook', .5)
        page.click('.inside .big')
        page.evaluate('() => { const w = tree.game.world; w.bubu.reset(w.level.crown.x - 60, w.level.crown.y - 60); }')
        shot('7-top', 1.4)
        mode('story')
        shot('8-ask', .6)
        for k, thing in enumerate(('wing', 'house', 'scroll')):
            labels = {'wing': 'Aripa îngerului', 'house': 'Casa din Nazaret', 'scroll': 'Vestea'}
            page.click('[aria-label="%s"]' % labels[thing])
            for scene in range(3 if thing == 'scroll' else 1):
                page.wait_for_selector('.next', state='visible', timeout=9000)
                shot('9-%s%d' % (thing, scene), .2)
                page.click('.next')
                page.wait_for_timeout(200)
        page.wait_for_selector('.ending', timeout=20000)
        shot('9z-end', 1)
        browser.close()


if __name__ == '__main__':
    folder = sys.argv[1]
    if '--one' in sys.argv:
        shoot(folder, sys.argv[3], 'firefox' in sys.argv)
        sys.exit()
    os.makedirs(folder, exist_ok=True)
    fox = ['firefox'] if 'firefox' in sys.argv else []
    names = [name for name in DEVICES if name in sys.argv[2:]] or list(DEVICES)
    server = subprocess.Popen([sys.executable, 'serve.py', str(PORT)], stdout=subprocess.DEVNULL)
    try:
        time.sleep(.5)
        jobs = [subprocess.Popen([sys.executable, __file__, folder, '--one', name] + fox) for name in names]
        sys.exit(max(job.wait() for job in jobs))
    finally:
        server.terminate()
