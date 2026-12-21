import unittest
from urllib.parse import urlparse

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
                    self.assertTrue(product.get("image_source"))
                    if product.get("image"):
                        self.assertTrue(product["image"].startswith("https://"))


    def test_product_images_use_manufacturer_hosts_and_lbfs_is_not_misrepresented(self):
        allowed_hosts = (
            "baumer.com", "endress.com", "ifm.com", "sick.com",
            "vega.com", "wika.co.jp", "hbm.com",
        )
        for catalogue_name, catalogue in (
            ("Baumer", BAUMER_PRODUCTS),
            ("competitor", COMPETITOR_PRODUCTS),
        ):
            for key, product in catalogue.items():
                with self.subTest(catalogue=catalogue_name, product=key):
                    image = product.get("image")
                    if image:
                        host = urlparse(image).hostname or ""
                        self.assertTrue(
                            any(host == domain or host.endswith("." + domain) for domain in allowed_hosts),
                            f"{key} image is not hosted by a recognised manufacturer: {host}",
                        )
        self.assertIsNone(BAUMER_PRODUCTS["LBFS-2"].get("image"))
        self.assertIn("placeholder", BAUMER_PRODUCTS["LBFS-2"]["image_source"].casefold())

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

    def test_every_baumer_family_has_at_least_one_competitor(self):
        for key, product in BAUMER_PRODUCTS.items():
            with self.subTest(product=key):
                self.assertTrue(product.get("competitors"), f"{key} has no competitor mapping")

    def test_tcr6_and_pf75_family_entries_are_mapped(self):
        expected = {
            "TCR6": "Endress+Hauser iTHERM TM131",
            "PF75H": "Endress+Hauser Promag H 500",
            "PF75S": "Endress+Hauser Promag W 300",
        }
        for key, competitor in expected.items():
            with self.subTest(product=key):
                self.assertIn(key, BAUMER_PRODUCTS)
                self.assertIn(competitor, BAUMER_PRODUCTS[key]["competitors"])

    def test_level_and_conductivity_mappings_preserve_measurement_principles(self):
        self.assertIn("potentiometric", BAUMER_PRODUCTS["PLP70S"]["specs"]["Measuring principle"].casefold())
        for key in ("PLP70", "PLP70S"):
            self.assertIn("Endress+Hauser Liquicap FMI21", BAUMER_PRODUCTS[key]["competitors"])
            self.assertIn("VEGA VEGACAL 63", BAUMER_PRODUCTS[key]["competitors"])
        self.assertIn("inductive", BAUMER_PRODUCTS["PAC50S"]["specs"]["Measuring principle"].casefold())
        self.assertIn("Endress+Hauser Indumax CLS54D", BAUMER_PRODUCTS["PAC50S"]["competitors"])
        self.assertIn("Endress+Hauser Memosens CLS82E", BAUMER_PRODUCTS["PAC50S"]["competitors"])
        self.assertIn("not a like-for-like", COMPETITOR_PRODUCTS["VEGA VEGACAL 63"]["comparison_note"].casefold())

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
        self.assertEqual(find_baumer_product("DLM20")["key"], "DLM20")
        self.assertEqual(find_baumer_product("PP56H")["key"], "PP56H")
        self.assertEqual(find_baumer_product("PBMN")["key"], "PBMN")
        self.assertEqual(find_baumer_product("PF20S")["key"], "PF20S")
        self.assertEqual(find_baumer_product("PAC50S")["key"], "PAC50S")

    def test_baumer_catalogue_contains_families_not_order_codes(self):
        forbidden = ["LBFS-2.01112.0", "PF20S-11.010.T447.23.0.0000.0", "DLM20-BU.101.CP3.M4", "PBMN-24B19RA21448202000", "PP56H-2.BB81R.D214.812021.0010", "PAD20H-B01.33A030.213.0030", "PAD20S-B01.33G070.301.0000"]
        for key in forbidden:
            with self.subTest(key=key):
                self.assertNotIn(key, BAUMER_PRODUCTS)

    def test_lbfs2_wetted_materials_and_connection_specific_limits_are_recorded(self):
        lbfs = BAUMER_PRODUCTS["LBFS-2"]
        self.assertIn("PEEK Natura", lbfs["specs"]["Wetted materials"])
        self.assertIn("AISI 316L", lbfs["specs"]["Wetted materials"])
        self.assertIn("Ra ≤ 0.8 µm", lbfs["specs"]["Wetted surface finish"])
        self.assertEqual("−40 to +150 °C (family maximum)", lbfs["specs"]["Process temperature"])
        self.assertIn("Connection-specific continuous process limits", lbfs["specs"])
        html = generate_html(find_baumer_product("LBFS-2"), find_competitor_product("ifm LMC502"))
        self.assertIn("PEEK Natura", html)
        self.assertIn("FKM", html)
        self.assertIn("Baumer LBFS-2 Next Generation datasheet", html)

    def test_full_spec_tables_have_no_blank_comparison_placeholders(self):
        html = generate_html(find_baumer_product("LBFS-2"), find_competitor_product("VEGAPOINT 21"))
        self.assertIn("Side-by-side technical comparison", html)
        self.assertNotIn("<td>—</td>", html)
        self.assertIn("↗ source", html)

    def test_ifm_si5000_flow_velocity_ranges_are_present(self):
        si = COMPETITOR_PRODUCTS["IFM SI5000"]["specs"]
        self.assertIn("3–300 cm/s", si["Liquid setting range"])
        self.assertIn("200–3000 cm/s", si["Gas setting range"])
        self.assertIn("3–100 cm/s", si["Liquid greatest sensitivity"])
        self.assertIn("200–800 cm/s", si["Gas greatest sensitivity"])

    def test_si5000_comparison_shows_manufacturer_source_links(self):
        baumer = find_baumer_product("PF20")
        ifm = find_competitor_product("IFM SI5000")
        html = generate_html(baumer, ifm)
        self.assertIn('href="https://www.ifm.com/gb/en/product/SI5000"', html)
        self.assertIn('class="spec-source"', html)
        self.assertIn("3–300 cm/s", html)
        self.assertIn("200–3000 cm/s", html)

    def test_flow_velocity_labels_align_for_si5000_comparison(self):
        from battlecard import _comparison_specs
        baumer = find_baumer_product("PF20")
        ifm = find_competitor_product("IFM SI5000")
        self.assertIn("Flow velocity range (liquids)", _comparison_specs(baumer))
        self.assertIn("Flow velocity range (liquids)", _comparison_specs(ifm))
        html = generate_html(baumer, ifm)
        self.assertIn("Flow velocity range (liquids)", html)
        self.assertIn("10–400 cm/s", html)
        self.assertIn("3–300 cm/s", html)

    def test_ambiguous_partial_baumer_lookup_is_rejected(self):
        self.assertIsNone(find_baumer_product("LBF"))

    def test_competitor_lookup(self):
        self.assertEqual(find_competitor_product("VEGAPOINT 21")["name"], "VEGA VEGAPOINT 21")


    def test_comparison_normalises_equivalent_specification_labels(self):
        from battlecard import _comparison_specs
        baumer = {"family": "Temperature", "specs": {"Process temperature": "−50 to +125 °C"}}
        competitor = {"family": "Temperature", "specs": {"Temperature range": "−30 to +250 °C"}}
        self.assertIn("Process temperature", _comparison_specs(baumer))
        self.assertIn("Process temperature", _comparison_specs(competitor))

    def test_generated_battlecard_shows_all_manufacturer_sources(self):
        baumer = find_baumer_product("PP56H")
        competitor = find_competitor_product("VEGABAR 38")
        html = generate_html(baumer, competitor)
        self.assertIn("Baumer PP56H family datasheet", html)
        self.assertIn("Baumer_PP56H_EN_20241108_DS.pdf", html)

    def test_generated_battlecard_shows_sources_and_unknown_values(self):
        baumer = find_baumer_product("LBFS-2")
        competitor = find_competitor_product("VEGAPOINT 21")
        html = generate_html(baumer, competitor)
        self.assertIn(baumer["source_url"], html)
        self.assertIn(competitor["source_url"], html)
        self.assertIn("Side-by-side technical comparison", html)
        self.assertIn("Wetted materials", html)
        self.assertIn("PEEK Natura", html)
        self.assertIn("↗ source", html)
        self.assertIn("Evidence:", html)
        self.assertIn("COVA Conversation Starter", html)
        self.assertIn("comparison-note", html)


if __name__ == "__main__":
    unittest.main()
