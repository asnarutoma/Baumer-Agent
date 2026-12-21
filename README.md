# Baumer Product Battlecard Generator

A local Python tool for creating source-linked HTML battlecards for Baumer UK & Ireland sales conversations.

The project is deliberately evidence-led: Baumer family data, exact-article data and competitor data are distinguished; unknown values remain unknown; and the generator does not declare a winner.

## Current catalogue

The starter catalogue contains source-linked Baumer entries covering:

- **Level:** CleverLevel LBFS-2, LBFI, LFFS and PL20; CombiLevel PLP70
- **Flow:** FlexFlow PF20 and PFT23; one exact PF20S article
- **Temperature:** CombiTemp TE2 example article
- **Pressure:** PBMN flush-membrane exact article, PP56 exact article, CombiPress PBMH autoclavable and PFMN
- **Liquid analysis:** PAD20H/S bubble detector and CombiLyz AFI4 conductivity sensor\n- **Force:** DLM20-BU.101.CP3.M4 and DLM20-SO

These records are not all at the same level of specificity. Each entry says whether it represents a family, an example configuration or an exact article. Family-level specifications must not be assumed to apply to every order code.

The competitor catalogue now contains 14 source-linked model or product-family records: Endress+Hauser Liquiphant FTL31, Cerabar PMP23, Ceraphant PTP31B, iTHERM TM311 and Picomag; VEGA VEGAPOINT 21, VEGAPULS C 21 and VEGABAR 38; ifm SI5000, LMC502 and SM6001; SICK LFP Inox; WIKA TR21-A; and HBM C9C. These are candidates for application-specific comparison, not blanket equivalents. Several are deliberately marked as adjacent alternatives where the measuring principle or measured variable differs. Manufacturer portfolio articles are identified as such where a dedicated model page was not the source.

## Setup

Requires Python 3.12 or later. There are no third-party runtime dependencies.

```bash
python battlecard.py --list
```

## Usage

Generate a battlecard by specifying both products:

```bash
python battlecard.py "LBFS-2" "VEGAPOINT 21"
python battlecard.py "LBFS-2" "E+H Liquiphant FTL31"
```

The tool rejects ambiguous product matches. If a Baumer product has no sourced competitor candidates, it will tell you rather than invent a comparison.

Generated HTML files are saved to `output/`.

## Evidence rules

- Every Baumer catalogue entry includes a manufacturer source URL and an evidence status.
- Exact article data is labelled as exact-article data; family data is labelled as family-level data.
- Competitor specifications are included only where a manufacturer source has been recorded.
- A blank or “Not listed in database” specification means the database has no value recorded. It does not mean the product lacks that feature.
- Candidate competitor models are not automatically treated as technically equivalent. Application fit must be assessed using media, measuring principle, process conditions, connections, approvals, outputs and installation constraints.
- Do not quote a product configuration from a family-level entry. Confirm the complete article number and current manufacturer documentation first.

## Tests

Run the catalogue and rendering tests locally:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the same tests on pushes to `main` and pull requests.

## Maintaining the database

Edit `products.py`.

For each new Baumer or competitor entry, add:
- exact product or family name and category;
- article number or an explicit note that the entry is family-level;
- manufacturer source URL and source label;
- evidence status;
- only specifications supported by that source;
- application notes that distinguish facts from sales hypotheses.

Do not add generic placeholder families, guessed article numbers, competitor weaknesses without evidence, or unsupported claims. Where a comparison is not yet researched, leave the competitor mapping empty.
