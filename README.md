# Baumer Product Battlecard Generator

An evidence-led battlecard generator for Baumer UK & Ireland sales conversations designed by Finley Rollo. It can be used as a command-line tool or through a browser-based Streamlit interface.

The project distinguishes Baumer family data, exact-article data and competitor data; equivalent specification labels are normalised across manufacturers; unknown values remain unknown; and the generator does not declare a winner.

## Online app (Streamlit Community Cloud)

The repository includes a browser interface in `app.py`. To deploy it:

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) using the GitHub account that can access this repository.
2. Choose **Create app** (or **New app**).
3. Select repository `asnarutoma/Baumer-Agent`, branch `main`, and main file path `app.py`.
4. In advanced settings, choose Python **3.12** if asked. The repository also includes `runtime.txt`.
5. Deploy. Streamlit installs the packages listed in `requirements.txt` and builds the app.
6. Open the app URL Streamlit provides. Save it as a browser bookmark.

The app uses a restrained Baumer-inspired blue, white and grey interface, keeps the Baumer logo PNG, and lets you select products, generate a concise side-by-side comparison, preview it, and download the battlecard as HTML. Each Baumer battlecard also includes a provisional product-specific COVA conversation-starter question, intended as a draft for sales use. Open the downloaded HTML in a browser and use **Ctrl+P** to print or save it as PDF.

### Important company-data note

The app is intended for the product catalogue and public manufacturer information in this repository. Do not enter or upload confidential customer information, unpublished pricing, personal data or other company-sensitive material. Check your employer's IT and information-security policy before deploying or using a third-party cloud service. A public Streamlit app URL may be accessible to people who have the link; do not assume the app is private.

## Current catalogue

The catalogue currently contains 19 Baumer product-family entries and 19 competitor entries. All 38 catalogue entries have a product image, with image attribution recorded; the images appear in the selector and exported HTML battlecards. Some photographs are representative family images rather than an exact article photograph, and are labelled accordingly.

The Baumer catalogue contains source-linked entries covering:

- **Level:** CleverLevel LBFS-2, LBFI, LFFS, PL20 and PL20H; CombiLevel PLP70 and PLP70S
- **Flow:** FlexFlow PF20, PF20S and PFT23
- **Temperature:** CombiTemp TE2 family (with clearly labelled example-article data)
- **Pressure:** PBMN flush-membrane family, PP56H family, CombiPress PBMH and PFMN
- **Liquid analysis:** PAD20H/S bubble-detector family; CombiLyz AFI4 and PAC50S conductivity sensors
- **Force:** DLM20 force-sensor family

Baumer records are product-family entries only. Where exact-article data is useful, it is shown explicitly as an example variant and must not be assumed to apply to every order code.

The competitor catalogue contains 19 source-linked model or product-family records: Endress+Hauser Liquiphant FTL31, FTL33 and FTL50H, Cerabar PMP23, Ceraphant PTP31B, iTHERM TM311 and Picomag; VEGA VEGAPOINT 21, VEGAPULS C 21, VEGABAR 38 and VEGABAR 28; ifm LMT104 (LMT series), LMH610, LMC502, SI5000 and SM6001; SICK LFP Inox; WIKA TR21-A; and HBM C9C. These are candidates for application-specific comparison, not blanket equivalents. Several are deliberately marked as adjacent alternatives where the measuring principle or measured variable differs. Manufacturer portfolio articles are identified as such where a dedicated model page was not the source.

## Local command-line setup

Requires Python 3.12 or later. The command-line generator has no third-party runtime dependencies.

```bash
python battlecard.py --list
python battlecard.py "LBFS-2" "VEGAPOINT 21"
python battlecard.py "LBFS-2" "E+H Liquiphant FTL31"
```

Generated HTML files are saved to `output/`.

## Evidence rules

- Every Baumer catalogue entry includes a manufacturer source URL and an evidence status.
- Exact article data is labelled as exact-article data; family data is labelled as family-level data.
- Competitor specifications are included only where a manufacturer source has been recorded. Where practical, individual displayed specifications carry their own manufacturer-source link; the product-level source list remains the evidence index.
- Battlecards prioritise a concise side-by-side table of shared, genuinely comparable parameters. They do not dump every catalogue field into the customer-facing comparison; consult the linked manufacturer sources for detailed configuration limits and one-sided specifications.
- Every displayed technical value links to the recorded manufacturer product page or field-specific source. Where the source link is product-level rather than field-specific, the source record must still be checked before treating the figure as verified. Do not use a source link as a substitute for checking that the page actually supports the value.
- Missing data is not silently converted into a dash or a claim that the manufacturer does not publish it. Distinguish "not captured in our database" from "not stated in the reviewed manufacturer documentation"; only use the latter after checking the relevant datasheet/product page.
- For flow devices, distinguish flow velocity from volumetric flow and a sensor setting range from a calibrated flowmeter range.
- The current competitor audit priority is every mapped competitor against PF20/PF20S, LBFS-2 and PP56H. Treat each candidate as unverified until its current manufacturer page or datasheet has been checked. Do not infer equivalence from the product category alone.
- A manufacturer-published range, setting range, sensitivity range, repeatability, switch-point accuracy and measurement accuracy are separate parameters. Keep their original definitions and test conditions; do not merge them into a generic “accuracy” or “measuring range” row.
- Product-family entries are the catalogue units. Article numbers may appear only as clearly labelled examples where they are necessary to explain a variant-specific value; they must not become separate Baumer selector entries.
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
