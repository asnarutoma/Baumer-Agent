# Baumer Product Battlecard Generator

Generates HTML comparison battlecards from a manually maintained product database. Select the Baumer product and competitor explicitly where more than one competitor is mapped. Open the generated HTML file in any browser.

## Features

- **14 Baumer product lines** across level, pressure, temperature, flow, force, encoder, and proximity
- Competitor suggestions from the local mapping, with explicit selection when multiple options exist
- Side-by-side product comparison with spec tables
- Baumer blue brand styling (#003366)
- Product images where an image URL has been supplied in the database
- Database notes clearly labelled for verification, plus practical discovery questions
- Concise, bullet-point format — no pricing, no "winner" column

## Setup

```bash
uv sync
```

No API key required — this tool uses a local product database.

## Usage

```bash
# List products and mapped competitor options first
python battlecard.py --list

# Generate a comparison by specifying the competitor
python battlecard.py "LBFS-2" "E+H Liquiphant"
python battlecard.py "PBMN" "WIKA A-10"
python battlecard.py "PT20" "IFM TN"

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

Edit `BAUMER_PRODUCTS` or `COMPETITOR_PRODUCTS` in `products.py`. Add only product-specific details that can be checked against current manufacturer documentation. When multiple competitors are mapped, the generator asks you to choose rather than silently selecting the first.

## Output

Generated battlecards include:
- Product cards with images, part numbers, and key points
- Specification comparison table (Baumer column highlighted)
- Product database notes (explicitly marked unverified) for review before sales use
- Discovery questions for customer interviews

## Evidence and limitations

- The product database is a draft, manually maintained dataset. Its existing specifications, product notes, part numbers and competitor mappings have **not** been independently validated by this generator.
- The battlecard labels those notes as unverified and includes a reminder to confirm current manufacturer datasheets and exact configured article numbers before using a claim with a customer.
- A blank or “Not listed in database” specification means the database has no value recorded. It does not mean the product lacks that feature.
- The generator does not declare a winner or infer that one product is superior from missing data.
- Product images are optional and are shown only where an image URL has been supplied.
- The product database is maintained in `products.py`.
