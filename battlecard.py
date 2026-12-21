"""Baumer Product Battlecard Generator.

Generates HTML battlecards comparing Baumer products against competitors.
Competitor is auto-suggested based on the Baumer product selected.

Usage:
    python battlecard.py "LBFS-2"              # auto-suggest competitor
    python battlecard.py "PBMN" "WIKA A-10"    # explicit competitor
    python battlecard.py --list                # list all products
"""

import sys
from pathlib import Path
from html import escape

# ---------------------------------------------------------------------------
# Product database: Baumer main lines with auto-suggested competitors
# ---------------------------------------------------------------------------

BAUMER_PRODUCTS = {
    # --- Level ---
    "LBFS-2": {
        "name": "CleverLevel LBFS-2",
        "family": "Level",
        "part": "LBFS-2.01111.0",
        "image": "https://media.rs-online.com/R1871813-01.jpg",
        "points": [
            "Frequency sweep technology — immune to media buildup",
            "Process temperatures up to 150°C with cooling neck",
            "3-A, EHEDG, FDA hygienic certifications",
            "IO-Link optional, wide process connection range",
        ],
        "specs": {
            "Measuring principle": "Frequency sweep (capacitive)",
            "Max process temp": "150°C (with cooling neck)",
            "Hysteresis": "±1 mm",
            "Repeatability": "±1 mm",
            "Media compatibility": "DC > 1.5, all media types",
            "Viscous media": "Auto-compensates for adhesion",
        },
        "competitors": ["IFM LK3124", "E+H Liquiphant", "VEGA VEGAPOINT"],
    },
    "LBFI": {
        "name": "CleverLevel LBFI",
        "family": "Level",
        "part": "LBFI-...",
        "image": "",
        "points": [
            "Interface detection (oil/water, emulsion)",
            "Frequency sweep technology",
            "Hygienic and industrial versions",
            "IO-Link optional",
        ],
        "specs": {
            "Measuring principle": "Frequency sweep",
            "Application": "Interface detection",
            "Media": "Two immiscible liquids",
        },
        "competitors": ["E+H Liquiphant", "IFM LK3124", "VEGA VEGAPOINT"],
    },
    "LFFS": {
        "name": "CleverLevel LFFS",
        "family": "Level",
        "part": "LFFS-...",
        "image": "",
        "points": [
            "Extended probe for top/side mounting",
            "Up to 200°C process temperature",
            "Hygienic sliding connection options",
            "For viscous and sticky media",
        ],
        "specs": {
            "Measuring principle": "Frequency sweep",
            "Max process temp": "200°C",
            "Probe length": "Up to 250 mm adjustable",
        },
        "competitors": ["E+H Liquiphant", "VEGA VEGAPOINT"],
    },
    "PAD20": {
        "name": "PAD20 Bubble Detector",
        "family": "Level",
        "part": "PAD20-...",
        "image": "",
        "points": [
            "Bubble and foam detection",
            "For hygienic applications",
            "Frequency sweep technology",
            "CIP/SIP capable",
        ],
        "specs": {
            "Application": "Bubble/foam detection",
            "Media": "Aerated liquids",
        },
        "competitors": ["IFM LK3124", "E+H Liquiphant"],
    },
    # --- Pressure ---
    "PBMN": {
        "name": "PBMN Pressure Transmitter",
        "family": "Pressure",
        "part": "PBMN-24B...",
        "image": "",
        "points": [
            "Piezo-resistive silicon technology",
            "Active temperature compensation",
            "Hygienic flush membrane variants",
            "IO-Link option available",
            "Accuracy ≤0.1% FS",
        ],
        "specs": {
            "Measuring principle": "Piezo-resistive",
            "Accuracy": "≤0.1% FS",
            "Process connection": "G1/2, G1, hygienic flush",
            "Outputs": "4-20 mA, IO-Link optional",
            "Ranges": "-0.1...0.1 bar to 0...1600 bar",
        },
        "competitors": ["WIKA A-10", "IFM PN7094", "E+H Cerabar"],
    },
    "PBMH": {
        "name": "PBMH Pressure Transmitter",
        "family": "Pressure",
        "part": "PBMH-...",
        "image": "",
        "points": [
            "High pressure variants",
            "Hygienic and industrial versions",
            "Flush membrane options",
            "IO-Link available",
        ],
        "specs": {
            "Measuring principle": "Piezo-resistive",
            "Process connection": "Hygienic, industrial",
            "Outputs": "4-20 mA, IO-Link",
        },
        "competitors": ["WIKA A-10", "IFM PN7094", "E+H Cerabar"],
    },
    "PDR": {
        "name": "PDR Pressure Transmitter",
        "family": "Pressure",
        "part": "PDR-...",
        "image": "",
        "points": [
            "Compact pressure transmitter",
            "Cost-effective solution",
            "Industrial applications",
        ],
        "specs": {
            "Type": "Compact transmitter",
            "Outputs": "4-20 mA",
        },
        "competitors": ["WIKA A-10", "IFM"],
    },
    # --- Temperature ---
    "PT20": {
        "name": "PT20 Temperature Sensor",
        "family": "Temperature",
        "part": "PT20-...",
        "image": "",
        "points": [
            "RTD and thermocouple versions",
            "Hygienic process connections",
            "Fast response time (T90)",
            "With or without transmitter",
        ],
        "specs": {
            "Sensor type": "RTD (Pt100), thermocouple",
            "Process connection": "Hygienic, threaded",
            "Output": "Resistance, 4-20 mA with transmitter",
        },
        "competitors": ["IFM TN", "WIKA TR21", "E+H iTHerm"],
    },
    "FlexTop": {
        "name": "FlexTop Temperature Transmitter",
        "family": "Temperature",
        "part": "FlexTop-...",
        "image": "",
        "points": [
            "Head-mounted temperature transmitter",
            "IO-Link capable",
            "Programmable via FlexProgrammer",
            "Hygienic process connections",
        ],
        "specs": {
            "Type": "Head-mounted transmitter",
            "Communication": "IO-Link, 4-20 mA",
            "Input": "RTD, thermocouple",
        },
        "competitors": ["IFM TN", "WIKA TR21", "E+H iTHerm"],
    },
    # --- Flow ---
    "Calorimetric Flow": {
        "name": "Calorimetric Flow Switch",
        "family": "Flow",
        "part": "FD...",
        "image": "",
        "points": [
            "Calorimetric measuring principle",
            "No moving parts",
            "For cooling water monitoring",
            "Fast response time",
        ],
        "specs": {
            "Measuring principle": "Calorimetric (thermal)",
            "Application": "Flow switch, cooling water",
            "Outputs": "PNP/NPN, analog optional",
        },
        "competitors": ["IFM SB", "Sick Flow"],
    },
    # --- Force ---
    "DLM20": {
        "name": "DLM20 Strain Sensor",
        "family": "Force",
        "part": "DLM20-...",
        "image": "",
        "points": [
            "Strain gauge measuring principle",
            "With PA418 display option",
            "For force and tensile measurement",
            "Amplifier required",
        ],
        "specs": {
            "Measuring principle": "Strain gauge",
            "Ranges": "Up to 1 kN (variants)",
            "Display": "PA418 optional",
            "Output": "Via amplifier",
        },
        "competitors": ["HBM", "Interface", "Flintec"],
    },
    # --- Encoders ---
    "EIL580P": {
        "name": "EIL580P Encoder",
        "family": "Encoder",
        "part": "EIL580P-...",
        "image": "",
        "points": [
            "Incremental encoder",
            "Programmable via FlexProgrammer",
            "Industrial applications",
            "SSI, incremental outputs",
        ],
        "specs": {
            "Type": "Incremental/absolute",
            "Outputs": "TTL, HTL, SSI",
            "Programming": "FlexProgrammer",
        },
        "competitors": ["IFM", "Sick Encoder", "Turck", "Balluff"],
    },
    "BHF": {
        "name": "BHF Hollow Shaft Encoder",
        "family": "Encoder",
        "part": "BHF-...",
        "image": "",
        "points": [
            "Hollow shaft design",
            "Incremental or absolute",
            "Robust industrial housing",
        ],
        "specs": {
            "Type": "Hollow shaft",
            "Outputs": "Incremental, absolute",
        },
        "competitors": ["Sick Encoder", "Turck", "Balluff", "IFM"],
    },
    # --- Inductive / Proximity ---
    "Inductive": {
        "name": "Inductive Proximity Sensor",
        "family": "Proximity",
        "part": "IG...",
        "image": "",
        "points": [
            "Non-contact object detection",
            "IP67 rated",
            "M5 to M30 threaded versions",
            "IO-Link optional",
        ],
        "specs": {
            "Type": "Inductive proximity",
            "Sensing distance": "1–20 mm depending on variant",
            "Outputs": "PNP/NPN, IO-Link optional",
        },
        "competitors": ["IFM", "Pepperl+Fuchs", "Turck", "Omron"],
    },
    "Photoelectric": {
        "name": "Photoelectric Sensor",
        "family": "Proximity",
        "part": "O...",
        "image": "",
        "points": [
            "Through-beam, retro-reflective, diffuse",
            "Visible or infrared light",
            "IO-Link optional",
            "Hygienic versions available",
        ],
        "specs": {
            "Type": "Photoelectric",
            "Ranges": "Up to several metres",
            "Outputs": "PNP/NPN, IO-Link optional",
        },
        "competitors": ["IFM", "Pepperl+Fuchs", "Banner"],
    },
}

