"""Screen a complete captured menu: python screen_menu.py menu.json"""

import json
import sys
from pathlib import Path
from screening import first_pass


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python screen_menu.py menu.json")
    items = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not isinstance(items, list) or any(not isinstance(item, dict) or not isinstance(item.get("name"), str) for item in items):
        raise SystemExit("Input must be a JSON list of menu items with names.")
    report = []
    for item in items:
        decision, terms = first_pass(item)
        report.append({"name": item["name"], "first_pass": decision, "matched_terms": terms})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
