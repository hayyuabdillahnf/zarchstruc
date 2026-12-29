"""Refactored v2.2 learning renderers; engineering functions unchanged."""
import streamlit as st
import pandas as pd
from brand import BRAND
from ui.components import add_result

def render_intuition():
    from engine.design import rule_of_thumb
    st.markdown("### 💡 Aturan Praktis")
    st.caption("Rule of thumb — orientasi awal.")
    ci, co = st.columns([1, 1.5])
    with ci:
        rot_el = st.selectbox("Elemen", ["truss", "beam_steel", "beam_rc", "column_steel"],
                              format_func=lambda x: {
                                  'truss': '🔺 Truss Baja',
                                  'beam_steel': '🔷 Balok Baja',
                                  'beam_rc': '🔶 Balok Beton',
                                  'column_steel': '🏛️ Kolom Baja'}[x],
                              key="rot_element")
        if rot_el == 'column_steel':
            rot_span = st.slider("Tinggi (m)", 2.0, 12.0, 4.0, 0.5, key="rot_height")
            rot_load = st.number_input("Beban (kN)", 100, 5000, 500, 50, key="rot_load")
        else:
            rot_span = st.slider("Bentang (m)", 3.0, 40.0, 15.0, 1.0, key="rot_span")
            rot_load = 500
        rot_mat = st.selectbox("Material", ["BJ37", "BJ41", "BJ50", "K-300"],
                               index=1, key="rot_material")
    with co:
        r = rule_of_thumb(rot_el, rot_span, material=rot_mat, load_kN=rot_load)
        m1, m2, m3 = st.columns(3)
        m1.metric("Tinggi ideal", f"{r.height_ideal_m:.2f} m", r.height_ratio)
        m2.metric("Profil tipikal", r.profile_hint)
        m3.metric("Estimasi", f"{r.est_weight_kg:.0f} kg", f"Rp {r.est_cost_juta:.1f} jt")
        st.warning(f"**{r.controls.upper()}** — {r.warning}")
        st.info(f"💡 {r.tip}")


def render_tutorial():
    from engine.design import TUTORIAL_CASES
    st.markdown("### 📚 Kasus Contoh — Panduan untuk Mahasiswa")
    st.caption("Pilih kasus, ikuti langkahnya, lihat hasilnya.")

    case_key = st.selectbox(
        "Pilih kasus",
        list(TUTORIAL_CASES.keys()),
        format_func=lambda k: TUTORIAL_CASES[k]['title'],
        key="tutorial_case",
    )
    case = TUTORIAL_CASES[case_key]

    st.markdown(f"#### {case['title']}")
    st.markdown(case['description'])
    st.divider()
    st.markdown("**📋 Langkah-langkah:**")
    for step in case['steps']:
        st.markdown(f"- {step}")
    st.divider()
    st.info("💡 **Tips:** " + " ".join(case['tips']))


def render_about():
    st.markdown("### Tentang ZARCHSTRUC")
    st.code(BRAND.splash_text(), language=None)
    st.divider()
    st.markdown(f"""
    **Filosofi:**
    - 📖 Bahasa manusiawi — bukan rumus mentah
    - 🎯 Referensi SNI — pemeriksaan terbatas
    - 💡 Rule of thumb — orientasi awal
    - 🧪 What-if — sebab-akibat struktural
    - 🎯 Pilihan desain — spektrum trade-off
    - ⚖️ Banding material — baja vs beton

    **Standar:**
    - Baja: **SNI 1729:2020**
    - Beton: **SNI 2847:2019**

    **Batasan:**
    - Analisis elastis linier 2D
    - Belum 3D, belum P-Δ
    - **Untuk penggunaan konstruksi:** diperlukan review insinyur struktur
    """)

def render():
    tabs=st.tabs(["Aturan Praktis","Tutorial","Tentang"])
    with tabs[0]:
        render_intuition()
    with tabs[1]:
        render_tutorial()
    with tabs[2]:
        render_about()