# ---------------------------------------------------------------------------
# Competitor product database
# ---------------------------------------------------------------------------

COMPETITOR_PRODUCTS = {
    "IFM LK3124": {
        "name": "IFM LK3124",
        "manufacturer": "IFM",
        "image": "",
        "points": [
            "Capacitive measuring principle",
            "Standard IO-Link interface",
            "Established installed base",
        ],
        "specs": {
            "Measuring principle": "Capacitive",
            "Max process temp": "100°C",
            "Media compatibility": "Liquids",
            "Viscous media": "May false-trigger from buildup",
        },
    },
    "E+H Liquiphant": {
        "name": "E+H Liquiphant FTL31",
        "manufacturer": "Endress+Hauser",
        "image": "",
        "points": [
            "Vibrating fork principle",
            "Established market presence",
            "Hygienic versions available",
        ],
        "specs": {
            "Measuring principle": "Vibrating fork",
            "Max process temp": "150°C",
            "Viscous media": "May require cleaning",
        },
    },
    "VEGA VEGAPOINT": {
        "name": "VEGA VEGAPOINT",
        "manufacturer": "VEGA",
        "image": "",
        "points": [
            "Capacitive and vibrating fork versions",
            "Broad product range",
            "Hygienic options",
        ],
        "specs": {
            "Measuring principle": "Capacitive / vibrating fork",
            "Max process temp": "150°C+",
        },
    },
    "WIKA A-10": {
        "name": "WIKA A-10",
        "manufacturer": "WIKA",
        "image": "",
        "points": [
            "Thin-film on steel technology",
            "Compact design",
            "Established market presence",
        ],
        "specs": {
            "Measuring principle": "Thin-film on steel",
            "Accuracy": "±0.5% FS (standard)",
            "Process connection": "G1/2, G1, NPT",
            "Outputs": "4-20 mA",
        },
    },
    "IFM PN7094": {
        "name": "IFM PN7094",
        "manufacturer": "IFM",
        "image": "",
        "points": [
            "Ceramic measuring cell",
            "IO-Link standard",
            "Compact housing",
        ],
        "specs": {
            "Measuring principle": "Ceramic capacitive",
            "Outputs": "4-20 mA, IO-Link",
        },
    },
    "E+H Cerabar": {
        "name": "E+H Cerabar M/PMC",
        "manufacturer": "Endress+Hauser",
        "image": "",
        "points": [
            "Ceramic or metal measuring cell",
            "Hygienic versions",
            "IO-Link / HART / PROFIBUS",
        ],
        "specs": {
            "Measuring principle": "Ceramic/metal capacitive",
            "Outputs": "4-20 mA, digital protocols",
        },
    },
    "IFM TN": {
        "name": "IFM TN Temperature Sensor",
        "manufacturer": "IFM",
        "image": "",
        "points": ["RTD/thermocouple", "Compact design", "IO-Link option"],
        "specs": {"Sensor type": "RTD, thermocouple", "Output": "4-20 mA, IO-Link"},
    },
    "WIKA TR21": {
        "name": "WIKA TR21",
        "manufacturer": "WIKA",
        "image": "",
        "points": ["Bayonet or threaded", "RTD/thermocouple", "Industrial"],
        "specs": {"Sensor type": "RTD, thermocouple"},
    },
    "E+H iTHerm": {
        "name": "E+H iTHerm Temperature",
        "manufacturer": "Endress+Hauser",
        "image": "",
        "points": ["Hygienic design", "Fast response", "With transmitter option"],
        "specs": {"Sensor type": "RTD, thermocouple", "Design": "Hygienic"},
    },
    "IFM SB": {
        "name": "IFM SB Flow Switch",
        "manufacturer": "IFM",
        "image": "",
        "points": ["Calorimetric principle", "No moving parts", "Cooling water"],
        "specs": {"Measuring principle": "Calorimetric"},
    },
    "Sick Flow": {
        "name": "Sick Flow Sensor",
        "manufacturer": "Sick",
        "image": "",
        "points": ["Calorimetric", "Industrial"],
        "specs": {"Measuring principle": "Calorimetric"},
    },
    "HBM": {
        "name": "HBM Force Sensor",
        "manufacturer": "HBM",
        "image": "",
        "points": ["Strain gauge", "Precision force measurement"],
        "specs": {"Measuring principle": "Strain gauge"},
    },
    "Interface": {
        "name": "Interface Load Cell",
        "manufacturer": "Interface",
        "image": "",
        "points": ["Strain gauge load cell", "Wide range"],
        "specs": {"Measuring principle": "Strain gauge"},
    },
    "Flintec": {
        "name": "Flintec Load Cell",
        "manufacturer": "Flintec",
        "image": "",
        "points": ["Strain gauge", "Industrial weighing"],
        "specs": {"Measuring principle": "Strain gauge"},
    },
    "Sick Encoder": {
        "name": "Sick Encoder",
        "manufacturer": "Sick",
        "image": "",
        "points": ["Incremental/absolute", "Industrial"],
        "specs": {"Type": "Encoder"},
    },
    "Turck": {
        "name": "Turck Encoder",
        "manufacturer": "Turck",
        "image": "",
        "points": ["Incremental/absolute", "Hollow shaft options"],
        "specs": {"Type": "Encoder"},
    },
    "Balluff": {
        "name": "Balluff Encoder",
        "manufacturer": "Balluff",
        "image": "",
        "points": ["Incremental/absolute", "Industrial"],
        "specs": {"Type": "Encoder"},
    },
    "IFM": {
        "name": "IFM Sensor",
        "manufacturer": "IFM",
        "image": "",
        "points": ["Broad sensor range", "IO-Link", "Industrial"],
        "specs": {"Type": "Various"},
    },
    "Pepperl+Fuchs": {
        "name": "Pepperl+Fuchs Sensor",
        "manufacturer": "Pepperl+Fuchs",
        "image": "",
        "points": ["Inductive/photoelectric", "Ex certified options"],
        "specs": {"Type": "Various"},
    },
    "Omron": {
        "name": "Omron Sensor",
        "manufacturer": "Omron",
        "image": "",
        "points": ["Inductive/photoelectric", "Compact"],
        "specs": {"Type": "Various"},
    },
    "Banner": {
        "name": "Banner Sensor",
        "manufacturer": "Banner",
        "image": "",
        "points": ["Photoelectric", "Wide range"],
        "specs": {"Type": "Photoelectric"},
    },
}

