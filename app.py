"""VegMe demo: a small Jacksonville vegetarian restaurant finder."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import json
import re
from catalog import validate_catalog


ROOT = Path(__file__).resolve().parent
CATALOG = json.loads((ROOT / "restaurants.json").read_text(encoding="utf-8"))
REVIEWS = {entry["restaurant_id"]: entry for entry in json.loads((ROOT / "menu_reviews.json").read_text(encoding="utf-8"))}
CATALOG_ERRORS = validate_catalog(CATALOG)
if CATALOG_ERRORS:
    raise ValueError("Invalid restaurant catalog:\n" + "\n".join(CATALOG_ERRORS))


def find_restaurants(zip_code: str):
    if not re.fullmatch(r"\d{5}", zip_code):
        raise ValueError("Enter a 5-digit ZIP code.")
    return [
        {**place,
         "menu": [item for item in place["menu"] if item["evidence"]["status"] != "excluded"],
         "review": {"complete": REVIEWS[place["id"]].get("complete", False), "scope": REVIEWS[place["id"]].get("scope", "")} if place["id"] in REVIEWS else None}
        for place in CATALOG if place["zip_code"] == zip_code
    ]


class VegMeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlparse(self.path)
        if request.path == "/api/restaurants":
            zip_code = parse_qs(request.query).get("zip", [""])[0]
            try:
                places = find_restaurants(zip_code)
            except ValueError as error:
                return self.respond(400, {"error": str(error)})
            return self.respond(200, {"restaurants": places})

        filename = "index.html" if request.path == "/" else request.path.lstrip("/")
        if filename not in {"index.html", "style.css", "app.js"}:
            return self.respond(404, {"error": "Not found"})
        content_type = {"index.html": "text/html", "style.css": "text/css", "app.js": "text/javascript"}[filename]
        content = (ROOT / filename).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def respond(self, status, data):
        content = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), VegMeHandler)
    print("VegMe running at http://127.0.0.1:8000")
    server.serve_forever()
