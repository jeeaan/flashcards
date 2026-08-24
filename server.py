#!/usr/bin/env python3
"""Servidor simples para flashcards CSV."""

import os
import json
from http.server import HTTPServer, SimpleHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_DIR = os.path.join(BASE_DIR, "cards")


class FlashcardHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/csvs":
            self._send_json(self._list_csvs())
        elif self.path.startswith("/api/csv?file="):
            filename = self.path.split("=", 1)[1]
            self._send_csv(filename)
        else:
            super().do_GET()

    def translate_path(self, path):
        """Serve files from BASE_DIR (where index.html lives)."""
        path = path.split("?", 1)[0].split("#", 1)[0]
        import posixpath
        import urllib.parse
        path = posixpath.normpath(urllib.parse.unquote(path))
        words = path.split("/")[1:]  # drop leading /
        for word in words:
            if os.path.dirname(word) or word in (os.curdir, os.pardir):
                continue
        return os.path.join(BASE_DIR, *words) if words else BASE_DIR

    def _list_csvs(self):
        if not os.path.isdir(CSV_DIR):
            return []
        files = [f for f in os.listdir(CSV_DIR) if f.endswith(".csv")]
        files.sort()
        return files

    def _send_csv(self, filename):
        safe = os.path.basename(filename)
        path = os.path.join(CSV_DIR, safe)
        if not os.path.isfile(path):
            self._respond(404, {"error": "not found"})
            return
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
        cards = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            parts = line.split(";")
            if len(parts) >= 2:
                front = parts[0].strip().strip('"')
                back = parts[1].strip().strip('"')
                cards.append({"front": front, "back": back})
        self._respond(200, cards)

    def _respond(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, data):
        self._respond(200, data)


if __name__ == "__main__":
    os.makedirs(CSV_DIR, exist_ok=True)
    port = 8080
    print(f"Flashcards rodando em http://localhost:{port}")
    print(f"Lendo CSVs de: {CSV_DIR}")
    HTTPServer(("0.0.0.0", port), FlashcardHandler).serve_forever()
