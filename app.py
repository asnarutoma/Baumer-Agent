"""Streamlit interface for the Baumer Product Battlecard Generator."""

from __future__ import annotations

import re

import streamlit as st
import streamlit.components.v1 as components

from battlecard import generate_html
from products import BAUMER_PRODUCTS, COMPETITOR_PRODUCTS


st.set_page_config(
    page_title="Baumer Battlecard Generator",
    page_icon="📘",
    layout="wide",
)

st.markdown(
    """
    <style>
      .block-container {max-width: 1180px; padding-top: 2rem;}
      .main-title {color: #003366; font-size: 2.15rem; font-weight: 750; margin-bottom: .2rem;}
      .sub-title {color: #526273; margin-bottom: 1.5rem;}
      div.stButton > button[kind="primary"] {background: #003366; border-color: #003366;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="main-title">Baumer Product Battlecard Generator</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Evidence-led product comparisons for Baumer UK & Ireland</div>',
    unsafe_allow_html=True,
)

st.info(
    "Use this as a sales preparation aid, not as a substitute for checking the current "
    "manufacturer datasheet and exact article configuration."
)

baumer_keys = list(BAUMER_PRODUCTS)
baumer_labels = {
    key: f"{BAUMER_PRODUCTS[key]['name']} — {BAUMER_PRODUCTS[key]['family']}"
    for key in baumer_keys
}
selected_baumer = st.selectbox(
    "1. Choose a Baumer product",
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

st.caption(
    "Mapped candidates are shown first. Other catalogue products remain selectable, "
    "but may be adjacent alternatives rather than direct equivalents."
)
selected_competitor = st.selectbox(
    "2. Choose a competitor product",
    options=competitor_keys,
    format_func=lambda key: COMPETITOR_PRODUCTS[key]["name"]
    + ("  ·  mapped candidate" if key in mapped_keys else "  ·  additional catalogue option"),
)

competitor_product = COMPETITOR_PRODUCTS[selected_competitor]

# Product photography is shown in the selector view and carried into the exported
# HTML battlecard by battlecard.py. Missing imagery is disclosed rather than guessed.
image_left, image_right = st.columns(2)
with image_left:
    st.markdown(f"**{baumer_product['name']}**")
    if baumer_product.get("image"):
        st.image(baumer_product["image"], width=260)
        if baumer_product.get("image_source"):
            st.caption(f"Image: {baumer_product['image_source']}")
    else:
        st.caption("Product photograph not yet verified for this catalogue entry.")
with image_right:
    st.markdown(f"**{competitor_product['name']}**")
    if competitor_product.get("image"):
        st.image(competitor_product["image"], width=260)
        if competitor_product.get("image_source"):
            st.caption(f"Image: {competitor_product['image_source']}")
    else:
        st.caption("Product photograph not yet verified for this catalogue entry.")
if selected_competitor not in mapped_keys:
    st.warning(
        "This competitor is not specifically mapped to the selected Baumer entry. "
        "Treat the comparison as exploratory and verify application fit."
    )

with st.expander("Selected product evidence"):
    left, right = st.columns(2)
    with left:
        st.markdown(f"**Baumer: {baumer_product['name']}**")
        st.write(baumer_product.get("evidence_status", "Evidence status not recorded"))
        if baumer_product.get("source_url"):
            st.markdown(f"[{baumer_product.get('source_label', 'Manufacturer source')}]({baumer_product['source_url']})")
    with right:
        st.markdown(f"**Competitor: {competitor_product['name']}**")
        st.write(competitor_product.get("evidence_status", "Evidence status not recorded"))
        if competitor_product.get("source_url"):
            st.markdown(f"[{competitor_product.get('source_label', 'Manufacturer source')}]({competitor_product['source_url']})")

if st.button("Generate battlecard", type="primary", use_container_width=True):
    html = generate_html(baumer_product, competitor_product)
    safe_a = re.sub(r"[^A-Za-z0-9_-]+", "_", baumer_product["name"]).strip("_")
    safe_b = re.sub(r"[^A-Za-z0-9_-]+", "_", competitor_product["name"]).strip("_")
    st.session_state["battlecard_html"] = html
    st.session_state["battlecard_filename"] = f"Baumer_Battlecard_{safe_a}_vs_{safe_b}.html"

if "battlecard_html" in st.session_state:
    st.divider()
    st.subheader("Your battlecard")
    st.download_button(
        "Download battlecard (HTML)",
        data=st.session_state["battlecard_html"].encode("utf-8"),
        file_name=st.session_state["battlecard_filename"],
        mime="text/html",
        use_container_width=True,
    )
    st.caption("Open the downloaded HTML file in your browser. Use Ctrl+P to print or save it as a PDF.")
    components.html(st.session_state["battlecard_html"], height=1150, scrolling=True)

st.divider()
st.caption(
    f"Catalogue: {len(BAUMER_PRODUCTS)} Baumer entries · "
    f"{len(COMPETITOR_PRODUCTS)} competitor entries. "
    "Unknown values are not evidence of missing capability."
)
