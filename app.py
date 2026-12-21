"""Streamlit interface for the Baumer Product Battlecard Generator."""

from __future__ import annotations

import re

import streamlit as st
import streamlit.components.v1 as components

from battlecard import generate_html
from products import BAUMER_PRODUCTS, COMPETITOR_PRODUCTS


st.set_page_config(
    page_title="Baumer | Battlecard Studio",
    page_icon="🔷",
    layout="wide",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

      :root {
        --baumer-blue: #004b93;
        --baumer-blue-dark: #00366d;
        --baumer-blue-light: #eaf3fb;
        --ink: #15263a;
        --muted: #68788b;
        --line: #e4eaf1;
        --surface: #ffffff;
        --canvas: #f7f9fc;
      }

      html, body, [class*="css"] {
        font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        color: var(--ink);
      }
      .stApp { background: #ffffff; }
      [data-testid="stHeader"] { background: rgba(255,255,255,.92); }
      [data-testid="stToolbar"] { right: 1rem; }
      .block-container { max-width: 1320px; padding-top: 1.25rem; padding-bottom: 2.5rem; }

      .topbar {
        display:flex; align-items:center; justify-content:space-between;
        padding: .35rem 0 1.15rem; border-bottom:1px solid var(--line); margin-bottom:1.65rem;
      }
      .brand-lockup { display:flex; align-items:center; gap:11px; }
      .brand-logo { display:block; width:190px; height:auto; object-fit:contain; }
      .brand-tagline { color:#8290a0; font-size:.66rem; letter-spacing:.12em; text-transform:uppercase; margin-top:4px; }
      .topbar-right { color:#6b7b8e; font-size:.78rem; font-weight:600; letter-spacing:.04em; }

      .hero { padding:.2rem 0 1.2rem; }
      .eyebrow {
        display:inline-flex; align-items:center; gap:8px; color:var(--baumer-blue);
        font-size:.72rem; font-weight:700; letter-spacing:.13em; text-transform:uppercase;
        margin-bottom:.65rem;
      }
      .eyebrow-dot { width:7px; height:7px; background:#1786c9; border-radius:50%; display:inline-block; }
      .hero h1 {
        font-family:'Space Grotesk',sans-serif; font-size:2.65rem; line-height:1.08;
        letter-spacing:-.075em; color:#132b45; font-weight:700; margin:0 0 .55rem;
      }
      .hero p { color:#66778a; font-size:1rem; margin:0; max-width:700px; }
      .stats { display:flex; gap:9px; flex-wrap:wrap; margin-top:1.15rem; }
      .stat-pill {
        border:1px solid #e1eaf3; background:#fbfdff; color:#50647a; border-radius:999px;
        padding:6px 11px; font-size:.74rem; font-weight:600;
      }
      .stat-pill strong { color:#07549a; margin-right:4px; }

      .section-heading { display:flex; align-items:center; gap:10px; margin:1.15rem 0 .7rem; }
      .section-number {
        width:25px; height:25px; display:inline-flex; align-items:center; justify-content:center;
        border-radius:8px; background:#eaf3fb; color:#07549a; font-size:.76rem; font-weight:700;
      }
      .section-title { font-family:'Space Grotesk',sans-serif; font-size:1.08rem; font-weight:700; color:#19334e; }
      .section-hint { color:#8290a0; font-size:.78rem; margin-left:auto; }

      div[data-testid="stSelectbox"] label { color:#43566b; font-size:.78rem; font-weight:700; }
      div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
        border:1px solid #dbe5ef; border-radius:11px; min-height:47px; box-shadow:none;
      }
      div[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {
        border-color:#3988c8; box-shadow:0 0 0 3px rgba(0,91,158,.09);
      }
      div[data-testid="stCaptionContainer"] p { color:#7a8999; font-size:.74rem; }

      [data-testid="stVerticalBlockBorderWrapper"] {
        border-color:#e3eaf2 !important; border-radius:15px !important;
      }
      .product-kicker { color:#7b8b9d; text-transform:uppercase; letter-spacing:.12em; font-size:.65rem; font-weight:700; }
      .product-name { font-family:'Space Grotesk',sans-serif; color:#18324d; font-size:1.05rem; font-weight:700; margin:.2rem 0 .1rem; }
      .product-family { color:#718196; font-size:.78rem; }
      .mapped-chip {
        display:inline-block; background:#edf6fd; color:#07549a; border-radius:999px;
        padding:4px 9px; font-size:.68rem; font-weight:700; margin-top:.45rem;
      }
      .unmapped-chip {
        display:inline-block; background:#f2f4f7; color:#677587; border-radius:999px;
        padding:4px 9px; font-size:.68rem; font-weight:700; margin-top:.45rem;
      }

      div.stButton > button[kind="primary"] {
        background:linear-gradient(135deg,#07549a,#0879bd); color:white;
        border:0; border-radius:11px; min-height:48px; font-weight:700;
        box-shadow:0 5px 14px rgba(0,75,147,.16);
      }
      div.stButton > button[kind="primary"]:hover {
        background:linear-gradient(135deg,#003f7b,#056ba9); border:0;
        box-shadow:0 7px 18px rgba(0,75,147,.22);
      }
      .stDownloadButton button {
        border-radius:10px !important; border-color:#cbdced !important;
        color:#07549a !important; font-weight:700 !important;
      }
      [data-testid="stExpander"] { border:1px solid #e3eaf2; border-radius:12px; }
      .footer-brand {
        display:flex; align-items:center; gap:9px; color:#8290a0; font-size:.72rem;
        padding-top:1rem; border-top:1px solid var(--line); margin-top:2rem;
      }
      .footer-brand strong { color:#07549a; font-family:'Space Grotesk',sans-serif; font-size:1rem; }
      @media (max-width: 700px) {
        .hero h1 { font-size:2.1rem; }
        .topbar-right { display:none; }
        .section-hint { display:none; }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="topbar">
      <div class="brand-lockup">
        <img class="brand-logo" src="https://images.seeklogo.com/logo-png/44/1/baumer-logo-png_seeklogo-446989.png" alt="Baumer logo">
        <div class="brand-tagline">Passion for Sensors</div>
      </div>
      <div class="topbar-right">PROCESS SENSOR INTELLIGENCE &nbsp; / &nbsp; UK + IRELAND</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="hero">
      <div class="eyebrow"><span class="eyebrow-dot"></span> Sales enablement workspace</div>
      <h1>Battlecard Studio</h1>
      <p>Build clear, evidence-led product comparisons. Select a Baumer instrument, choose a competitor and generate a source-linked battlecard for your next customer conversation.</p>
      <div class="stats">
        <span class="stat-pill"><strong>{len(BAUMER_PRODUCTS)}</strong> Baumer product entries</span>
        <span class="stat-pill"><strong>{len(COMPETITOR_PRODUCTS)}</strong> competitor references</span>
        <span class="stat-pill"><strong>Evidence-led</strong> technical comparisons</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="section-heading"><span class="section-number">01</span><span class="section-title">Choose your products</span><span class="section-hint">Start with the Baumer instrument you are positioning</span></div>',
    unsafe_allow_html=True,
)

def product_category(product: dict) -> str:
    """Return a short, consistent category label for the product selector."""
    description = " ".join(
        str(product.get(field, ""))
        for field in ("category", "family", "name", "key")
    ).lower()

    categories = (
        ("Conductivity", ("conductivity", "combil yz", "combil yz".replace(" ", ""))),
        ("Temperature", ("temperature", "thermometer", "thermocouple", "itherm", "combit emp".replace(" ", ""))),
        ("Pressure", ("pressure", "pressostat", "combi press".replace(" ", ""))),
        ("Flow", ("flow", "flowmeter", "flow meter")),
        ("Force", ("force", "load cell", "strain")),
        ("Level", ("level", "liquiphant", "vegapoint", "vegapuls", "lmt", "lmh", "lmc")),
    )
    for category, terms in categories:
        if any(term in description for term in terms):
            return category
    if "bubble" in description or "liquid analysis" in description:
        return "Liquid analysis"
    return "Other"

baumer_keys = list(BAUMER_PRODUCTS)
baumer_labels = {
    key: f"{BAUMER_PRODUCTS[key]['name']}  ·  {product_category({**BAUMER_PRODUCTS[key], 'key': key}).upper()}"
    for key in baumer_keys
}
competitor_labels = {
    key: f"{COMPETITOR_PRODUCTS[key]['name']}  ·  {product_category({**COMPETITOR_PRODUCTS[key], 'key': key}).upper()}"
    for key in COMPETITOR_PRODUCTS
}

left_select, right_select = st.columns(2, gap="large")
with left_select:
    selected_baumer = st.selectbox(
        "BAUMER PRODUCT",
        options=baumer_keys,
        format_func=lambda key: baumer_labels[key],
    )

baumer_product = {**BAUMER_PRODUCTS[selected_baumer], "key": selected_baumer}
mapped_keys = [
    key for key in baumer_product.get("competitors", [])
    if key in COMPETITOR_PRODUCTS
]
other_keys = [key for key in COMPETITOR_PRODUCTS if key not in mapped_keys]
competitor_keys = mapped_keys + other_keys

with right_select:
    selected_competitor = st.selectbox(
        "COMPETITOR PRODUCT",
        options=competitor_keys,
        format_func=lambda key: competitor_labels[key]
        + ("  ·  mapped" if key in mapped_keys else "  ·  catalogue"),
    )

competitor_product = COMPETITOR_PRODUCTS[selected_competitor]
is_mapped = selected_competitor in mapped_keys

st.markdown(
    '<div class="section-heading"><span class="section-number">02</span><span class="section-title">Product overview</span><span class="section-hint">Check the selected models before generating</span></div>',
    unsafe_allow_html=True,
)

left_card, right_card = st.columns(2, gap="large")
with left_card:
    with st.container(border=True):
        st.markdown('<div class="product-kicker">Baumer instrument</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="product-name">{baumer_product["name"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="product-family">{baumer_product.get("family", "Product family")}</div>', unsafe_allow_html=True)
        if baumer_product.get("image"):
            st.image(baumer_product["image"], width=250)
        else:
            st.caption("Product photograph not yet sourced.")
        if baumer_product.get("image_source"):
            st.caption(f"Image: {baumer_product['image_source']}")
        st.markdown('<span class="mapped-chip">BAUMER PRODUCT</span>', unsafe_allow_html=True)

with right_card:
    with st.container(border=True):
        st.markdown('<div class="product-kicker">Selected competitor</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="product-name">{competitor_product["name"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="product-family">{competitor_product.get("family", "Product family")}</div>', unsafe_allow_html=True)
        if competitor_product.get("image"):
            st.image(competitor_product["image"], width=250)
        else:
            st.caption("Product photograph not yet sourced.")
        if competitor_product.get("image_source"):
            st.caption(f"Image: {competitor_product['image_source']}")
        st.markdown(
            '<span class="mapped-chip">MAPPED CANDIDATE</span>' if is_mapped
            else '<span class="unmapped-chip">ADDITIONAL CATALOGUE OPTION</span>',
            unsafe_allow_html=True,
        )

if not is_mapped:
    st.warning(
        "This competitor is not specifically mapped to the selected Baumer entry. "
        "Treat the comparison as exploratory and verify application fit."
    )

with st.expander("Source evidence and product notes"):
    left, right = st.columns(2)
    with left:
        st.markdown(f"**Baumer — {baumer_product['name']}**")
        st.write(baumer_product.get("evidence_status", "Evidence status not recorded"))
        if baumer_product.get("source_url"):
            st.markdown(f"[{baumer_product.get('source_label', 'Manufacturer source')}]({baumer_product['source_url']})")
    with right:
        st.markdown(f"**Competitor — {competitor_product['name']}**")
        st.write(competitor_product.get("evidence_status", "Evidence status not recorded"))
        if competitor_product.get("source_url"):
            st.markdown(f"[{competitor_product.get('source_label', 'Manufacturer source')}]({competitor_product['source_url']})")
    if competitor_product.get("comparison_note"):
        st.caption(f"Comparison note: {competitor_product['comparison_note']}")

st.markdown(
    '<div class="section-heading"><span class="section-number">03</span><span class="section-title">Generate your battlecard</span><span class="section-hint">HTML export · printable · source-linked</span></div>',
    unsafe_allow_html=True,
)

if st.button("Generate battlecard  →", type="primary", use_container_width=True):
    html = generate_html(baumer_product, competitor_product)
    safe_a = re.sub(r"[^A-Za-z0-9_-]+", "_", baumer_product["name"]).strip("_")
    safe_b = re.sub(r"[^A-Za-z0-9_-]+", "_", competitor_product["name"]).strip("_")
    st.session_state["battlecard_html"] = html
    st.session_state["battlecard_filename"] = f"Baumer_Battlecard_{safe_a}_vs_{safe_b}.html"

if "battlecard_html" in st.session_state:
    st.divider()
    st.subheader("Your battlecard is ready")
    st.download_button(
        "Download battlecard (HTML)",
        data=st.session_state["battlecard_html"].encode("utf-8"),
        file_name=st.session_state["battlecard_filename"],
        mime="text/html",
        use_container_width=True,
    )
    st.caption("Open the downloaded HTML file in your browser. Use Ctrl+P to print or save it as a PDF.")
    components.html(st.session_state["battlecard_html"], height=1150, scrolling=True)

st.markdown(
    f"""
    <div class="footer-brand">
      <img class="brand-logo" src="https://images.seeklogo.com/logo-png/44/1/baumer-logo-png_seeklogo-446989.png" alt="Baumer logo" style="width:145px">
      <span style="margin-left:auto"> {len(BAUMER_PRODUCTS)} Baumer · {len(COMPETITOR_PRODUCTS)} competitor entries</span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption("Sales preparation aid only. Confirm exact order code, current datasheet, process conditions and approval scope before making a technical commitment.")
