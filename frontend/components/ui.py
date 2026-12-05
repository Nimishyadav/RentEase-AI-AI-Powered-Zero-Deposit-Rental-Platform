"""Reusable Streamlit presentation helpers."""
import streamlit as st

def metric_card(label: str, value: str, note: str = ""):
    st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-label">{note}</div></div>', unsafe_allow_html=True)

def money(amount: float) -> str: return f"₹{amount:,.0f}"

def property_card(prop: dict, key: str):
    with st.container(border=False):
        image = prop.get("image_url") or "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=85"
        st.markdown(f'<div class="property"><img src="{image}"/><div class="property-body"><div class="property-title">{prop["title"]}</div><div class="property-meta">{prop["location"]} &nbsp;·&nbsp; {prop["bedrooms"]} bed &nbsp;·&nbsp; {prop.get("property_type","Home")}</div><div class="property-rent">{money(prop["rent"])} <span style="font-size:12px;color:#718096;font-weight:500">/ month</span></div><p style="color:#64748b;font-size:13px;line-height:1.5">{prop["description"][:130]}…</p><div style="color:#52657b;font-size:12px">✦ {prop.get("amenities","")}</div></div></div>', unsafe_allow_html=True)
        if st.button("View details", key=f"detail_{key}", use_container_width=True): st.session_state.selected_property = prop
