#!/usr/bin/env python3
"""Checks in a real browser: python3 tests/run.py [script in JavaScript that returns something]

Without a script the trees are climbed by the bot. Needs Playwright.
"""
import glob
import json
import os
import socket
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

# A free port, so that several checks can run at the same time.
with socket.socket() as probe:
    probe.bind(('localhost', 0))
    PORT = probe.getsockname()[1]
# Any browser that Playwright downloaded before will do.
SHELL = sorted(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-*/*/*headless*shell')))
CLIMB = '''async () => {
  const bot = await import('/tests/bot.js');
  const { TREES } = await import('/js/trees/index.js');
  return TREES.map(plan => {
    const good = bot.climb(plan), slow = bot.climb(plan, true), look = bot.crowded(plan);
    return [plan.name, good.ok ? good : { failed: good }, slow.ok ? { time: slow.time, count: slow.count, hard: slow.hard } : { failed: slow }, look];
  });
}'''

server = subprocess.Popen([sys.executable, 'serve.py', str(PORT)], stdout=subprocess.DEVNULL)
try:
    time.sleep(.6)
    with sync_playwright() as play:
        browser = play.chromium.launch(executable_path=SHELL[-1] if SHELL else None)
        page = browser.new_page()
        page.on('pageerror', lambda error: print('ERROR', error))
        page.goto('http://localhost:%d/tests/' % PORT)
        print(json.dumps(page.evaluate(sys.argv[1] if len(sys.argv) > 1 else CLIMB), ensure_ascii=False)[:9000])
        browser.close()
finally:
    server.terminate()
