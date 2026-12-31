# VegMe

A small Python prototype for finding vegetarian menu choices by Jacksonville ZIP code. It uses only the Python standard library.

## Run

From this folder, run `python app.py` (or `py app.py` on Windows), then open <http://127.0.0.1:8000>. Try ZIP codes `32204`, `32202`, and `32207`.

The catalog contains both **fictional demo data** and a small batch of real restaurant menu candidates. ZIP matching is exact; it does not calculate travel distance. No ordering or payments are implemented. Try `32246` for source-backed restaurant-labelled items, or `32256` for items that still need vegetarian verification.

## Architecture and next steps

- Browser UI: ZIP search, restaurant cards, expandable vegetarian menu items.
- Python server: validates ZIP codes and exposes `GET /api/restaurants?zip=32204`.
- Catalog: JSON data today; a database and a licensed restaurant/menu data provider can replace it later.
- Future ordering: add authenticated accounts, cart and checkout, and restaurant fulfillment through an authorized ordering partner. Menu prices, availability, dietary labels, and payment details need a trusted live source before purchases are enabled.

## Pilot catalog workflow

1. Select a small Jacksonville set of restaurants. Record each location once, with a stable `id` and its actual ZIP code.
2. Obtain each menu from an authorized source, preferably the restaurant's own published menu or a partner feed. Add items to `restaurants.json` using the existing structure.
3. For every item, record `evidence.status`, `source_url`, and `checked_at`. Use `confirmed` only when the source explicitly supports the vegetarian classification. Use `needs_verification` when ingredients or preparation are unclear. Keep possible substitutions out of the confirmed list for now.
4. Run `python validate_catalog.py` before publishing changes. The app also validates the catalog at startup and rejects malformed records.
5. Recheck real menu items periodically and update the date. Remove items that can no longer be verified.

Existing fictional entries have `demo` status. For a real item, use evidence such as `{"status": "confirmed", "source_url": "https://restaurant.example/menu", "checked_at": "2026-12-30"}`. A source URL and check date are required for real items. The `vegan` flag is for filtering later; it does not by itself establish dietary certainty.

## First real restaurant batch

