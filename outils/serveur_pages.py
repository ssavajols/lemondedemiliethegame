"""Imite GitHub Pages en local (aucun en-tete special) pour essayer un dossier publie. python serveur_pages.py <dossier> <port>"""
import functools, http.server, sys

class S(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "application/javascript; charset=utf-8", ".wasm": "application/wasm", ".webmanifest": "application/manifest+json", ".json": "application/json; charset=utf-8"}
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass

http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), functools.partial(S, directory=sys.argv[1])).serve_forever()