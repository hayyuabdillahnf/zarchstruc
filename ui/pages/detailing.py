"""Reuse the existing educational RC section visualization."""
import streamlit as st
from ui.pages.concrete import render_beton
def render():
    st.header("Detailing — skema balok beton")
    st.info("Skema penampang existing. Belum BBS, detailing seismik, panjang penyaluran lengkap atau DXF.")
    render_beton()
