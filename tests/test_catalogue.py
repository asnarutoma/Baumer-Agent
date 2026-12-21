import unittest

from battlecard import find_baumer_product, find_competitor_product, generate_html
from products import BAUMER_PRODUCTS, COMPETITOR_PRODUCTS


class CatalogueTests(unittest.TestCase):
    def test_baumer_records_have_required_fields_and_sources(self):
        required = {"name", "family", "part", "points", "specs", "source_url", "evidence_status"}
        self.assertGreaterEqual(len(BAUMER_PRODUCTS), 10)
        for key, product in BAUMER_PRODUCTS.items():
            with self.subTest(product=key):
                self.assertTrue(required.issubset(product))
                self.assertTrue(product["source_url"].startswith("https://"))
                self.assertIsInstance(product["specs"], dict)
                self.assertIsInstance(product["points"], list)

    def test_all_catalogue_entries_have_attributed_product_images(self):
        for catalogue_name, catalogue in (
            ("Baumer", BAUMER_PRODUCTS),
            ("competitor", COMPETITOR_PRODUCTS),
        ):
            for key, product in catalogue.items():
                with self.subTest(catalogue=catalogue_name, product=key):
                    self.assertTrue(product.get("image", "").startswith("https://"))
                    self.assertTrue(product.get("image_source"))

    def test_every_baumer_product_has_a_cova_starter(self):
        for key, product in BAUMER_PRODUCTS.items():
            with self.subTest(product=key):
                self.assertTrue(product.get("cova_starter"))
                self.assertTrue(product["cova_starter"].endswith("?"))

    def test_competitor_mappings_resolve(self):
        for key, product in BAUMER_PRODUCTS.items():
            with self.subTest(product=key):
                for competitor in product.get("competitors", []):
                    self.assertIn(competitor, COMPETITOR_PRODUCTS)

    def test_competitor_records_have_sources_and_comparison_notes(self):
        self.assertGreaterEqual(len(COMPETITOR_PRODUCTS), 12)
        required = {"name", "manufacturer", "family", "points", "specs", "source_url", "evidence_status", "comparison_note"}
        for key, product in COMPETITOR_PRODUCTS.items():
            with self.subTest(competitor=key):
                self.assertTrue(required.issubset(product))
                self.assertTrue(product["source_url"].startswith("https://"))
                self.assertTrue(product["comparison_note"])

    def test_exact_baumer_lookup(self):
        self.assertEqual(find_baumer_product("LBFS-2")["key"], "LBFS-2")
        self.assertEqual(find_baumer_product("DLM20-BU.101.CP3.M4")["key"], "DLM20-BU.101.CP3.M4")

    def test_ambiguous_partial_baumer_lookup_is_rejected(self):
        self.assertIsNone(find_baumer_product("LBF"))

    def test_competitor_lookup(self):
        self.assertEqual(find_competitor_product("VEGAPOINT 21")["name"], "VEGA VEGAPOINT 21")


    def test_comparison_normalises_equivalent_specification_labels(self):
        from battlecard import _comparison_specs
        baumer = {"family": "Temperature", "specs": {"Process temperature": "−50 to +125 °C"}}
        competitor = {"family": "Temperature", "specs": {"Temperature range": "−30 to +250 °C"}}
        self.assertIn("Process / medium temperature", _comparison_specs(baumer))
        self.assertIn("Process / medium temperature", _comparison_specs(competitor))

    def test_generated_battlecard_shows_sources_and_unknown_values(self):
        baumer = find_baumer_product("LBFS-2")
        competitor = find_competitor_product("VEGAPOINT 21")
        html = generate_html(baumer, competitor)
        self.assertIn(baumer["source_url"], html)
        self.assertIn(competitor["source_url"], html)
        self.assertIn("Additional manufacturer specifications", html)
        self.assertIn("Evidence check", html)
        self.assertIn("COVA Conversation Starter", html)
        self.assertIn("comparison-note", html)


if __name__ == "__main__":
    unittest.main()
