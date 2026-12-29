import streamlit as st
from ui.pages import dashboard, analysis, steel, concrete, loads, detailing, lab, learning
PAGES = {"Dashboard":dashboard.render, "Analysis":analysis.render, "Steel":steel.render,
         "Concrete":concrete.render, "Loads":loads.render, "Detailing":detailing.render,
         "Lab":lab.render, "Learning":learning.render}
def render_sidebar():
    with st.sidebar:
        category=st.radio("Kategori",list(PAGES),key="preview_category")
        mode=st.radio("Tema",["Dark","Light"],horizontal=True,key="preview_theme")
    return category,mode