The five requested restaurants were reviewed on 2026-12-30. True Food Kitchen and Talkin' Tacos have items explicitly marked vegetarian or vegan by the restaurant. Panera, McDonald's, and Maggiano's have candidate items labeled `needs_verification` because menu details do not establish a reliable vegetarian classification for the selected item. McDonald's U.S. fries were deliberately excluded: its [fries FAQ](https://www.mcdonalds.com/us/en-us/faq/do-you-add-any-type-of-flavor-when-preparing-your-fries.html) says the supplier's oil blend contains beef flavoring. Each catalog item links to its source. Menu availability and recipes may change.

### Menu coverage

The first True Food Kitchen entry contained only four highlights from its location page. The catalog now covers explicitly marked items across starters, bowls, pizzas, salads, sides, entrées, and desserts on the [menu PDF linked from its Jacksonville page](https://www.truefoodkitchen.com/wp-content/uploads/2026/07/Combo-6-Summer.pdf). Beverages, catering, and weekend brunch are outside this pilot review. The PDF is dated summer 2026, so check the live ordering menu for current availability. Seasonal dishes found on the [fall/winter menu](https://www.truefoodkitchen.com/whats-new/fall-winter-menu-2026/) and the [limited-time Archives page](https://www.truefoodkitchen.com/whats-new/the-archives/) are visible as `needs_verification` until Jacksonville availability is checked. The seasonal soup also needs ingredient verification. The catalog is curated, not a live menu mirror.

For each future restaurant review, inspect the complete location menu by section, record every explicitly vegetarian or vegan food item, record uncertain candidates separately, and note the sections reviewed. Do not stop after a fixed number of popular items. Revisit seasonal and location-specific menus as they change.

### Coverage review

`menu_reviews.json` records the sections examined and a checklist of reviewed items for each real restaurant. `python validate_catalog.py` now checks both catalog structure and that reviewed items still appear in the catalog. This catches accidental omissions during later edits; it cannot prove that a changing external menu has been reviewed completely.

The [Talkin' Tacos vegetarian page](https://talkintacos.net/food/vegetarian-food) explicitly identifies six items. Additional likely candidates from its [Town Center menu](https://talkintacos.net/menu/town-center) are labeled `needs_verification`, including fries whose cooking method is unknown. Maggiano's [Jacksonville dinner menu](https://www.maggianos.com/menus/10367-midtown-pkwy) lists several plausible meatless dishes but does not give enough ingredient detail to confirm them; all remain `needs_verification`. Panera's national [vegetarian category](https://www.panerabread.com/en-us/menu/categories/vegetarian.html) contains more than one option, but ingredient details such as possible animal-derived cheese enzymes and local availability still need checking. McDonald's [breakfast FAQ](https://www.mcdonalds.com/us/en-us/faq/do-you-have-vegetarian-breakfast-options.html) mentions oatmeal as meatless, while its U.S. menu does not designate items vegetarian.

## One screening rule for all restaurants

`screening.py` applies the same first pass to every real item in the catalog. Explicit animal ingredients such as meat, seafood, animal stock, lard, tallow, gelatin, or animal-derived rennet trigger exclusion. Plant-based names and negated phrases (such as “without chicken”) stay in review. The screen **never confirms** a dish as vegetarian from its name alone. Eggs and dairy are permitted for this default vegetarian profile; cheese enzymes and unspecified broths remain review questions.

For a new restaurant, first capture **every food item in each reviewed menu section** as JSON objects with `name`, `description`, and `ingredients` when available. Run `python screen_menu.py captured_menu.json` to get an `exclude` or `review` first pass for every item. A review item then needs a source-backed ingredient decision before it becomes `confirmed`; unresolved items become `needs_verification`. This command prints a report and does not edit the catalog. The menu capture is still manual in this pilot, so `menu_reviews.json` must state which sections were examined. A licensed structured menu feed could replace manual capture later.

The full review record stays in `restaurants.json`: excluded items have `evidence.status: "excluded"` and a required reason and source. The app filters them out of user search results. `python validate_catalog.py` checks the same rule across all five real restaurants and reports shown and excluded counts. Run `python -m unittest test_screening.py` for behavior checks.

Panera's sandwiches, salads, bowls, soups, breakfast, and bakery foods from its national vegetarian category are now represented as review candidates, including the parfait, Caprese focaccia, Harvest Medley Salad, autumn squash soup, mac and cheese, and soufflé. The category's [own definition](https://catering.panerabread.com/menu/category/14150) permits animal-derived rennet, so these entries are not automatically confirmed under VegMe's stricter rule. Local availability must still be checked.

## Full menu intake scope

The agreed intake includes starters, appetizers, mains, sides, breakfast, kids' food, and desserts. Drinks are excluded. For every captured food item, keep a catalog record with one of `confirmed`, `needs_verification`, or `excluded`; excluded items retain the source and reason but do not appear in search results. `menu_reviews.json` records the sections examined and a `complete` flag. The app displays partial coverage so a short catalog is not mistaken for a complete menu.

The [Talkin' Tacos Town Center menu](https://talkintacos.net/menu/town-center) food sections have been captured end to end, including App Trio and Street Corn Nachos as items needing verification. True Food Kitchen's [Jacksonville-linked PDF](https://www.truefoodkitchen.com/wp-content/uploads/2026/07/Combo-6-Summer.pdf) now includes brunch and kids' food, but the PDF is seasonal and may lag the live ordering menu. Panera uses its national vegetarian category, which needs a Jacksonville availability check. McDonald's national menu and Maggiano's Jacksonville dinner menu have partial coverage; Maggiano's lunch and dessert sections still need a readable location-specific source. No restaurant is described as fully current merely because a past menu was captured.
