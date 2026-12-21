"""Baumer Product Battlecard Generator.

Generates HTML battlecards comparing Baumer products against competitors.
Usage:
    python battlecard.py "LBFS-2" "IFM LK3124"
    python battlecard.py "PBMN" "WIKA A-10"
"""

import sys
from pathlib import Path
from html import escape

# Known product data for common comparisons
PRODUCTS = {
    "LBFS-2": {
        "name": "CleverLevel LBFS-2",
        "part": "LBFS-2.01111.0",
        "manufacturer": "Baumer",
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
    },
    "IFM LK3124": {
        "name": "IFM LK3124",
        "part": "LK3124",
        "manufacturer": "IFM",
        "image": "",
        "points": [
            "Capacitive measuring principle",
            "Standard IO-Link interface",
            "Established installed base",
            "Plastic housing standard",
        ],
        "specs": {
            "Measuring principle": "Capacitive",
            "Max process temp": "100°C",
            "Hysteresis": "±1 mm",
            "Repeatability": "±1 mm",
            "Media compatibility": "Liquids",
            "Viscous media": "May false-trigger from buildup",
        },
    },
    "PBMN": {
        "name": "PBMN Pressure Sensor",
        "part": "PBMN-24B...",
        "manufacturer": "Baumer",
        "image": "",
        "points": [
            "Piezo-resistive silicon technology",
            "Active temperature compensation",
            "Hygienic flush membrane variants",
            "IO-Link option available",
        ],
        "specs": {
            "Measuring principle": "Piezo-resistive",
            "Accuracy": "≤0.1% FS",
            "Process connection": "G1/2, G1, hygienic",
            "Outputs": "4-20 mA, IO-Link optional",
        },
    },
    "WIKA A-10": {
        "name": "WIKA A-10",
        "part": "A-10",
        "manufacturer": "WIKA",
        "image": "",
        "points": [
            "Thin-film on steel technology",
            "Compact design",
            "Wide range of process connections",
            "Established market presence",
        ],
        "specs": {
            "Measuring principle": "Thin-film on steel",
            "Accuracy": "±0.5% FS (standard)",
            "Process connection": "G1/2, G1, NPT",
            "Outputs": "4-20 mA",
        },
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


def find_product(query: str) -> dict | None:
    query_lower = query.lower()
    for key, data in PRODUCTS.items():
        if key.lower() in query_lower or query_lower in key.lower():
            return data
        if data["name"].lower() in query_lower:
            return data
    return None


def render_product_card(product: dict, is_baumer: bool) -> str:
    card_class = "product-card baumer" if is_baumer else "product-card competitor"
    heading_color_style = "" if is_baumer else ' style="color: #555;"'
    part_bg = "var(--baumer-blue-lighter)" if is_baumer else "#f0f0f0"

    if product["image"]:
        image_html = f'<img src="{escape(product["image"])}" alt="{escape(product["name"])}" class="product-image">'
    else:
        image_html = '<div class="product-image-placeholder">Product image</div>'

    points_html = "".join(f"<li>{escape(p)}</li>" for p in product["points"])

    return f"""            <div class="{card_class}">
                <h2{heading_color_style}>{escape(product["name"])}</h2>
                <div class="part-number" style="background: {part_bg};">{escape(product["part"])}</div>
                {image_html}
                <ul class="talking-points" style="margin-top: 15px;">
                    {points_html}
                </ul>
            </div>"""


def generate_html(product_a: dict, product_b: dict) -> str:
    # Build specs table rows
    all_spec_names = list(product_a["specs"].keys())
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

    card_a = render_product_card(product_a, is_baumer=True)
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
            <div class="subtitle">Point level detection comparison</div>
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


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python battlecard.py <baumer_product> <competitor_product>")
        print("\nAvailable products:")
        for key, data in PRODUCTS.items():
            print(f"  - {key}: {data['name']} ({data['manufacturer']})")
        sys.exit(1)

    query_a = sys.argv[1]
    query_b = sys.argv[2]

    product_a = find_product(query_a)
    product_b = find_product(query_b)

    if not product_a:
        print(f"Product not found: {query_a}")
        print(f"Available: {', '.join(PRODUCTS.keys())}")
        sys.exit(1)
    if not product_b:
        print(f"Product not found: {query_b}")
        print(f"Available: {', '.join(PRODUCTS.keys())}")
        sys.exit(1)

    name_a = product_a["name"].replace(" ", "_").replace("/", "_")
    name_b = product_b["name"].replace(" ", "_").replace("/", "_")
    output = Path(__file__).parent / "output" / f"battlecard_{name_a}_vs_{name_b}.html"
    output.parent.mkdir(exist_ok=True)

    html = generate_html(product_a, product_b)
    output.write_text(html)
    print(f"Battlecard generated: {output}")
    print(f"Open in browser: file://{output.absolute()}")


if __name__ == "__main__":
    main()
