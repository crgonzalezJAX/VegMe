"""Shared first-pass screen for every restaurant menu.

This catches explicit animal ingredients. It never confirms an item as vegetarian:
ingredient review and a source-backed human decision are still required.
"""

import re


ANIMAL_TERMS = (
    "beef", "pork", "bacon", "ham", "chicken", "turkey", "duck", "lamb",
    "veal", "steak", "sausage", "meatball", "meatballs", "pepperoni", "salami", "prosciutto",
    "fish", "seafood", "salmon", "tuna", "anchovy", "anchovies", "shrimp",
    "prawn", "prawns", "crab", "lobster", "clam", "clams", "mussel",
    "mussels", "oyster", "oysters", "shellfish", "gelatin", "gelatine",
    "collagen", "lard", "tallow", "animal rennet", "animal-derived rennet",
    "animal-derived enzymes", "animal enzymes", "bone broth", "meat sauce", "meat stock",
    "chicken stock", "beef stock", "fish sauce", "oyster sauce",
)
EXCEPTION_PREFIX = re.compile(r"\b(?:plant-based|plant based|vegan|meatless|no|without|rather than|instead of)\s+(?:\w+\s+)?$")


def animal_terms(item):
    """Return matched terms; plant-based naming and negation need manual review."""
    text = " ".join(str(item.get(key, "")) for key in ("name", "description", "ingredients")).lower()
    found = []
    for term in ANIMAL_TERMS:
        for match in re.finditer(r"\b" + re.escape(term) + r"\b", text):
            before = text[max(0, match.start() - 28):match.start()]
            if EXCEPTION_PREFIX.search(before):
                continue
            found.append(term)
            break
    return sorted(set(found))


def first_pass(item):
    """Return exclude or review; never infer confirmed from a name alone."""
    matches = animal_terms(item)
    return ("exclude", matches) if matches else ("review", [])
