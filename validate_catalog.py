"""Run before publishing catalog changes: python validate_catalog.py"""

import json
from pathlib import Path
from catalog import validate_catalog, validate_review_coverage
from screening import first_pass


catalog = json.loads((Path(__file__).parent / "restaurants.json").read_text(encoding="utf-8"))
errors = validate_catalog(catalog)
reviews = json.loads((Path(__file__).parent / "menu_reviews.json").read_text(encoding="utf-8"))
if not errors:
    errors.extend(validate_review_coverage(catalog, reviews))
for place in catalog:
    for item in place["menu"]:
        if item["evidence"]["status"] == "demo":
            continue
        decision, terms = first_pass(item)
        if decision == "exclude" and item["evidence"]["status"] != "excluded":
            errors.append(f"{place['id']}: {item['name']} contains animal terms ({', '.join(terms)}); review or exclude it")
if errors:
    for error in errors:
        print(error)
    raise SystemExit(1)
shown = sum(item["evidence"]["status"] != "excluded" for place in catalog for item in place["menu"])
excluded = sum(item["evidence"]["status"] == "excluded" for place in catalog for item in place["menu"])
print(f"Catalog valid: {len(catalog)} restaurants, {shown} shown items, {excluded} excluded items")
