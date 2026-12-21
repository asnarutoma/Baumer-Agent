# Baumer Product Battlecard Generator

Generates visually appealing HTML battlecards comparing Baumer products against competitors. Competitor is auto-suggested based on the Baumer product selected. Open the generated HTML file in any browser.

## Features

- **14 Baumer product lines** across level, pressure, temperature, flow, force, encoder, and proximity
- **Auto-suggested competitor** for each Baumer product
- Side-by-side product comparison with spec tables
- Baumer blue brand styling (#003366)
- Real product images from RS Components CDN where available
- Key talking points and discovery questions
- Concise, bullet-point format — no pricing, no "winner" column

## Setup

```bash
uv sync
```

No API key required — this tool uses a local product database.

## Usage

```bash
# Auto-suggest competitor
python battlecard.py "LBFS-2"
python battlecard.py "PBMN"
python battlecard.py "PT20"

# Specify competitor explicitly
python battlecard.py "LBFS-2" "E+H Liquiphant"

# List all products and competitors
python battlecard.py --list
```

The generated HTML file is saved to `output/` — open it in any browser.

## Baumer product lines

| Family | Products |
|--------|----------|
| **Level** | LBFS-2, LBFI, LFFS, PAD20 |
| **Pressure** | PBMN, PBMH, PDR |
| **Temperature** | PT20, FlexTop |
| **Flow** | Calorimetric Flow Switch |
| **Force** | DLM20 Strain Sensor |
| **Encoder** | EIL580P, BHF |
| **Proximity** | Inductive, Photoelectric |

## Competitor products

IFM (LK3124, PN7094, TN, SB), Endress+Hauser (Liquiphant, Cerabar, iTHerm), VEGA (VEGAPOINT), WIKA (A-10, TR21), Sick, Turck, Balluff, Pepperl+Fuchs, Omron, Banner, HBM, Interface, Flintec.

## Adding new products

Edit `BAUMER_PRODUCTS` or `COMPETITOR_PRODUCTS` in `battlecard.py`. Each Baumer product needs a `competitors` list — the first entry is auto-suggested.

## Output

Generated battlecards include:
- Product cards with images, part numbers, and key points
- Specification comparison table (Baumer column highlighted)
- Key talking points for sales conversations
- Discovery questions for customer interviews

## Notes

- Product images are sourced from RS Components' CDN where available
- Always verify specifications on baumer.com before quoting to customers
- The product database is manually maintained — add new products as needed
