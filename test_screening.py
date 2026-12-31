"""Small behavioral checks for the shared screening rule."""

import unittest

from screening import first_pass
from app import find_restaurants


class ScreeningTests(unittest.TestCase):
    def test_explicit_animal_ingredient_is_excluded(self):
        self.assertEqual(first_pass({"name": "Vegetable soup", "ingredients": "chicken stock"})[0], "exclude")

    def test_plant_based_name_needs_review(self):
        self.assertEqual(first_pass({"name": "Plant-based chicken sandwich"})[0], "review")

    def test_unspecified_cheese_needs_review(self):
        self.assertEqual(first_pass({"name": "Grilled cheese"})[0], "review")

    def test_animal_rennet_is_excluded(self):
        self.assertEqual(first_pass({"name": "Cheese pizza", "ingredients": "animal rennet"})[0], "exclude")

    def test_alternative_meat_sauce_does_not_exclude(self):
        self.assertEqual(first_pass({"name": "Spaghetti with marinara", "description": "Marinara rather than meat sauce"})[0], "review")

    def test_search_hides_excluded_items(self):
        names = {item["name"] for place in find_restaurants("32256") for item in place["menu"]}
        self.assertIn("Greek Yogurt with Berries Parfait", names)
        self.assertNotIn("World Famous Fries", names)
        self.assertNotIn("Hash Browns", names)

    def test_talkin_tacos_candidates_survive_screen(self):
        place = next(p for p in find_restaurants("32246") if p["id"] == "talkin-tacos-town-center")
        names = {item["name"] for item in place["menu"]}
        self.assertTrue(place["review"]["complete"])
        self.assertIn("App Trio", names)
        self.assertIn("Street Corn Nachos", names)
        self.assertNotIn("Birria Tacos", names)


if __name__ == "__main__":
    unittest.main()
