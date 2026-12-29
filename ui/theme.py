"""Static theme palettes; no untrusted CSS input."""
from pathlib import Path
import streamlit as st
PALETTE={"Dark":("#0F1419","#1A2129","#E6EDF3","#4A9EFF","#2E3A47"),
         "Light":("#F5F7FA","#FFFFFF","#172739","#145CAB","#D0D9E3")}
def inject_css(mode="Dark"):
    bg,panel,txt,accent,line=PALETTE[mode]
    css=(Path(__file__).resolve().parents[1]/"assets"/"styles.css").read_text(encoding="utf-8")
    variables=f":root{{--iz-bg:{bg};--iz-panel:{panel};--iz-text:{txt};--iz-accent:{accent};--iz-line:{line};}}"
    st.markdown(f"<style>{variables}{css}</style>",unsafe_allow_html=True)