TALKING_POINTS = [
    "Baumer's frequency sweep technology handles viscous media that defeats standard capacitive sensors",
    "Higher temperature capability — up to 150°C vs 100°C for standard competitors",
    "Broader hygienic certifications including FDA and cULus",
    "Wider range of process connections including hygienic variants",
]

DISCOVERY_QUESTIONS = [
    "What exactly is the media? (viscosity, stickiness, temperature)",
    "Is the current sensor giving false readings?",
    "Do you need IO-Link or is 4-20 mA/PNP sufficient?",
    "Any specific hygienic certifications required? (3-A, EHEDG, FDA)",
    "What process connection size? (G1/2, G3/4, tri-clamp?)",
]

CSS = """
        :root {
            --baumer-blue: #003366;
            --baumer-blue-light: #004d99;
            --baumer-blue-lighter: #e6f0ff;
            --grey-text: #555;
            --border-grey: #ddd;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', -apple-system, sans-serif;
            background: #f5f5f5;
            color: #333;
            line-height: 1.6;
        }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header {
            background: var(--baumer-blue);
            color: white;
            padding: 30px;
            border-radius: 8px 8px 0 0;
        }
        .header h1 { font-size: 28px; font-weight: 600; }
        .header .subtitle { opacity: 0.9; margin-top: 5px; font-size: 14px; }
        .header .baumer-tag {
            display: inline-block;
            background: white;
            color: var(--baumer-blue);
            padding: 4px 12px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
            margin-top: 10px;
        }
        .family-tag {
            display: inline-block;
            background: var(--baumer-blue-lighter);
            color: var(--baumer-blue);
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 11px;
            font-weight: 600;
            margin-left: 8px;
        }
        .products {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }
        .product-card {
            background: white;
            border-radius: 8px;
            padding: 25px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .product-card.baumer { border-top: 4px solid var(--baumer-blue); }
        .product-card.competitor { border-top: 4px solid #888; }
        .product-card h2 { color: var(--baumer-blue); font-size: 20px; margin-bottom: 15px; }
        .product-card.competitor h2 { color: #555; }
        .product-image {
            width: 100%;
            height: 200px;
            object-fit: contain;
            background: #fafafa;
            border-radius: 4px;
            margin-bottom: 15px;
        }
        .product-image-placeholder {
            width: 100%;
            height: 200px;
            background: #f0f0f0;
            border-radius: 4px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #999;
            margin-bottom: 15px;
        }
        .part-number {
            font-family: monospace;
            background: var(--baumer-blue-lighter);
            padding: 8px 12px;
            border-radius: 4px;
            font-size: 14px;
            margin-bottom: 15px;
        }
        .specs-section {
            background: white;
            border-radius: 8px;
            padding: 25px;
            margin-top: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .specs-section h3 {
            color: var(--baumer-blue);
            font-size: 18px;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid var(--baumer-blue-lighter);
        }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid var(--border-grey); }
        th { background: var(--baumer-blue-lighter); color: var(--baumer-blue); font-weight: 600; }
        th:first-child { width: 30%; }
        td.baumer-col { background: #f0f7ff; }
        .talking-points {
            background: white;
            border-radius: 8px;
            padding: 25px;
            margin-top: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .talking-points h3 { color: var(--baumer-blue); font-size: 18px; margin-bottom: 15px; }
        .talking-points ul { list-style: none; }
        .talking-points li {
            padding: 10px 0;
            padding-left: 25px;
            position: relative;
            border-bottom: 1px solid #f0f0f0;
        }
        .talking-points li::before {
            content: "▸";
            color: var(--baumer-blue);
            position: absolute;
            left: 0;
        }
        .talking-points li:last-child { border-bottom: none; }
        .discovery {
            background: var(--baumer-blue-lighter);
            border-radius: 8px;
            padding: 25px;
            margin-top: 20px;
        }
        .discovery h3 { color: var(--baumer-blue); font-size: 18px; margin-bottom: 15px; }
        .discovery ol { padding-left: 20px; }
        .discovery li { padding: 8px 0; }
        .footer {
            text-align: center;
            padding: 20px;
            color: var(--grey-text);
            font-size: 12px;
        }
        .footer .baumer-name { color: var(--baumer-blue); font-weight: 600; }
"""


