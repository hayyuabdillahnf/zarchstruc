import streamlit as st
from brand import BRAND
def render():
    st.header("Dashboard")
    st.markdown(BRAND.subtitle)
    a,b,c=st.columns(3)
    a.metric("Engine baseline","v2.2")
    b.metric("Kategori","8")
    c.metric("Hasil sesi",len(st.session_state.get("results",[])))
    st.info("Pilih kategori di sidebar. Modul yang belum memiliki source terverifikasi tidak diaktifkan.")
    st.markdown("### Cakupan saat ini")
    st.write("Portal elastis 2D, baja, truss, beton, beban D/L, skema tulangan, eksplorasi desain dan pembelajaran.")
    st.caption("Preview pembelajaran; tidak untuk konstruksi.")
