"""Streamlit interface for the Baumer Product Battlecard Generator."""

from __future__ import annotations

import re

import streamlit as st
import streamlit.components.v1 as components

from battlecard import generate_html, get_comparison_relationship
import products

# Keep the app compatible with cached/older catalogue revisions where the
# optional reverse-match defaults dictionary may not yet exist.
BAUMER_PRODUCTS = products.BAUMER_PRODUCTS
COMPETITOR_PRODUCTS = products.COMPETITOR_PRODUCTS
COMPETITOR_BAUMER_DEFAULTS = getattr(products, "COMPETITOR_BAUMER_DEFAULTS", {})
BAUMER_PRIMARY_MATCHES = getattr(products, "BAUMER_PRIMARY_MATCHES", {})


st.set_page_config(
    page_title="Baumer | Battlecard Studio",
    page_icon="🔷",
    layout="wide",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap');
      :root { --baumer-blue:#0045A5; --baumer-blue-dark:#003B86; --ink:#263746; --muted:#6F7E8C; --line:#E2E8EF; --pale-blue:#F3F7FB; --radius:14px; --radius-sm:10px; }
      html, body, [class*="css"], button, input, textarea, [data-baseweb] { font-family:'Montserrat', sans-serif !important; color:var(--ink); }
      .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background:#FFFFFF !important; }
      [data-testid="stHeader"] { border-bottom:0; }
      [data-testid="stToolbar"] { right:1rem; }
      .block-container { max-width:1120px; padding-top:1.15rem; padding-bottom:2.5rem; }
      .topbar { display:flex; align-items:center; justify-content:space-between; padding:.25rem 0 1rem; border-bottom:1px solid var(--line); margin-bottom:1.65rem; background:#FFFFFF; }
      .brand-lockup { display:flex; align-items:center; gap:16px; }
      .brand-logo { display:block; width:150px; height:auto; object-fit:contain; background:#FFFFFF; }
      .brand-tagline { color:#6F7E8C; font-size:.68rem; letter-spacing:.11em; text-transform:uppercase; }
      .topbar-right { color:#788795; font-size:.72rem; font-weight:600; letter-spacing:.09em; text-transform:uppercase; }
      .hero { padding:.1rem 0 1.15rem; }
      .eyebrow { color:var(--baumer-blue); font-size:.68rem; font-weight:700; letter-spacing:.13em; text-transform:uppercase; margin-bottom:.45rem; }
      .hero h1 { font-family:'Montserrat', sans-serif; font-size:2.15rem; line-height:1.15; letter-spacing:-.045em; color:var(--baumer-blue); font-weight:700; margin:0 0 .4rem; }
      .hero p { color:#687987; font-size:.94rem; margin:0; max-width:760px; line-height:1.55; }
      .stats { display:flex; gap:22px; flex-wrap:wrap; margin-top:.85rem; }
      .stat-pill { color:#71808D; font-size:.72rem; padding:0; border:0; background:transparent; }
      .stat-pill strong { color:var(--baumer-blue); margin-right:4px; font-weight:700; }
      .section-heading { display:flex; align-items:center; gap:10px; margin:1.45rem 0 .75rem; padding-bottom:.5rem; border-bottom:1px solid var(--line); }
      .section-number { color:var(--baumer-blue); font-size:.72rem; font-weight:700; letter-spacing:.06em; }
      .section-title { font-family:'Montserrat', sans-serif; font-size:1rem; font-weight:700; color:#263746; }
      .section-hint { color:#82909B; font-size:.72rem; margin-left:auto; }
      div[data-testid="stSelectbox"] label { color:#4E5F6D; font-size:.73rem; font-weight:700; letter-spacing:.04em; }
      div[data-testid="stSelectbox"] [data-baseweb="select"] > div { border:1px solid #D4DEE8; border-radius:var(--radius-sm); min-height:48px; box-shadow:0 1px 2px rgba(24,48,72,.025); background:#FFFFFF; transition:border-color .18s ease, box-shadow .18s ease; }
      div[data-testid="stSelectbox"] [data-baseweb="select"] > div:hover { border-color:#9FB4C9; }
      div[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within { border-color:var(--baumer-blue); box-shadow:0 0 0 3px rgba(0,69,165,.09); }
      div[data-testid="stCaptionContainer"] p { color:#7A8792; font-size:.72rem; }
      [data-testid="stToggle"] { padding-top:.55rem; }
      [data-testid="stToggle"] label,
      [data-testid="stToggle"] label p { color:var(--baumer-blue) !important; }
      [data-testid="stVerticalBlockBorderWrapper"] { border:1px solid #E2E8EF !important; border-radius:var(--radius) !important; box-shadow:0 5px 18px rgba(27,55,82,.045) !important; background:#FFFFFF !important; overflow:hidden; }
      [data-testid="stVerticalBlockBorderWrapper"] > div { border-radius:var(--radius) !important; }
      [data-testid="stExpander"] { border:1px solid #E2E8EF; border-radius:var(--radius-sm); background:#FFFFFF; overflow:hidden; }
      [data-testid="stExpander"] details { border-radius:var(--radius-sm); }
      [data-testid="stExpander"] summary { font-weight:600; }
      [data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] p { font-family:'Montserrat', sans-serif; }
      .product-kicker { color:#788795; text-transform:uppercase; letter-spacing:.11em; font-size:.64rem; font-weight:700; }
      .product-name { font-family:'Montserrat', sans-serif; color:var(--baumer-blue); font-size:1.08rem; font-weight:700; margin:.2rem 0 .1rem; letter-spacing:-.02em; }
      .product-family { color:#71808D; font-size:.76rem; }
      .mapped-chip, .unmapped-chip { display:inline-block; background:var(--pale-blue); color:var(--baumer-blue); border-radius:999px; padding:5px 10px; font-size:.63rem; font-weight:700; margin-top:.4rem; letter-spacing:.035em; }
      .unmapped-chip { background:#F3F4F5; color:#677582; }
      div.stButton > button[kind="primary"] { background:var(--baumer-blue); color:white; border:1px solid var(--baumer-blue); border-radius:var(--radius-sm); min-height:48px; font-weight:700; box-shadow:0 3px 9px rgba(0,69,165,.12); transition:transform .18s ease, box-shadow .18s ease, background .18s ease; }
      div.stButton > button[kind="primary"]:hover { background:var(--baumer-blue-dark); border-color:var(--baumer-blue-dark); box-shadow:0 5px 14px rgba(0,69,165,.18); transform:translateY(-1px); }
      .stDownloadButton button { border-radius:var(--radius-sm) !important; border-color:#B8C8D7 !important; color:var(--baumer-blue) !important; font-weight:700 !important; background:#FFFFFF !important; min-height:44px; }
      button[kind="secondary"], [data-testid="stDownloadButton"] button { border-radius:var(--radius-sm) !important; }
      .footer-brand { display:flex; align-items:center; gap:12px; color:#82909B; font-size:.7rem; padding-top:1rem; border-top:1px solid var(--line); margin-top:2rem; background:#FFFFFF; }
      .footer-brand strong { color:var(--baumer-blue); font-family:'Montserrat', sans-serif; font-size:.95rem; }
      @media (max-width:700px) { .hero h1 { font-size:1.8rem; } .topbar-right,.section-hint { display:none; } .brand-logo { width:125px; } }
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
      <div class="topbar-right">Process automation sensors &nbsp; / &nbsp; UK + Ireland</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="hero"><div class="eyebrow">Sales enablement workspace</div></div>', unsafe_allow_html=True)
title_col, toggle_col = st.columns([5, 2], gap="medium")
with title_col:
    st.markdown('<h1 style="font-family:Montserrat,sans-serif;font-size:2.15rem;line-height:1.15;letter-spacing:-.045em;color:#0045A5;font-weight:700;margin:0 0 .4rem">Product battlecard generator</h1>', unsafe_allow_html=True)
with toggle_col:
    competitor_first = st.toggle(
        "Competitor-first selection",
        value=False,
        key="competitor_first_mode",
        help="Switch this on to select a competitor first and automatically load its mapped Baumer equivalent.",
    )
st.markdown(
    f"""
    <div class="hero" style="padding-top:0">
      <p>Build clear, evidence-led comparisons between Baumer instruments and competitor products. Select the two products below to prepare a source-linked battlecard for your next customer conversation.</p>
      <div class="stats">
        <span class="stat-pill"><strong>{len(BAUMER_PRODUCTS)}</strong> Baumer product families</span>
        <span class="stat-pill"><strong>{len(COMPETITOR_PRODUCTS)}</strong> competitor references</span>
        <span class="stat-pill"><strong>Manufacturer-linked</strong> technical evidence</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="section-heading"><span class="section-number">01</span><span class="section-title">Choose your products</span><span class="section-hint">Select either a Baumer product or a competitor first</span></div>',
    unsafe_allow_html=True,
)

def product_category(product: dict) -> str:
    """Return a short, consistent category label for the product selector."""
    description = " ".join(
        str(product.get(field, ""))
        for field in ("category", "family", "name", "key")
    ).lower()

    categories = (
        ("Level", ("level", "liquiphant", "vegapoint", "vegapuls", "lmt", "lmh", "lmc")),
        ("Conductivity", ("conductivity", "combilyz")),
        ("Pressure", ("pressure", "pressostat", "combipress")),
        ("Flow", ("flow", "flowmeter", "flow meter")),
        ("Force", ("force", "load cell", "strain")),
        ("Temperature", ("temperature", "thermometer", "thermocouple", "itherm", "combitemp")),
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

# Build the reverse relationship once so either side can be the starting point.
baumer_by_competitor = {}
for baumer_key, product in BAUMER_PRODUCTS.items():
    for competitor_key in product.get("competitors", []):
        if competitor_key in COMPETITOR_PRODUCTS:
            baumer_by_competitor.setdefault(competitor_key, []).append(baumer_key)

def set_baumer_default_for_competitor() -> None:
    """When the competitor changes, reset Baumer to its mapped default."""
    competitor_key = st.session_state.get("competitor_first_competitor")
    mapped = baumer_by_competitor.get(competitor_key, [])
    preferred = COMPETITOR_BAUMER_DEFAULTS.get(competitor_key)
    if preferred in BAUMER_PRODUCTS:
        st.session_state["competitor_first_baumer"] = preferred
    elif mapped:
        st.session_state["competitor_first_baumer"] = mapped[0]


def set_competitor_default_for_baumer() -> None:
    """When the Baumer family changes, reset competitor to its mapped default."""
    baumer_key = st.session_state.get("baumer_first_product")
    mapped = [
        key for key in BAUMER_PRODUCTS.get(baumer_key, {}).get("competitors", [])
        if key in COMPETITOR_PRODUCTS
    ]
    preferred = BAUMER_PRIMARY_MATCHES.get(baumer_key)
    if preferred in mapped:
        st.session_state["baumer_first_competitor"] = preferred
    elif mapped:
        st.session_state["baumer_first_competitor"] = mapped[0]


left_select, right_select = st.columns(2, gap="large")
if competitor_first:
    with left_select:
        selected_competitor = st.selectbox(
            "COMPETITOR PRODUCT — SELECT FIRST",
            options=list(COMPETITOR_PRODUCTS),
            format_func=lambda key: competitor_labels[key],
            key="competitor_first_competitor",
            on_change=set_baumer_default_for_competitor,
        )

    automatically_mapped_baumer = baumer_by_competitor.get(selected_competitor, [])
    default_baumer = COMPETITOR_BAUMER_DEFAULTS.get(selected_competitor)
    if default_baumer not in BAUMER_PRODUCTS:
        default_baumer = automatically_mapped_baumer[0] if automatically_mapped_baumer else baumer_keys[0]
    if "competitor_first_baumer" not in st.session_state:
        st.session_state["competitor_first_baumer"] = default_baumer
    elif st.session_state["competitor_first_baumer"] not in baumer_keys:
        st.session_state["competitor_first_baumer"] = default_baumer

    with right_select:
        selected_baumer = st.selectbox(
            "BAUMER EQUIVALENT — CHANGE IF NEEDED",
            options=baumer_keys,
            format_func=lambda key: baumer_labels[key],
            key="competitor_first_baumer",
        )
else:
    with left_select:
        selected_baumer = st.selectbox(
            "BAUMER PRODUCT — SELECT FIRST",
            options=baumer_keys,
            format_func=lambda key: baumer_labels[key],
            key="baumer_first_product",
            on_change=set_competitor_default_for_baumer,
        )

    baumer_mapping = [
        key for key in BAUMER_PRODUCTS[selected_baumer].get("competitors", [])
        if key in COMPETITOR_PRODUCTS
    ]
    other_keys = [key for key in COMPETITOR_PRODUCTS if key not in baumer_mapping]
    competitor_keys = baumer_mapping + other_keys

    preferred_competitor = BAUMER_PRIMARY_MATCHES.get(selected_baumer)
    if "baumer_first_competitor" not in st.session_state or st.session_state["baumer_first_competitor"] not in competitor_keys:
        st.session_state["baumer_first_competitor"] = (
            preferred_competitor if preferred_competitor in baumer_mapping
            else baumer_mapping[0] if baumer_mapping else competitor_keys[0]
        )

    with right_select:
        selected_competitor = st.selectbox(
            "COMPETITOR PRODUCT — CHANGE IF NEEDED",
            options=competitor_keys,
            format_func=lambda key: competitor_labels[key]
            + ("  ·  mapped" if key in baumer_mapping else "  ·  catalogue"),
            key="baumer_first_competitor",
        )

is_mapped = selected_competitor in [
    key for key in BAUMER_PRODUCTS[selected_baumer].get("competitors", [])
    if key in COMPETITOR_PRODUCTS
]

baumer_product = {**BAUMER_PRODUCTS[selected_baumer], "key": selected_baumer}
competitor_product = {**COMPETITOR_PRODUCTS[selected_competitor], "key": selected_competitor}

comparison_relationship = get_comparison_relationship(baumer_product, competitor_product)

# Never leave a previous export available after either product selection changes.
selection_signature = (selected_baumer, selected_competitor)
if st.session_state.get("battlecard_selection_signature") != selection_signature:
    st.session_state.pop("battlecard_html", None)
    st.session_state.pop("battlecard_filename", None)
    st.session_state["battlecard_selection_signature"] = selection_signature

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
            st.image(baumer_product["image"], width=112)
        else:
            st.caption("Manufacturer image not yet verified.")
        if baumer_product.get("image_source"):
            st.caption(f"Image: {baumer_product['image_source']}")
        st.markdown('<span class="mapped-chip">BAUMER PRODUCT</span>', unsafe_allow_html=True)

with right_card:
    with st.container(border=True):
        st.markdown('<div class="product-kicker">Selected competitor</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="product-name">{competitor_product["name"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="product-family">{competitor_product.get("family", "Product family")}</div>', unsafe_allow_html=True)
        if competitor_product.get("image"):
            st.image(competitor_product["image"], width=112)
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

st.caption(f"Comparison relationship: {comparison_relationship}")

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
    st.session_state["battlecard_selection_signature"] = selection_signature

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