def find_baumer_product(query: str) -> dict | None:
    query_lower = query.lower()
    for key, data in BAUMER_PRODUCTS.items():
        if key.lower() in query_lower or query_lower in key.lower():
            return {**data, "key": key}
        if data["name"].lower() in query_lower:
            return {**data, "key": key}
    return None


def find_competitor_product(query: str) -> dict | None:
    query_lower = query.lower()
    for key, data in COMPETITOR_PRODUCTS.items():
        if key.lower() in query_lower or query_lower in key.lower():
            return data
        if data["name"].lower() in query_lower:
            return data
    return None


def render_product_card(product: dict, is_baumer: bool, family: str = "") -> str:
    card_class = "product-card baumer" if is_baumer else "product-card competitor"
    heading_style = "" if is_baumer else ' style="color: #555;"'
    part_bg = "var(--baumer-blue-lighter)" if is_baumer else "#f0f0f0"

    family_tag = f'<span class="family-tag">{escape(family)}</span>' if family else ""

    if product.get("image"):
        image_html = f'<img src="{escape(product["image"])}" alt="{escape(product["name"])}" class="product-image">'
    else:
        image_html = '<div class="product-image-placeholder">Product image</div>'

    points_html = "".join(f"<li>{escape(p)}</li>" for p in product.get("points", []))

    return f"""            <div class="{card_class}">
                <h2{heading_style}>{escape(product["name"])}{family_tag}</h2>
                <div class="part-number" style="background: {part_bg};">{escape(product.get("part", product.get("manufacturer", "")))}</div>
                {image_html}
                <ul class="talking-points" style="margin-top: 15px;">
                    {points_html}
                </ul>
            </div>"""


