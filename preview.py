"""ZARCHSTRUC v5.0-A partial integration candidate; new UI, engine v2.2."""
import streamlit as st
from brand import BRAND
from ui.components import initialize,splash,project_sidebar,render_exports
from ui.navigation import PAGES,render_sidebar
from ui.theme import inject_css
from pathlib import Path
st.set_page_config(page_title="ZARCHSTRUC v5.0-A Preview",page_icon="🏗️",layout="wide")
st.warning("Public Preview — untuk pembelajaran, bukan untuk konstruksi. Hasil PASS hanya pemeriksaan terbatas; fitur dan pemeriksaan standar belum lengkap.")
initialize()
splash()
category,mode=render_sidebar()
inject_css(mode)
with st.sidebar:
    st.image(str(Path(__file__).resolve().parent/"assets"/"logo.svg"),width=200)
project,designer,export_area=project_sidebar()
st.title("ZARCHSTRUC")
st.caption("v5.0-A Preview · IZENTH LAB · Engine v2.2")
PAGES[category]()
render_exports(project,designer,export_area)
