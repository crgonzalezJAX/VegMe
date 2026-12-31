"""Validation for the pilot catalog, independent of its data source."""

from datetime import date
from urllib.parse import urlparse
import re


STATUSES = {"demo", "confirmed", "needs_verification", "excluded"}


def validate_catalog(places):
    errors = []
    ids = set()
    if not isinstance(places, list):
        return ["Catalog must be a list of restaurants."]
    for index, place in enumerate(places):
        label = f"restaurant {index + 1}"
        if not isinstance(place, dict):
            errors.append(f"{label}: must be an object")
            continue
        for key in ("id", "name", "kind", "neighborhood"):
            if not isinstance(place.get(key), str) or not place[key].strip():
                errors.append(f"{label}: {key} is required")
        place_id = place.get("id")
        if place_id in ids:
            errors.append(f"{label}: duplicate id {place_id}")
        ids.add(place_id)
        if not re.fullmatch(r"\d{5}", str(place.get("zip_code", ""))):
            errors.append(f"{label}: zip_code must have five digits")
        menu = place.get("menu")
        if not isinstance(menu, list) or not menu:
            errors.append(f"{label}: menu must contain at least one item")
            continue
        item_names = [item["name"] for item in menu if isinstance(item, dict) and isinstance(item.get("name"), str)]
        if len(item_names) != len(set(item_names)):
            errors.append(f"{label}: duplicate menu item name")
        for item_index, item in enumerate(menu):
            item_label = f"{label}, item {item_index + 1}"
            if not isinstance(item, dict):
                errors.append(f"{item_label}: must be an object")
                continue
            for key in ("name", "description"):
                if not isinstance(item.get(key), str) or not item[key].strip():
                    errors.append(f"{item_label}: {key} is required")
            if not isinstance(item.get("vegan"), bool):
                errors.append(f"{item_label}: vegan must be true or false")
            evidence = item.get("evidence")
            if not isinstance(evidence, dict) or evidence.get("status") not in STATUSES:
                errors.append(f"{item_label}: evidence.status is invalid")
                continue
            if evidence["status"] == "demo":
                continue
            if evidence["status"] == "excluded" and not evidence.get("reason"):
                errors.append(f"{item_label}: excluded items need a reason")
            source = evidence.get("source_url")
            if not isinstance(source, str) or urlparse(source).scheme not in ("http", "https") or not urlparse(source).netloc:
                errors.append(f"{item_label}: a source URL is required")
            try:
                checked = date.fromisoformat(evidence.get("checked_at", ""))
                if checked > date.today():
                    errors.append(f"{item_label}: checked_at cannot be in the future")
            except (TypeError, ValueError):
                errors.append(f"{item_label}: checked_at must be YYYY-MM-DD")
    return errors


def validate_review_coverage(places, reviews):
    """Check that reviewed menu items still exist in the catalog."""
    errors = []
    by_id = {place["id"]: place for place in places if isinstance(place, dict) and isinstance(place.get("id"), str)}
    for review in reviews:
        place_id = review["restaurant_id"]
        place = by_id.get(place_id)
        if place is None:
            errors.append(f"Review has no restaurant: {place_id}")
            continue
        if not isinstance(review.get("complete"), bool) or not review.get("sections"):
            errors.append(f"{place_id}: review coverage must state completeness and sections")
        names = {item["name"] for item in place["menu"] if isinstance(item, dict) and isinstance(item.get("name"), str)}
        for required in review["reviewed_items"]:
            if required not in names:
                errors.append(f"{place_id}: reviewed item missing: {required}")
        if review.get("complete") and names != set(review["reviewed_items"]):
            errors.append(f"{place_id}: complete review must list every captured item")
    return errors