def generate_html(product_a: dict, product_b: dict) -> str:
    # Build specs table — union of all spec keys
    all_spec_names = list(dict.fromkeys(
        list(product_a["specs"].keys()) + list(product_b["specs"].keys())
    ))
    spec_rows = ""
    for spec_name in all_spec_names:
        val_a = escape(product_a["specs"].get(spec_name, "—"))
        val_b = escape(product_b["specs"].get(spec_name, "—"))
        spec_rows += f"""                <tr>
                    <td>{escape(spec_name)}</td>
                    <td class="baumer-col">{val_a}</td>
                    <td>{val_b}</td>
                </tr>
"""

    talking_html = "".join(f"                <li>{escape(p)}</li>\n" for p in TALKING_POINTS)
    discovery_html = "".join(f"                <li>{escape(q)}</li>\n" for q in DISCOVERY_QUESTIONS)

    card_a = render_product_card(product_a, is_baumer=True, family=product_a.get("family", ""))
    card_b = render_product_card(product_b, is_baumer=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Battlecard: {escape(product_a["name"])} vs {escape(product_b["name"])}</title>
    <style>{CSS}</style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Product Battlecard</h1>
            <div class="subtitle">{escape(product_a.get("family", "Product"))} comparison</div>
            <span class="baumer-tag">Baumer UK &amp; Ireland</span>
        </div>
        
        <div class="products">
{card_a}
{card_b}
        </div>
        
        <div class="specs-section">
            <h3>Specification Comparison</h3>
            <table>
                <tr>
                    <th>Specification</th>
                    <th>{escape(product_a["name"])}</th>
                    <th>{escape(product_b["name"])}</th>
                </tr>
{spec_rows}            </table>
        </div>
        
        <div class="talking-points">
            <h3>Key Talking Points</h3>
            <ul>
{talking_html}            </ul>
        </div>
        
        <div class="discovery">
            <h3>Discovery Questions</h3>
            <ol>
{discovery_html}            </ol>
        </div>
        
        <div class="footer">
            Generated by <span class="baumer-name">Baumer Product Battlecard Generator</span> · Verify specs on baumer.com before quoting
        </div>
    </div>
</body>
</html>"""


def list_products() -> None:
    print("Baumer products:\n")
    current_family = None
    for key, data in BAUMER_PRODUCTS.items():
        if data["family"] != current_family:
            current_family = data["family"]
            print(f"\n  {current_family.upper()}")
        competitors = ", ".join(data.get("competitors", []))
        print(f"    {key:20s} → {data['name']}")
        if competitors:
            print(f"    {'':20s}   competitors: {competitors}")
    print("\nCompetitor products:\n")
    for key in COMPETITOR_PRODUCTS:
        print(f"    {key}")


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] == "--list":
        list_products()
        if len(sys.argv) < 2:
            sys.exit(0)

    query_a = sys.argv[1]
    product_a = find_baumer_product(query_a)

    if not product_a:
        print(f"Baumer product not found: {query_a}")
        print("Run with --list to see available products.")
        sys.exit(1)

    # Auto-suggest competitor or use explicit one
    if len(sys.argv) >= 3:
        query_b = sys.argv[2]
        product_b = find_competitor_product(query_b)
        if not product_b:
            print(f"Competitor product not found: {query_b}")
            print("Run with --list to see available competitors.")
            sys.exit(1)
    else:
        # Auto-suggest first competitor
        comp_keys = product_a.get("competitors", [])
        if not comp_keys:
            print(f"No competitors mapped for {product_a['name']}.")
            print("Please specify a competitor explicitly.")
            sys.exit(1)
        product_b = COMPETITOR_PRODUCTS.get(comp_keys[0])
        if not product_b:
            print(f"Competitor '{comp_keys[0]}' not found in database.")
            sys.exit(1)
        print(f"Auto-suggested competitor: {product_b['name']}")

    name_a = product_a["name"].replace(" ", "_").replace("/", "_")
    name_b = product_b["name"].replace(" ", "_").replace("/", "_")
    output = Path(__file__).parent / "output" / f"battlecard_{name_a}_vs_{name_b}.html"
    output.parent.mkdir(exist_ok=True)

    html = generate_html(product_a, product_b)
    output.write_text(html)
    print(f"\nBattlecard generated: {output}")
    print(f"Open in browser: file://{output.absolute()}")


if __name__ == "__main__":
    main()
