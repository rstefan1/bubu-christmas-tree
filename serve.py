#!/usr/bin/env python3
"""The game on this computer: python3 serve.py [port] [address]

`python3 serve.py 8000 0.0.0.0` also opens it to phones in the same Wi-Fi network.
"""
import http.server
import os
import sys


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.webp': 'image/webp', '.woff2': 'font/woff2'}

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, *words):
        pass


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    address = sys.argv[2] if len(sys.argv) > 2 else '127.0.0.1'
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print('http://localhost:%d' % port)
    http.server.ThreadingHTTPServer((address, port), Handler).serve_forever()
