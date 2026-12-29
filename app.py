"""Compatibility entrypoint retaining all v2.2 tabs and widget keys."""
import streamlit as st
from brand import BRAND
from ui.components import initialize,splash,project_sidebar,render_exports
from ui.pages.analysis import render_bangunan
from ui.pages.steel import render_beam, render_truss, render_kolom_baja
from ui.pages.concrete import render_beton
from ui.pages.lab import render_whatif, render_options, render_compare
from ui.pages.learning import render_intuition, render_tutorial, render_about
st.set_page_config(page_title="ZARCHSTRUC — Making Structural Engineering Simpler",page_icon="🏗️",layout="wide")
initialize()
splash()
project,designer,export_area=project_sidebar()
st.title(f"🏗️ {BRAND.product_name}")
st.warning("v5.0-A Preview · Engine v2.2. Hasil OK hanya cek terbatas, bukan bukti kelayakan desain konstruksi.")
st.markdown(f"*{BRAND.subtitle}*  \n**{BRAND.product_tagline}**")


tab_bangunan, tab_beam, tab_truss, tab_beton, tab_kolom_baja, tab_whatif, tab_intuition, tab_options, tab_compare, tab_tutorial, tab_about = st.tabs([
    "🏢 Bangunan", "🔷 Baja — Balok", "🔺 Baja — Truss", "🔶 Beton",
    "🏛️ Kolom Baja", "🧪 What-If", "💡 Aturan Praktis",
    "🎯 Pilihan Desain", "⚖️ Banding Material",
    "📚 Tutorial", "ℹ️ Tentang"
])
with tab_bangunan:
    render_bangunan()
with tab_beam:
    render_beam()
with tab_truss:
    render_truss()
with tab_beton:
    render_beton()
with tab_kolom_baja:
    render_kolom_baja()
with tab_whatif:
    render_whatif()
with tab_intuition:
    render_intuition()
with tab_options:
    render_options()
with tab_compare:
    render_compare()
with tab_tutorial:
    render_tutorial()
with tab_about:
    render_about()
render_exports(project,designer,export_area)
