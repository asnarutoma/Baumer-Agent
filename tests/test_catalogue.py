import unittest
from html import escape
from urllib.parse import urlparse

from battlecard import (
    COVA_STARTERS, _application_fit_html, _canonical_spec_label, _compact_value,
    _comparison_specs, _spec_source_link, find_baumer_product,
    find_competitor_product, generate_html, get_comparison_relationship,
    relationship_classification,
)
from products import BAUMER_PRODUCTS, COMPETITOR_PRODUCTS, COMPARISON_RELATIONSHIPS, COMPETITOR_BAUMER_DEFAULTS, BAUMER_PRIMARY_MATCHES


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


    def test_every_catalogue_product_has_a_direct_product_image(self):
        for catalogue_name, catalogue in (
            ("Baumer", BAUMER_PRODUCTS),
            ("competitor", COMPETITOR_PRODUCTS),
        ):
            for key, product in catalogue.items():
                with self.subTest(catalogue=catalogue_name, product=key):
                    image = product.get("image", "")
                    self.assertTrue(image.startswith("https://"), f"{key} has no image URL")
                    self.assertFalse(image.lower().split("?")[0].endswith(".pdf"), f"{key} points to a PDF, not an image")
                    self.assertTrue(product.get("image_source"), f"{key} has no image attribution")
        self.assertIn("exact lbfs-2 article variant not independently verified", BAUMER_PRODUCTS["LBFS-2"]["image_source"].casefold())

    def test_every_baumer_product_has_a_cova_starter(self):
        for key, product in BAUMER_PRODUCTS.items():
            with self.subTest(product=key):
                self.assertTrue(product.get("cova_starter"))
                self.assertTrue(product["cova_starter"].endswith("?"))
                self.assertIn(key, product["cova_starter"], f"{key} COVA starter must name the selected Baumer product")

    def test_cova_starters_are_unique_across_baumer_products(self):
        starters = [product["cova_starter"].strip() for product in BAUMER_PRODUCTS.values()]
        self.assertEqual(len(starters), len(set(starters)), "Each Baumer product must have its own COVA starter")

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

    def test_december_2026_competitor_expansion_adds_twenty_families(self):
        expected = {
            "ifm PI2799", "WIKA UPT-21",
            "Yokogawa EJA530E", "VEGA VEGABAR 82", "Siemens SITRANS P320/P420",
            "ifm SA5000", "KROHNE OPTIFLUX 1050", "KROHNE OPTIFLUX 4300",
            "Siemens SITRANS FMS500", "ABB ProcessMaster FEP300",
            "Yokogawa ADMAG AXG", "Endress+Hauser Promag W 400",
            "WIKA TR10-B", "Siemens SITRANS TS500", "ifm TA2502",
            "Endress+Hauser Liquiphant FTL51B", "VEGA VEGASWING 63",
            "Endress+Hauser Micropilot FMR20B", "Yokogawa ISC40", "Endress+Hauser Cerabar PMP43",
        }
        self.assertEqual(len(expected), 20)
        self.assertTrue(expected.issubset(COMPETITOR_PRODUCTS))
        for key in expected:
            self.assertTrue(COMPETITOR_PRODUCTS[key]["image"].startswith("https://"))
            self.assertTrue(COMPETITOR_PRODUCTS[key]["image_source"])
            self.assertTrue(COMPETITOR_PRODUCTS[key]["source_url"].startswith("https://"))
            self.assertTrue(COMPETITOR_PRODUCTS[key]["comparison_note"])

    def test_expanded_mappings_preserve_important_application_differences(self):
        self.assertTrue(BAUMER_PRODUCTS["PFMN"]["competitors"])
        self.assertEqual("Endress+Hauser Cerabar PMP43", BAUMER_PRODUCTS["PFMN"]["competitors"][0])
        self.assertEqual("IFM SI5000", BAUMER_PRODUCTS["PF20S"]["competitors"][0])
        self.assertNotIn("Endress+Hauser Cerabar PMP23", BAUMER_PRODUCTS["PFMN"]["competitors"])
        self.assertIn("Endress+Hauser Cerabar PMP43", COMPETITOR_PRODUCTS)
        self.assertIn("Baumer CTX", COMPETITOR_PRODUCTS["Endress+Hauser Cerabar PMP23"]["comparison_note"])
        self.assertIn("ifm PI2799", BAUMER_PRODUCTS["PFMN"]["competitors"])
        self.assertIn("Endress+Hauser Cerabar PMP43", BAUMER_PRODUCTS["PFMN"]["competitors"])
        self.assertEqual("Endress+Hauser Cerabar PMP43", BAUMER_PRODUCTS["PFMN"]["competitors"][0])
        self.assertIn("ifm SA5000", BAUMER_PRODUCTS["PF20S"]["competitors"])
        self.assertIn("KROHNE OPTIFLUX 4300", BAUMER_PRODUCTS["PF75S"]["competitors"])
        self.assertIn("Yokogawa ISC40", BAUMER_PRODUCTS["PAC50S"]["competitors"])
        self.assertIn("touch display", COMPETITOR_PRODUCTS["Endress+Hauser Cerabar PMP43"]["comparison_note"].casefold())
        self.assertIn("not a touchscreen", COMPETITOR_PRODUCTS["ifm PI2799"]["comparison_note"].casefold())
        self.assertIn("separate", COMPETITOR_PRODUCTS["Yokogawa ISC40"]["comparison_note"].casefold())

    def test_level_sensor_mappings_are_application_specific(self):
        self.assertEqual("E+H Liquiphant FTL31", BAUMER_PRODUCTS["LBFS-2"]["competitors"][0])
        self.assertEqual("ifm LMH610", BAUMER_PRODUCTS["LFFS"]["competitors"][0])
        self.assertNotEqual(
            BAUMER_PRODUCTS["LBFS-2"]["competitors"][0],
            BAUMER_PRODUCTS["LFFS"]["competitors"][0],
        )
        for key in ("PLP70", "PLP70S"):
            self.assertNotIn("SICK LFP Inox", BAUMER_PRODUCTS[key]["competitors"])
        self.assertIn("SICK LFP Inox", BAUMER_PRODUCTS["RR30"]["competitors"])
        self.assertIn("free-space radar", BAUMER_PRODUCTS["RR30"]["points"][2].casefold())
        self.assertIn("guided-wave radar", COMPETITOR_PRODUCTS["SICK LFP Inox"]["comparison_note"].casefold())
        self.assertIn("VEGA VEGAPOINT 24", COMPETITOR_PRODUCTS)
        self.assertIn("capacitive", COMPETITOR_PRODUCTS["ifm LMC502"]["specs"]["Measuring principle"].casefold())
        self.assertIn("capacitive", COMPETITOR_PRODUCTS["ifm LMH610"]["specs"]["Measuring principle"].casefold())
        self.assertIn("not impedance spectroscopy", COMPETITOR_PRODUCTS["ifm LMH610"]["comparison_note"].casefold())

    def test_spec_sources_are_valid_and_match_a_recorded_specification(self):
        for catalogue_name, catalogue in (
            ("Baumer", BAUMER_PRODUCTS),
            ("competitor", COMPETITOR_PRODUCTS),
        ):
            for key, product in catalogue.items():
                sources = product.get("spec_sources", {})
                self.assertIsInstance(sources, dict, f"{catalogue_name} {key}: spec_sources must be a dict")
                for label, url in sources.items():
                    with self.subTest(catalogue=catalogue_name, product=key, label=label):
                        self.assertTrue(url.startswith("https://"))
                        self.assertTrue(
                            any(
                                _canonical_spec_label(product, label) == _canonical_spec_label(product, spec_label)
                                for spec_label in product.get("specs", {})
                            ),
                            f"{label} has a source but no matching specification on {key}",
                        )

    def test_product_level_and_field_level_sources_are_distinguished(self):
        product = {
            "family": "Pressure",
            "source_url": "https://manufacturer.example/product",
            "specs": {"Process pressure": "0–10 bar"},
            "spec_sources": {"Process pressure": "https://manufacturer.example/datasheet"},
        }
        self.assertIn("↗ field source", _spec_source_link(product, "Process pressure"))
        product["spec_sources"] = {}
        self.assertIn("↗ product source", _spec_source_link(product, "Process pressure"))

    def test_temperature_family_range_labels_are_consolidated_without_merging_ambient_temperature(self):
        from battlecard import _comparison_specs
        product = {
            "family": "Temperature",
            "specs": {
                "Process temperature": "−20 to +120 °C",
                "Temperature range": "−10 to +60 °C",
                "Ambient temperature": "−20 to +60 °C",
            },
        }
        specs = _comparison_specs(product)
        self.assertIn("Process temperature", specs)
        self.assertNotIn("Temperature range", specs)
        self.assertIn("−20 to +120 °C", specs["Process temperature"])
        self.assertIn("−10 to +60 °C", specs["Process temperature"])
        self.assertIn("Ambient temperature", specs)

        pressure = {"family": "Pressure", "specs": {"Pressure rating": "16 bar"}}
        self.assertIn("Pressure rating", _comparison_specs(pressure))
        self.assertNotIn("Process pressure", _comparison_specs(pressure))

        deviation = {"family": "Pressure", "specs": {"Deviation": "±0.5%"}}
        self.assertIn("Deviation", _comparison_specs(deviation))
        self.assertNotIn("Accuracy", _comparison_specs(deviation))

    def test_te2_and_tm311_temperature_titles_align(self):
        from battlecard import _comparison_specs
        te2 = _comparison_specs(BAUMER_PRODUCTS["TE2"])
        tm311 = _comparison_specs(COMPETITOR_PRODUCTS["Endress+Hauser iTHERM TM311"])
        self.assertIn("Process temperature", te2)
        self.assertIn("Process temperature", tm311)
        self.assertNotIn("Temperature range", tm311)
        self.assertIn("−50 to +125 °C", te2["Process temperature"])
        self.assertIn("−50 to +200 °C", tm311["Process temperature"])
        self.assertIn("Process temperature", generate_html(
            BAUMER_PRODUCTS["TE2"], COMPETITOR_PRODUCTS["Endress+Hauser iTHERM TM311"]
        ))

    def test_flow_velocity_and_volumetric_flow_ranges_remain_distinct(self):
        from battlecard import _comparison_specs
        product = {
            "family": "Flow",
            "specs": {
                "Measuring range": "0.015–650 l/min",
                "Flow measuring range": "10–400 cm/s",
            },
        }
        specs = _comparison_specs(product)
        self.assertIn("Flow rate range", specs)
        self.assertIn("Flow velocity range (liquids)", specs)
        self.assertNotEqual(specs["Flow rate range"], specs["Flow velocity range (liquids)"])

    def test_common_specification_synonyms_are_consolidated(self):
        from battlecard import _comparison_specs
        product = {
            "family": "Flow",
            "specs": {
                "Output": "4–20 mA",
                "Outputs": "PNP",
                "Output options": "IO-Link",
                "Communication": "IO-Link",
                "Communication interface": "IO-Link 1.1",
                "Supply voltage": "18–30 V DC",
                "Operating voltage": "24 V DC",
                "Protection": "IP67",
                "Ingress protection": "IP69K",
            },
        }
        specs = _comparison_specs(product)
        self.assertEqual(1, sum(1 for label in specs if label == "Output / signal"))
        self.assertEqual(1, sum(1 for label in specs if label == "Communication interface"))
        self.assertEqual(1, sum(1 for label in specs if label == "Supply voltage"))
        self.assertEqual(1, sum(1 for label in specs if label == "Ingress protection"))
        self.assertIn("IP67", specs["Ingress protection"])
        self.assertIn("IP69K", specs["Ingress protection"])

    def test_variant_specific_temperature_details_are_preserved(self):
        baumer = {
            "key": "TEST-A", "name": "Baumer test", "family": "Temperature",
            "specs": {"Process temperature": "−25 to +140 °C continuous; 140 to 150 °C for less than 1 hour"},
            "source_url": "https://manufacturer.example/a",
        }
        competitor = {
            "key": "TEST-B", "name": "Competitor test", "family": "Temperature",
            "specs": {"Process temperature": "−20 to +120 °C continuous; 120 to 130 °C for less than 1 hour"},
            "source_url": "https://manufacturer.example/b",
        }
        html = generate_html(baumer, competitor)
        self.assertIn("140 to 150 °C for less than 1 hour", html)
        self.assertIn("120 to 130 °C for less than 1 hour", html)
        self.assertEqual(
            "−25 to +140 °C continuous; 140 to 150 °C for less than 1 hour",
            _compact_value("Process temperature", "−25 to +140 °C continuous; 140 to 150 °C for less than 1 hour"),
        )

    def test_pair_relationships_are_explicit_and_unclassified_pairs_are_cautious(self):
        baumer = find_baumer_product("RR30")
        sick = find_competitor_product("SICK LFP Inox")
        self.assertIn("free-space FMCW", get_comparison_relationship(baumer, sick))
        unclassified = find_baumer_product("LBFI")
        candidate = find_competitor_product("ifm LMT104")
        lbf_lmt_note = get_comparison_relationship(unclassified, candidate).casefold()
        self.assertIn("frequency sweep", lbf_lmt_note)
        self.assertIn("capacitive", lbf_lmt_note)
        self.assertNotIn("not yet been classified", lbf_lmt_note)
        self.assertTrue(COMPARISON_RELATIONSHIPS)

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

    def test_configuration_dependent_specs_use_published_family_envelopes_where_available(self):
        pf75s = BAUMER_PRODUCTS["PF75S"]["specs"]
        self.assertIn("−20 to +100 °C", pf75s["Process temperature"])
        self.assertIn("PN16–PN40", pf75s["Process pressure"])
        self.assertEqual("DN3–DN400", pf75s["Nominal diameter"])
        self.assertNotEqual("Configuration-dependent", pf75s["Process temperature"])

        pbmh = BAUMER_PRODUCTS["PBMH"]["specs"]
        self.assertIn("±0.04–0.1 % FSR", pbmh["Standard error of measurement"])
        self.assertIn("±0.1–0.25 % FSR", pbmh["Maximum measuring error"])

        tcr6 = BAUMER_PRODUCTS["TCR6"]["specs"]
        self.assertIn("−50 to +400 °C", tcr6["Process temperature"])
        self.assertIn("+600 °C", tcr6["Process temperature"])
        self.assertIn("Ø4–10 mm", tcr6["Sensor tube diameters"])

    def test_full_spec_reference_displays_all_recorded_fields_for_selected_products(self):
        baumer = find_baumer_product("PF75H")
        competitor = find_competitor_product("Endress+Hauser Promag H 500")
        html = generate_html(baumer, competitor)
        for label, value in _comparison_specs(baumer).items():
            with self.subTest(label=label):
                self.assertIn(escape(label), html)
                for fragment in value.split(";"):
                    self.assertIn(escape(fragment.strip()), html)
        self.assertIn("Full recorded specification reference", html)

    def test_full_spec_tables_have_no_blank_comparison_placeholders(self):
        html = generate_html(find_baumer_product("LBFS-2"), find_competitor_product("VEGAPOINT 21"))
        self.assertIn("Side-by-side technical comparison", html)
        comparison_table = html.split("Side-by-side technical comparison", 1)[1].split("</section>", 1)[0]
        self.assertNotIn("<td>—</td>", comparison_table)
        self.assertIn("Full recorded specification reference", html)
        self.assertIn("<td>—</td>", html)
        self.assertIn("↗ field source", html)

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


    def test_temperature_range_alias_aligns_with_process_temperature(self):
        from battlecard import _comparison_specs
        baumer = {"family": "Temperature", "specs": {"Process temperature": "−50 to +125 °C"}}
        competitor = {"family": "Temperature", "specs": {"Temperature range": "−30 to +250 °C"}}
        self.assertIn("Process temperature", _comparison_specs(baumer))
        self.assertIn("Process temperature", _comparison_specs(competitor))
        self.assertNotIn("Temperature range", _comparison_specs(competitor))

    def test_generated_battlecard_shows_all_manufacturer_sources(self):
        baumer = find_baumer_product("PP56H")
        competitor = find_competitor_product("VEGABAR 38")
        html = generate_html(baumer, competitor)
        self.assertIn("Baumer PP56H family datasheet", html)
        self.assertIn("Baumer_PP56H_EN_20241108_DS.pdf", html)

    def test_every_baumer_family_has_three_distinct_cova_conversation_starters(self):
        self.assertEqual(set(BAUMER_PRODUCTS), set(COVA_STARTERS))
        expected_labels = ["Capability-led", "Problem-led", "Value-led"]
        for key, starters in COVA_STARTERS.items():
            with self.subTest(product=key):
                self.assertEqual(3, len(starters))
                self.assertEqual(expected_labels, [label for label, _ in starters])
                self.assertEqual(3, len({prompt for _, prompt in starters}))
                self.assertTrue(all(len(prompt.split()) >= 20 for _, prompt in starters))

    def test_cova_is_prominent_and_application_fit_is_expandable(self):
        baumer = find_baumer_product("PFT23")
        competitor = find_competitor_product("Siemens SITRANS FM100")
        html = generate_html(baumer, competitor)
        self.assertIn("COVA conversation starters", html)
        self.assertEqual(3, html.count('class="cova-card"'))
        self.assertIn("Capability-led", html)
        self.assertIn("Problem-led", html)
        self.assertIn("Value-led", html)
        self.assertIn("Application suitability &amp; configuration checks", html)
        self.assertLess(html.index("COVA conversation starters"), html.index("Full recorded specification reference"))

    def test_relationship_classification_is_conservative(self):
        self.assertEqual("Functional alternative", relationship_classification("Functional alternative — different principle."))
        self.assertEqual("Different measuring principle", relationship_classification("Different measuring principle — radar vs capacitive."))
        self.assertEqual("Unmapped option", relationship_classification("Unmapped catalogue option — exploratory comparison only."))
        self.assertEqual("Unclassified candidate", relationship_classification("Mapped candidate — the specific relationship has not yet been classified."))

    def test_application_fit_uses_recorded_product_data(self):
        product = find_baumer_product("LBFS-2")
        html = _application_fit_html(product)
        self.assertIn("CleverLevel frequency-sweep", html)
        self.assertIn("Connection-specific continuous process limits", html)
        self.assertIn("not an application approval", html)

    def test_generated_battlecard_shows_sources_and_unknown_values(self):
        baumer = find_baumer_product("LBFS-2")
        competitor = find_competitor_product("VEGAPOINT 21")
        html = generate_html(baumer, competitor)
        self.assertIn(baumer["source_url"], html)
        self.assertIn(competitor["source_url"], html)
        self.assertIn("Side-by-side technical comparison", html)
        self.assertIn("Wetted materials", html)
        self.assertIn("PEEK Natura", html)
        self.assertIn("↗ field source", html)
        self.assertIn("Evidence:", html)
        self.assertIn("COVA Conversation Starter", html)
        self.assertIn("comparison-note", html)


    def test_every_competitor_has_a_curated_reverse_baumer_default(self):
        self.assertEqual(set(COMPETITOR_PRODUCTS), set(COMPETITOR_BAUMER_DEFAULTS))
        for competitor, baumer in COMPETITOR_BAUMER_DEFAULTS.items():
            with self.subTest(competitor=competitor):
                self.assertIn(baumer, BAUMER_PRODUCTS)
                self.assertIn(competitor, BAUMER_PRODUCTS[baumer]["competitors"])
                self.assertIn((baumer, competitor), COMPARISON_RELATIONSHIPS)

    def test_pft23_is_a_distinct_baumer_family_with_glycol_competitor_matches(self):
        product = BAUMER_PRODUCTS["PFT23"]
        self.assertIn("Glycol Smart Adaptation", product["specs"])
        self.assertIn("ifm SA5000", product["competitors"])
        self.assertIn("IFM SI5000", product["competitors"])
        self.assertEqual("PF20", COMPETITOR_BAUMER_DEFAULTS["ifm SA5000"])
        self.assertEqual("PF20S", COMPETITOR_BAUMER_DEFAULTS["IFM SI5000"])
        self.assertEqual("PFT23", COMPETITOR_BAUMER_DEFAULTS["Siemens SITRANS FM100"])

    def test_pf75s_uses_official_baumer_product_image(self):
        product = BAUMER_PRODUCTS["PF75S"]
        self.assertIn("media.baumer.com", product["image"])
        self.assertIn("Official Baumer product image", product["image_source"])

    def test_lbfI_and_tcr6_use_official_baumer_product_images(self):
        for key in ("LBFI", "TCR6"):
            with self.subTest(product=key):
                self.assertIn("baumer.com", BAUMER_PRODUCTS[key]["image"])
                self.assertIn("Official Baumer", BAUMER_PRODUCTS[key]["image_source"])

    def test_flow_comparison_prioritises_flow_ranges_before_secondary_specs(self):
        baumer = {
            "key": "FLOW-A", "name": "Baumer flow", "family": "Flow",
            "specs": {
                "Measuring principle": "Thermal",
                "Measuring range": "0–100 l/min",
                "Flow measuring range": "0.1–10 m/s",
                "Process temperature": "−20 to +120 °C",
                "Process connection": "G 1/2",
            },
            "source_url": "https://manufacturer.example/baumer",
        }
        competitor = {
            "key": "FLOW-B", "name": "Competitor flow", "family": "Flow",
            "specs": {
                "Measuring principle": "Thermal",
                "Measuring range": "0–80 l/min",
                "Flow measuring range": "0.2–8 m/s",
                "Process temperature": "−10 to +100 °C",
                "Process connection": "G 1/2",
            },
            "source_url": "https://manufacturer.example/competitor",
        }
        html = generate_html(baumer, competitor)
        comparison = html.split("Side-by-side technical comparison", 1)[1].split("</table>", 1)[0]
        self.assertLess(comparison.index("Flow rate range"), comparison.index("Process temperature"))
        self.assertLess(comparison.index("Flow velocity range (liquids)"), comparison.index("Process temperature"))


    def test_pf75_family_specs_include_datasheet_operating_and_io_details(self):
        pf75h = BAUMER_PRODUCTS["PF75H"]
        self.assertIn("−1 to +16 bar", pf75h["specs"]["Process pressure"])
        self.assertIn("−20 to +150 °C", pf75h["specs"]["Process temperature"])
        self.assertIn("≤200 ms", pf75h["specs"]["Sampling interval"])
        self.assertIn("4–20 mA", pf75h["specs"]["Analogue output"])
        self.assertIn("documented configuration", pf75h["evidence_status"].casefold())
        self.assertIn("Process pressure", pf75h["spec_sources"])

        pf75s = BAUMER_PRODUCTS["PF75S"]
        self.assertIn("−20 to +100 °C", pf75s["specs"]["Process temperature"])
        self.assertIn("PN16–PN40", pf75s["specs"]["Process pressure"])
        self.assertIn("−20 to +150 °C", pf75s["specs"]["Process temperature"])
        self.assertIn("≤200 ms", pf75s["specs"]["Sampling interval"])
        self.assertIn("18–30 V DC", pf75s["specs"]["Supply voltage"])
        self.assertEqual(
            "https://media.baumer.com/Baumer_PF75S_EN_20251202_DS.pdf",
            pf75s["spec_sources"]["Process temperature"],
        )


    def test_pf75s_and_promag_comparison_aligns_shared_flowmeter_specs(self):
        from battlecard import _comparison_specs
        baumer = _comparison_specs(BAUMER_PRODUCTS["PF75S"])
        competitor = _comparison_specs(COMPETITOR_PRODUCTS["Endress+Hauser Promag W 300"])
        for label in ("Flow rate range", "Process temperature", "Process pressure",
                      "Process connection", "Wetted materials", "Output / signal",
                      "Communication interface"):
            with self.subTest(label=label):
                self.assertIn(label, baumer)
                self.assertIn(label, competitor)
        self.assertIn("0–4500 m³/h", baumer["Flow rate range"])
        self.assertIn("263000 m³/h", competitor["Flow rate range"])
        self.assertIn("PTFE", baumer["Wetted materials"])
        self.assertIn("Polyurethane", competitor["Wetted materials"])


    def test_expanded_competitor_specs_include_current_manufacturer_values(self):
        ta = COMPETITOR_PRODUCTS["ifm TA2502"]
        self.assertIn("T05 <0.5 s", ta["specs"]["Response time"])
        self.assertIn("IO-Link 1.1", ta["specs"]["Communication interface"])
        self.assertIn("IP69K", ta["specs"]["Ingress protection"])

        radar = COMPETITOR_PRODUCTS["Endress+Hauser Micropilot FMR20B"]
        self.assertIn("±2 mm", radar["specs"]["Accuracy"])
        self.assertIn("−1 to +3 bar", radar["specs"]["Process pressure"])
        self.assertIn("30 m", radar["specs"]["Maximum measuring distance"])

        pressure = COMPETITOR_PRODUCTS["Yokogawa EJA530E"]
        self.assertIn("−1 to +500 bar", pressure["specs"]["Pressure measuring range"])
        self.assertIn("90 ms", pressure["specs"]["Response time"])
        self.assertIn("GS01C31F01-01EN.pdf", pressure["spec_sources"]["Pressure measuring range"])

        flow = COMPETITOR_PRODUCTS["Siemens SITRANS FMS500"]
        self.assertIn("DN15–DN300", flow["specs"]["Nominal diameter"])
        self.assertIn("0–10 m/s", flow["specs"]["Flow velocity range (liquids)"])
        self.assertIn("±0.4 %", flow["specs"]["Accuracy"])

        mag = COMPETITOR_PRODUCTS["Endress+Hauser Promag W 400"]
        self.assertIn("263000 m³/h", mag["specs"]["Flow rate range"])
        self.assertIn("±0.5 %", mag["specs"]["Maximum measuring error"])


    def test_expanded_electromagnetic_competitor_specs_are_source_linked(self):
        krohne = COMPETITOR_PRODUCTS["KROHNE OPTIFLUX 4300"]
        self.assertIn("Greater than 1 µS/cm", krohne["specs"]["Minimum conductivity"])
        self.assertIn("70 %", krohne["specs"]["Maximum solids content"])
        self.assertIn("1000:1", krohne["specs"]["Turndown ratio"])
        self.assertIn("Maximum measuring error", krohne["spec_sources"])

        yokogawa = COMPETITOR_PRODUCTS["Yokogawa ADMAG AXG"]
        self.assertIn("±0.3 %", yokogawa["specs"]["Accuracy"])
        self.assertIn("2.5–500 mm", yokogawa["specs"]["Nominal diameter"])
        self.assertIn("0.1–10 m/s", yokogawa["specs"]["Flow velocity range (liquids)"])
        self.assertIn("GS01E22A01-01EN.pdf", yokogawa["spec_sources"]["Accuracy"])


    def test_competitor_specifications_are_complete_and_concise(self):
        for key, product in COMPETITOR_PRODUCTS.items():
            with self.subTest(competitor=key):
                specs = product.get("specs", {})
                self.assertGreaterEqual(len(specs), 12, f"{key} has too few specification fields")
                self.assertIn("Measuring principle", specs, f"{key} is missing its measurement principle")
                words = sum(len(str(value).split()) for value in specs.values())
                self.assertGreaterEqual(words, 60, f"{key} specification detail is too sparse")
                self.assertLessEqual(words, 300, f"{key} specification detail is too verbose")
                self.assertTrue(all(str(value).strip() for value in specs.values()))
                missing_sources = set(specs) - set(product.get("spec_sources", {}))
                self.assertFalse(missing_sources, f"{key} has unreferenced specifications: {sorted(missing_sources)}")


    def test_all_73_product_families_have_verification_evidence(self):
        self.assertEqual(23, len(BAUMER_PRODUCTS))
        self.assertEqual(50, len(COMPETITOR_PRODUCTS))
        for catalogue_name, catalogue in (
            ("Baumer", BAUMER_PRODUCTS),
            ("competitor", COMPETITOR_PRODUCTS),
        ):
            for key, product in catalogue.items():
                with self.subTest(catalogue=catalogue_name, product=key):
                    status = product.get("evidence_status", "").casefold()
                    self.assertTrue(
                        "verified" in status or "checked" in status,
                        f"{key} has no explicit manufacturer-verification status",
                    )

    def test_variant_specific_competitor_limits_are_preserved(self):
        vp21 = COMPETITOR_PRODUCTS["VEGA VEGAPOINT 21"]["specs"]
        self.assertIn("Standard version: −1…+25 bar", vp21["Process pressure"])
        self.assertIn("−1…+64 bar", vp21["Process pressure"])
        self.assertIn("EPDM and FKM", vp21["Seal materials"])

        vp24 = COMPETITOR_PRODUCTS["VEGA VEGAPOINT 24"]["specs"]
        self.assertIn("Standard version: −1…+25 bar", vp24["Process pressure"])
        self.assertIn("full-metal stainless-steel version: −1…+64 bar", vp24["Process pressure"])

        vegacal = COMPETITOR_PRODUCTS["VEGA VEGACAL 63"]["specs"]
        self.assertIn("Family maximum −1…+64 bar", vegacal["Process pressure"])
        self.assertIn("PN1, PN16 and PN40", vegacal["Process pressure"])

        ta = COMPETITOR_PRODUCTS["ifm TA2502"]["specs"]
        self.assertIn("160 bar", ta["Pressure rating"])
        self.assertIn("medium <160 °C", ta["Ambient temperature"])
        self.assertIn("medium <200 °C", ta["Ambient temperature"])

        isc = COMPETITOR_PRODUCTS["Yokogawa ISC40"]["specs"]
        self.assertIn("2 S/cm", isc["Conductivity range"])
        self.assertIn("PEEK sensor", isc["Process pressure"])
        self.assertIn("PFA sensor", isc["Process pressure"])

        si = COMPETITOR_PRODUCTS["IFM SI5000"]["specs"]
        self.assertIn("Switch-point accuracy", si)
        self.assertIn("Repeatability", si)


    def test_primary_matchups_are_unique_and_application_led(self):
        expected = {
            "LBFS-2": "E+H Liquiphant FTL31",
            "LBFI": "ifm LMC502",
            "LFFS": "ifm LMH610",
            "PL20": "VEGA VEGAPOINT 21",
            "PBMH": "Endress+Hauser Cerabar PMP23",
            "PFMN": "Endress+Hauser Cerabar PMP43",
            "PBMN": "WIKA UPT-21",
            "PP56H": "ifm PI2799",
            "TE2": "WIKA TR21-A",
            "TCR6": "Endress+Hauser iTHERM TM131",
            "PF20": "ifm SA5000",
            "PF20S": "IFM SI5000",
            "PFT23": "Siemens SITRANS FM100",
            "PF75H": "Endress+Hauser Promag H 500",
            "PF75S": "KROHNE OPTIFLUX 1050",
        }
        self.assertEqual(expected, {key: BAUMER_PRIMARY_MATCHES[key] for key in expected})
        for baumer_key, competitor_key in expected.items():
            with self.subTest(baumer=baumer_key):
                self.assertIn(competitor_key, BAUMER_PRODUCTS[baumer_key]["competitors"])
                self.assertEqual(competitor_key, BAUMER_PRODUCTS[baumer_key]["competitors"][0])
                self.assertEqual(baumer_key, COMPETITOR_BAUMER_DEFAULTS[competitor_key])

        for category_keys in (
            ("LBFS-2", "LBFI", "LFFS", "PL20", "PL20H"),
            ("PBMH", "PFMN", "PBMN", "PP56H"),
            ("TE2", "TCR6"),
            ("PF20", "PF20S", "PFT23", "PF75H", "PF75S"),
        ):
            choices = [BAUMER_PRIMARY_MATCHES[key] for key in category_keys]
            self.assertEqual(len(choices), len(set(choices)), f"Primary matchups are not unique: {category_keys}")

    def test_level_matchups_distinguish_sensor_principles_and_capabilities(self):
        self.assertIn("frequency sweep", BAUMER_PRODUCTS["LBFS-2"]["specs"]["Measuring principle"].casefold())
        self.assertIn("adaptive", BAUMER_PRODUCTS["PL20"]["specs"]["Trigger modes"].casefold())
        self.assertIn("two", BAUMER_PRODUCTS["PL20"]["specs"]["Switching outputs"].casefold())
        self.assertIn("200", BAUMER_PRODUCTS["LFFS"]["specs"]["Process temperature"])
        self.assertIn("capacitive", COMPETITOR_PRODUCTS["ifm LMH610"]["specs"]["Measuring principle"].casefold())
        lffs_note = COMPARISON_RELATIONSHIPS[("LFFS", "ifm LMH610")].casefold()
        self.assertIn("capacitive", lffs_note)
        self.assertNotIn("impedance spectroscopy", lffs_note)
        self.assertIn(("PL20", "VEGA VEGAPOINT 21"), COMPARISON_RELATIONSHIPS)
        self.assertIn(("LBFI", "ifm LMC502"), COMPARISON_RELATIONSHIPS)
        self.assertIn(("PL20H", "E+H Liquiphant FTL33"), COMPARISON_RELATIONSHIPS)



    def test_every_listed_candidate_pair_has_an_explicit_relationship_classification(self):
        for baumer_key, product in BAUMER_PRODUCTS.items():
            for competitor_key in product.get("competitors", []):
                with self.subTest(baumer=baumer_key, competitor=competitor_key):
                    self.assertIn((baumer_key, competitor_key), COMPARISON_RELATIONSHIPS)
                    relationship = COMPARISON_RELATIONSHIPS[(baumer_key, competitor_key)].casefold()
                    self.assertNotIn("not yet been classified", relationship)

    def test_pad20_bubble_comparison_uses_correct_dielectric_principle(self):
        note = COMPARISON_RELATIONSHIPS[("PAD20", "Endress+Hauser OUSAF13")].casefold()
        self.assertIn("dielectric constant", note)
        self.assertIn("optical", note)
        self.assertNotIn("frequency-sweep", note)

if __name__ == "__main__":
    unittest.main()
