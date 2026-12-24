#!/usr/bin/env python3
"""The picture gets lighter when the game stays slow, and sharp again when it is fast: python3 tests/pace.py"""
import glob
import os
import socket
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

with socket.socket() as probe:
    probe.bind(('localhost', 0))
    PORT = probe.getsockname()[1]
SHELL = sorted(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-*/*/*headless*shell')))

# The page gets its own clock, so the test decides how fast the pictures come.
CLOCK = """(() => {
  let clock = 1000;
  window.frameTime = 16;
  const next = window.requestAnimationFrame.bind(window);
  const run = () => { clock += window.frameTime; next(run); };
  next(run);
  performance.now = () => clock;
  window.requestAnimationFrame = act => next(() => act(clock));
})()"""
LOOK = """() => [tree.pace.level, document.getElementById('game').width, tree.game.view.effort,
  document.getElementById('shade').hidden]"""

server = subprocess.Popen([sys.executable, 'serve.py', str(PORT)], stdout=subprocess.DEVNULL)
try:
    time.sleep(.5)
    with sync_playwright() as play:
        browser = play.chromium.launch(executable_path=SHELL[-1] if SHELL else None)
        for phone in (False, True):
            page = browser.new_context(viewport={'width': 1366, 'height': 768}, has_touch=phone, is_mobile=phone).new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.add_init_script(CLOCK)
            # An earlier version remembered a slow moment for a month.
            page.add_init_script("localStorage.setItem('bubu-christmas-tree:quality', JSON.stringify([0.5, Date.now()]))")
            page.goto('http://localhost:%d/?test' % PORT)
            page.wait_for_function('window.tree && tree.game.mode === "title"', timeout=30000)
            page.evaluate('tree.play()')
            page.wait_for_function('tree.game.mode === "play"', timeout=30000)
            full = page.evaluate(LOOK)
            page.evaluate('frameTime = 80')
            page.wait_for_function('tree.pace.level === 2', timeout=20000)
            light = page.evaluate(LOOK)
            print('phone ' if phone else 'laptop', full, light)
            assert full[0] == 0 and full[2:] == [1, False]
            assert light[2:] == [0, True] and light[1] == (683 if phone else 1067)
            if not phone:
                page.evaluate('frameTime = 20')
                page.wait_for_function('tree.pace.level === 0', timeout=60000)
                assert page.evaluate(LOOK) == full
            assert not errors and page.evaluate("localStorage.getItem('bubu-christmas-tree:quality')") is None
            page.close()
        browser.close()
        print('ok')
finally:
    server.terminate()
