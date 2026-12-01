"""Serve o build do OpenSlide localmente, incluindo os atalhos por ato."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

DIST = Path(__file__).resolve().parents[1] / "dist"


class SlideHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        route = urlsplit(self.path).path
        if route.startswith(("/s/", "/themes/")):
            self.path = "/index.html"
        elif route in {"/__comments", "/__design"}:
            self.path = f"/openslide-readonly/{route[3:]}.json"
        return super().send_head()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=4173, type=int)
    args = parser.parse_args()
    if not (DIST / "index.html").is_file():
        parser.error("Abra o ZIP final ou rode npm ci e npm run build em presentation.")
    handler = partial(SlideHandler, directory=str(DIST))
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        print(f"http://127.0.0.1:{args.port}/s/telco-churn", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
