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

from products import BAUMER_PRODUCTS, COMPETITOR_PRODUCTS

DISCOVERY_QUESTIONS = [
    "What are you measuring, and what does the process need the instrument to do?",
    "What media, operating temperature and pressure will it see?",
    "What measuring range, accuracy and response time are actually required?",
    "Which process connection, wetted materials and approvals are mandatory?",
    "What output, communication protocol and supply voltage are available?",
    "What is the incumbent model, and what is driving the review or replacement?",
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
        .source-link { margin-top: 10px; font-size: 13px; }
        .source-link a { color: var(--baumer-blue-light); text-decoration: underline; }
        .image-credit { color: #666; font-size: 10px; margin: 3px 0 8px; }
        .evidence-status { font-size: 12px; color: #555; margin: 8px 0; font-weight: 600; }
        .comparison-note { background: #f4f4f4; border-left: 3px solid #888; padding: 10px; margin: 10px 0; font-size: 13px; }
        .data-warning {
            background: #fff4d6;
            border: 1px solid #e5c46b;
            color: #5f4a12;
            border-radius: 6px;
            padding: 14px 18px;
            margin-top: 18px;
            font-size: 13px;
        }
        .footer {
            text-align: center;
            padding: 20px;
            color: var(--grey-text);
            font-size: 12px;
        }
        .footer .baumer-name { color: var(--baumer-blue); font-weight: 600; }
        @media (max-width: 760px) {
            .products, .full-spec-grid { grid-template-columns: 1fr; }
            .container { padding: 10px; }
            .product-card, .specs-section, .talking-points, .discovery { padding: 16px; }
            table { font-size: 13px; }
            th, td { padding: 8px; }
        }
"""


def _normalise(value: str) -> str:
    """Normalise a search term without making assumptions about product identity."""
    return "".join(character for character in value.casefold() if character.isalnum())


def _find_unique(query: str, database: dict, baumer: bool = False) -> dict | None:
    """Prefer exact matches; accept a partial match only when it is unambiguous."""
    needle = _normalise(query.strip())
    if not needle:
        return None

    exact = []
    partial = []
    for key, data in database.items():
        searchable = [key, data.get("name", ""), data.get("part", "")]
        normalised = [_normalise(value) for value in searchable if value]
        if needle in normalised:
            exact.append((key, data))
        elif any(needle in value or value in needle for value in normalised if value):
            partial.append((key, data))

    matches = exact if exact else partial
    if len(matches) != 1:
        return None
    key, data = matches[0]
    return {**data, "key": key} if baumer else data


def find_baumer_product(query: str) -> dict | None:
    return _find_unique(query, BAUMER_PRODUCTS, baumer=True)


def find_competitor_product(query: str) -> dict | None:
    return _find_unique(query, COMPETITOR_PRODUCTS)


def matching_names(query: str, database: dict) -> list[str]:
    """Return candidate names for a helpful ambiguity message."""
    needle = _normalise(query.strip())
    if not needle:
        return []
    matches = []
    for key, data in database.items():
        values = [_normalise(key), _normalise(data.get("name", ""))]
        if any(needle in value or value in needle for value in values if value):
            matches.append(data.get("name", key))
    return matches


def render_product_card(product: dict, is_baumer: bool, family: str = "") -> str:
    card_class = "product-card baumer" if is_baumer else "product-card competitor"
    heading_style = "" if is_baumer else ' style="color: #555;"'
    part_bg = "var(--baumer-blue-lighter)" if is_baumer else "#f0f0f0"
    family_tag = f'<span class="family-tag">{escape(family)}</span>' if family else ""

    if product.get("image"):
        image_html = f'<img src="{escape(product["image"])}" alt="{escape(product["name"])}" class="product-image">'
        image_credit = (
            f'<p class="image-credit">{escape(product.get("image_source", "Product image"))}</p>'
        )
    else:
        image_html = '<div class="product-image-placeholder">Product image not yet sourced</div>'
        image_credit = ""

    points_html = "".join(f"<li>{escape(p)}</li>" for p in product.get("points", []))
    source_url = product.get("source_url")
    source_label = product.get("source_label", "Manufacturer source")
    source_links = []
    if source_url:
        source_links.append((source_label, source_url))
    source_links.extend(
        (item.get("label", "Additional manufacturer source"), item.get("url", ""))
        for item in product.get("additional_sources", [])
    )
    source_html = (
        '<p class="source-link">Manufacturer sources: '
        + ' · '.join(
            f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'
            for label, url in source_links if url
        )
        + '</p>'
        if source_links else '<p class="source-link">No manufacturer source recorded.</p>'
    )
    status_html = f'<p class="evidence-status">{escape(product.get("evidence_status", "Evidence status not recorded"))}</p>'
    summary_html = f'<p>{escape(product.get("summary", ""))}</p>' if product.get("summary") else ""
    comparison_html = (
        f'<p class="comparison-note">{escape(product["comparison_note"])}</p>'
        if product.get("comparison_note") else ""
    )

    return f"""            <div class="{card_class}">
                <h2{heading_style}>{escape(product["name"])}{family_tag}</h2>
                <div class="part-number" style="background: {part_bg};">{escape(product.get("part", product.get("manufacturer", "")))}</div>
                {image_html}
                {image_credit}
                {status_html}
                {summary_html}
                {comparison_html}
                {source_html}
                <ul class="talking-points" style="margin-top: 15px;">
                    {points_html}
                </ul>
            </div>"""



def _canonical_spec_label(product: dict, label: str) -> str:
    """Align synonymous manufacturer labels without merging technically different metrics."""
    key = "".join(ch for ch in label.casefold() if ch.isalnum())
    family = product.get("family", "").casefold()

    aliases = {
        "processtemperature": "Process / medium temperature",
        "mediumtemperature": "Process / medium temperature",
        "maximummediumtemperature": "Process / medium temperature",
        "temperaturerange": "Process / medium temperature",
        "processpressure": "Process pressure",
        "pressurerating": "Process pressure",
        "tankpressure": "Process pressure",
        "maximumprocesspressure": "Process pressure",
        "processconnection": "Process connection",
        "processconnections": "Process connection",
        "processconnectionoptions": "Process connection",
        "connectionvariants": "Process connection",
        "wettedmaterial": "Wetted materials",
        "wettedmaterials": "Wetted materials",
        "wettedpartsmaterial": "Wetted materials",
        "materialswettedparts": "Wetted materials",
        "surface roughness": "Wetted surface finish",
        "surfaceroughness": "Wetted surface finish",
        "wettedsurfacefinish": "Wetted surface finish",
        "protection": "Ingress protection",
        "protectionrating": "Ingress protection",
        "degreeofprotection": "Ingress protection",
        "communication": "Communication interface",
        "iolink": "Communication interface",
        "ste p response": "Response time",
        "stepresponse": "Response time",
        "stepresponsetime": "Response time",
        "responsetime": "Response time",
        "ste p response time t90": "Response time",
        "output": "Output / signal",
        "outputs": "Output / signal",
        "outputsignal": "Output / signal",
        "outputtype": "Output / signal",
        "outputoptions": "Output / signal",
        "currentoutput": "Output / signal",
        "accuracy": "Accuracy",
        "deviation": "Accuracy",
        "maximummeasuringerror": "Maximum measuring error",
        "maxmeasuringerror": "Maximum measuring error",
        "standarderrorofmeasurement": "Standard error of measurement",
        "ambienttemperature": "Ambient temperature",
        "minimummediumdensity": "Minimum medium density",
    }
    if key in aliases:
        return aliases[key]
    if key == "measuringrange" or key == "pressurerange" or key == "pressuremeasuringrange":
        if "pressure" in family:
            return "Pressure measuring range"
        if "flow" in family:
            return "Flow measuring range"
        if "force" in family:
            return "Force measuring range"
        if "temperature" in family:
            return "Temperature range"
        if "level" in family:
            return "Level measuring range"
    if key in {"flowmeasuringrange", "measuringrangeflow", "liquidsettingrange"}:
        return "Flow velocity range (liquids)"
    if key == "liquidgreatestsensitivity":
        return "Liquid greatest sensitivity range"
    if key == "gassettingrange":
        return "Flow velocity range (gases)"
    if key == "gasgreatestsensitivity":
        return "Gas greatest sensitivity range"
    return label


def _spec_source_link(product: dict, original_label: str) -> str:
    """Return the most specific recorded manufacturer source for one displayed field."""
    sources = product.get("spec_sources", {})
    url = sources.get(original_label)
    if not url:
        canonical = _canonical_spec_label(product, original_label)
        url = next(
            (candidate for label, candidate in sources.items()
             if _canonical_spec_label(product, label) == canonical),
            None,
        )
    # The product-level manufacturer page is the minimum evidence link for every field.
    url = url or product.get("source_url")
    if not url:
        return ' <span class="source-missing">source not recorded</span>'
    return f' <a class="spec-source" href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer" title="Open manufacturer source">↗ source</a>'


def _render_full_specs(product: dict, is_baumer: bool) -> str:
    """Render every recorded technical value for one product, without empty comparison cells."""
    rows = []
    for label, value in product.get("specs", {}).items():
        source = _spec_source_link(product, label)
        rows.append(
            f'<tr><th scope="row">{escape(str(label))}</th>'
            f'<td>{escape(str(value))}{source}</td></tr>'
        )
    if not rows:
        rows.append('<tr><td colspan="2">No technical specifications have been captured.</td></tr>')
    css_class = "baumer-spec-table" if is_baumer else "competitor-spec-table"
    return (
        f'<div class="full-spec-table {css_class}">'
        f'<h4>{escape(product.get("name", "Product"))} — recorded technical data</h4>'
        '<table><thead><tr><th>Specification</th><th>Manufacturer-published value</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def _comparison_specs(product: dict) -> dict:
    """Return comparison-ready specs, combining only true label synonyms."""
    result = {}
    for label, value in product.get("specs", {}).items():
        canonical = _canonical_spec_label(product, label)
        if canonical in result and value not in result[canonical]:
            result[canonical] += "; " + str(value)
        else:
            result[canonical] = str(value)
    return result


def generate_html(product_a: dict, product_b: dict) -> str:
    specs_a = _comparison_specs(product_a)
    specs_b = _comparison_specs(product_b)
    shared_spec_names = [name for name in specs_a if name in specs_b]
    spec_rows = ""
    for spec_name in shared_spec_names:
        # This table contains only common labels; the complete product tables below retain every other value.
        val_a = escape(specs_a[spec_name]) + _spec_source_link(product_a, spec_name)
        val_b = escape(specs_b[spec_name]) + _spec_source_link(product_b, spec_name)
        spec_rows += (
            f"<tr><th scope='row'>{escape(spec_name)}</th>"
            f"<td class='baumer-col'>{val_a}</td><td>{val_b}</td></tr>"
        )
    comparable_section = ""
    if spec_rows:
        comparable_section = f"""
        <section class="specs-section">
            <h3>Directly comparable specifications</h3>
            <p class="section-intro">Only parameters recorded for both products are shown here. Similar labels are aligned only where they describe the same physical parameter; measurement method, test conditions and variant scope remain in the full data tables.</p>
            <div class="table-scroll"><table class="comparison-table">
                <thead><tr><th>Parameter</th><th>{escape(product_a["name"])}</th><th>{escape(product_b["name"])}</th></tr></thead>
                <tbody>{spec_rows}</tbody>
            </table></div>
        </section>"""
    full_specs_section = f"""
        <section class="specs-section full-specs-section">
            <h3>Complete recorded technical data</h3>
            <p class="section-intro">No empty cells are used in these tables. Each value links to its recorded manufacturer source. A value shown here may be family-level or article-specific as identified in the entry; confirm the exact ordered variant before specification.</p>
            <div class="full-spec-grid">
                {_render_full_specs(product_a, True)}
                {_render_full_specs(product_b, False)}
            </div>
        </section>"""

    baumer_notes = product_a.get("points", [])
    competitor_notes = product_b.get("points", [])
    talking_items = []
    if baumer_notes:
        talking_items.extend(f"Baumer database note: {p}" for p in baumer_notes)
    if competitor_notes:
        talking_items.extend(f"Competitor database note: {p}" for p in competitor_notes)
    talking_html = "".join(f"                <li>{escape(p)}</li>\n" for p in talking_items)
    if not talking_html:
        talking_html = "                <li>No product notes are recorded. Use the discovery questions to establish the comparison.</li>\n"
    discovery_html = "".join(f"                <li>{escape(q)}</li>\n" for q in DISCOVERY_QUESTIONS)
    cova_starter = product_a.get("cova_starter", "")
    cova_html = ""
    if cova_starter:
        cova_html = f"""        <div class="discovery cova-starter">
            <h3>COVA Conversation Starter — Draft</h3>
            <p>{escape(cova_starter)}</p>
            <p class="evidence-status">Provisional wording based on the Baumer product feature shown above. Adapt to the customer's application and your COVA framework.</p>
        </div>
"""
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
        
        <div class="data-warning">
            <strong>Evidence check:</strong> Values shown as manufacturer-sourced are transcribed from the linked
            source for the named family or article. Family-level values may not apply to every configuration.
            The main table shows directly comparable values present in both cited sources; product-specific details are retained in the additional specifications table. Competitor notes are limited to the linked model
            and source. Confirm exact article numbers, configuration and approvals before making a customer claim.
        </div>

        <div class="products">
{card_a}
{card_b}
        </div>
        
{comparable_section}
{full_specs_section}
        <div class="talking-points">
            <h3>Database Notes — Verify Before Use</h3>
            <ul>
{talking_html}            </ul>
        </div>
        
        <div class="discovery">
            <h3>Discovery Questions</h3>
            <ol>
{discovery_html}            </ol>
        </div>
        
{cova_html}
        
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
        comp_list = data.get("competitors", [])
        print(f"    {key:20s} → {data['name']}")
        if comp_list:
            print(f"    {'':20s}   vs: {comp_list[0]}" + (f" (+{len(comp_list)-1} more)" if len(comp_list) > 1 else ""))
    print(f"\n  Total: {len(BAUMER_PRODUCTS)} Baumer products")
    print(f"  Competitors: {len(COMPETITOR_PRODUCTS)} products")


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] == "--list":
        list_products()
        if len(sys.argv) < 2:
            sys.exit(0)

    query_a = sys.argv[1]
    product_a = find_baumer_product(query_a)

    if not product_a:
        candidates = matching_names(query_a, BAUMER_PRODUCTS)
        print(f"Baumer product not found or ambiguous: {query_a}")
        if candidates:
            print("Possible matches: " + ", ".join(candidates))
        print("Use an exact product key/name from --list.")
        sys.exit(1)

    if len(sys.argv) >= 3:
        query_b = " ".join(sys.argv[2:])
        product_b = find_competitor_product(query_b)
        if not product_b:
            candidates = matching_names(query_b, COMPETITOR_PRODUCTS)
            print(f"Competitor not found or ambiguous: {query_b}")
            if candidates:
                print("Possible matches: " + ", ".join(candidates))
            print("Use an exact competitor key/name from --list.")
            sys.exit(1)
    else:
        comp_keys = product_a.get("competitors", [])
        available = [COMPETITOR_PRODUCTS[key] for key in comp_keys if key in COMPETITOR_PRODUCTS]
        if len(available) == 1:
            product_b = available[0]
            print(f"Suggested comparison: {product_b['name']}")
        else:
            if not available:
                print(f"No sourced competitor candidates are currently mapped for {product_a['name']}.")
                print("The Baumer entry is available, but a defensible competitor comparison has not yet been researched.")
            else:
                print(f"Choose a competitor for {product_a['name']} rather than using an arbitrary default:")
                for candidate in available:
                    print(f"  - {candidate['name']}")
                print(f'Run: python battlecard.py "{product_a["key"]}" "competitor name"')
            sys.exit(2)

    name_a = product_a["name"].replace(" ", "_").replace("/", "_")
    name_b = product_b["name"].replace(" ", "_").replace("/", "_")
    output = Path(__file__).parent / "output" / f"battlecard_{name_a}_vs_{name_b}.html"
    output.parent.mkdir(exist_ok=True)

    html = generate_html(product_a, product_b)
    output.write_text(html)
    print(f"\nBattlecard: {output}")
    print(f"Open: file://{output.absolute()}")


if __name__ == "__main__":
    main()
