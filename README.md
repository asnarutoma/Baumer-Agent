# Baumer Product Battlecard Generator

Generates visually appealing HTML battlecards comparing Baumer products against competitors. Open the generated HTML file in any browser.

## Features

- Side-by-side product comparison with spec tables
- Baumer blue brand styling (#003366)
- Real product images from RS Components CDN
- Key talking points and discovery questions
- Concise, bullet-point format
- No pricing, no "winner" column — just facts

## Setup

```bash
uv sync
```

No API key required — this tool uses a local product database.

## Usage

```bash
python battlecard.py "LBFS-2" "IFM LK3124"
python battlecard.py "PBMN" "WIKA A-10"
```

The generated HTML file is saved to `output/` — open it in any browser.

## Available products

| Key | Product | Manufacturer |
|-----|---------|--------------|
| LBFS-2 | CleverLevel LBFS-2 | Baumer |
| IFM LK3124 | IFM LK3124 | IFM |
| PBMN | PBMN Pressure Sensor | Baumer |
| WIKA A-10 | WIKA A-10 | WIKA |

## Adding new products

Edit `PRODUCTS` in `battlecard.py` to add new product data. Each product needs:
- `name`, `part`, `manufacturer`
- `image` (URL or empty string)
- `points` (list of key differentiators)
- `specs` (dict of specification name to value)

## Output

Generated battlecards include:
- Product cards with images, part numbers, and key points
- Specification comparison table
- Key talking points for sales conversations
- Discovery questions for customer interviews

## Notes

- Product images are sourced from RS Components' CDN where available
- Always verify specifications on baumer.com before quoting to customers
- The product database is manually maintained — add new products as needed
