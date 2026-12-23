#!/usr/bin/env python3
"""Checks in a real browser: python3 tests/run.py [script in JavaScript that returns something]

Without a script the trees are climbed by the bot. Needs Playwright.
"""
import glob
import json
import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

PORT = 8931
# Any browser that Playwright downloaded before will do.
SHELL = sorted(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-*/*/*headless*shell')))
CLIMB = '''async () => {
  const bot = await import('/tests/bot.js');
  const plan = (await import('/js/trees/cottage.js')).default;
  return { climb: bot.climb(plan), clumsy: bot.climb(plan, true), crowded: bot.crowded(plan) };
}'''

server = subprocess.Popen([sys.executable, 'serve.py', str(PORT)], stdout=subprocess.DEVNULL)
try:
    time.sleep(.6)
    with sync_playwright() as play:
        browser = play.chromium.launch(executable_path=SHELL[-1] if SHELL else None)
        page = browser.new_page()
        page.on('pageerror', lambda error: print('ERROR', error))
        page.goto('http://localhost:%d/tests/' % PORT)
        print(json.dumps(page.evaluate(sys.argv[1] if len(sys.argv) > 1 else CLIMB), indent=1)[:4000])
        browser.close()
finally:
    server.terminate()
