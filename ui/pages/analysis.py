"""Refactored v2.2 analysis renderers; engineering functions unchanged."""
import streamlit as st
import pandas as pd
from brand import BRAND
from ui.components import add_result

def render_bangunan():
    from engine.design import solve_portal_2d, build_simple_portal
    st.markdown("### 🏢 Analisis Portal 2D")
    st.caption("Rangka kaku 2D dari gedung kantor/hunian sederhana.")

    col_in, col_out = st.columns([1, 1.5])
    with col_in:
        st.markdown("**Geometri**")
        n_bays = st.number_input("Jumlah bentang", 1, 6, 2, 1, key="bg_nbays")
        n_floors = st.number_input("Jumlah lantai", 1, 6, 2, 1, key="bg_nfloors")
        bay = st.number_input("Lebar bentang (m)", 3.0, 15.0, 6.0, 0.5, key="bg_bay")
        H_floor = st.number_input("Tinggi lantai (m)", 2.5, 6.0, 3.5, 0.25, key="bg_Hfloor")
        st.markdown("**Material & Penampang**")
        mat = st.selectbox("Mutu baja", ["BJ37", "BJ41", "BJ50"], index=1, key="bg_mat")
        beam_prof = st.selectbox("Balok WF", ["WF300x150x6.5x9", "WF400x200x8x13",
                                              "WF500x200x10x16"], index=1, key="bg_beam")
        col_prof = st.selectbox("Kolom H", ["H200x200x8x12", "H250x250x9x14",
                                            "H300x300x10x15"], index=1, key="bg_col")
        w_floor = st.number_input("Beban lantai (kN/m)", 1.0, 60.0, 15.0, 1.0, key="bg_wfloor")

    with col_out:
        with st.spinner("Menghitung portal..."):
            try:
                nodes, elements = build_simple_portal(
                    int(n_bays), int(n_floors),
                    float(bay), float(H_floor),
                    beam_prof, col_prof, mat, float(w_floor))
                result = solve_portal_2d(nodes, elements)
                st.success(f"✅ {result.message}")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("M max", f"{result.max_M_kNm:.1f} kN·m")
                m2.metric("V max", f"{result.max_V_kN:.1f} kN")
                m3.metric("N max", f"{result.max_N_kN:.1f} kN")
                m4.metric("δ max", f"{result.max_disp_mm:.1f} mm")
                st.info(
                    f"**Total node:** {result.n_nodes}, "
                    f"**elemen:** {result.n_elements}\n\n"
                    f"**M max** adalah keluaran analisis; "
                    f"**N max** bukan pemeriksaan kapasitas kolom."
                )
                with st.expander("🔬 Reaksi tumpuan"):
                    st.json(result.reactions)
            except Exception as e:
                st.error(f"Error: {e}")

def render():
    render_bangunan()
