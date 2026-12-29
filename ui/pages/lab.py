"""Refactored v2.2 lab renderers; engineering functions unchanged."""
import streamlit as st
import pandas as pd
from brand import BRAND
from ui.components import add_result

def render_whatif():
    from engine.design import analyze_sensitivity, sweep_around
    from engine.design import find_lightest_beam_flexure as flb

    st.markdown("### 🧪 What-If Lab")
    st.caption("Geser parameter → lihat dampak ke semua hasil.")
    ci, co = st.columns([1, 1.5])
    with ci:
        wi_L = st.slider("Bentang (m)", 10.0, 30.0, 24.0, 1.0, key="wi_L")
        wi_w = st.number_input("Beban (kN/m)", 5.0, 40.0, 15.0, 1.0, key="wi_w")
        wi_g = st.selectbox("Mutu baja", ["BJ37", "BJ41", "BJ50"], index=1, key="wi_grade")
        wi_p = st.selectbox("Parameter sweep", ["bentang", "beban"], key="wi_param")
    with co:
        if wi_p == 'bentang':
            def func(x):
                Mu = wi_w * x**2 / 8
                name, res = flb(Mu, wi_g, x * 1000, 'WF')
                if res is None:
                    return {'primary': 9999, 'secondary': 9999, 'status': 'NG'}
                return {'primary': res.delta_mm, 'secondary': res.phi_Mn_kNm, 'status': res.status}
            base = wi_L
            sweep = sweep_around(wi_L, 9, 0.4)
            pn = 'Bentang'
        else:
            def func(x):
                Mu = x * wi_L**2 / 8
                name, res = flb(Mu, wi_g, wi_L * 1000, 'WF')
                if res is None:
                    return {'primary': 9999, 'secondary': 9999, 'status': 'NG'}
                return {'primary': res.delta_mm, 'secondary': res.phi_Mn_kNm, 'status': res.status}
            base = wi_w
            sweep = sweep_around(wi_w, 9, 0.5)
            pn = 'Beban'
        with st.spinner("Menghitung..."):
            wif = analyze_sensitivity(func, pn, '', base, sweep)
        if wif.points:
            st.info(f"**Insight:** {wif.insight}")
            try:
                import pandas as pd
                df = pd.DataFrame({
                    pn: [p.x_value for p in wif.points],
                    'Defleksi': [p.y_primary for p in wif.points],
                    'φMn': [p.y_secondary for p in wif.points],
                }).set_index(pn)
                st.line_chart(df, height=250)
            except Exception:
                pass
            st.success(f"**Rekomendasi:** {wif.recommendation}")


def render_options():
    from engine.design import generate_truss_options, generate_beam_options
    st.markdown("### 🎯 Pilihan Desain")
    st.caption("Arsitek butuh spektrum pilihan, bukan satu jawaban.")
    ci, co = st.columns([1, 2])
    with ci:
        opt_el = st.selectbox("Elemen", ["truss", "beam_steel"],
                              format_func=lambda x: {
                                  'truss': '🔺 Truss Baja',
                                  'beam_steel': '🔷 Balok Baja'}[x],
                              key="opt_element")
        opt_L = st.slider("Bentang (m)", 8.0, 40.0, 24.0, 1.0, key="opt_L")
        opt_w = st.number_input("Beban (kN/m)", 5.0, 50.0, 15.0, 1.0, key="opt_w")
        opt_g = st.selectbox("Mutu", ["BJ37", "BJ41", "BJ50"], index=1, key="opt_grade")
        opt_H = st.slider("Tinggi ref (m)", 1.5, 8.0, 3.0, 0.25, key="opt_H") if opt_el == 'truss' else None
    with co:
        with st.spinner("Menghitung pilihan..."):
            if opt_el == 'truss':
                opts = generate_truss_options(opt_L, opt_w, opt_g, opt_H)
            else:
                opts = generate_beam_options(opt_L, opt_w, opt_g)
        if not opts.options:
            st.error(opts.recommendation)
        else:
            st.info(opts.recommendation)
            cols = st.columns(len(opts.options))
            for col, o in zip(cols, opts.options):
                with col:
                    st.markdown(f"### {o.icon} {o.label}")
                    st.caption(f"*{o.tagline}*")
                    if o.truss_type:
                        st.markdown(f"**Tipe:** {o.truss_type.upper()}")
                    st.markdown(f"**Profil:** `{o.profile}`")
                    st.markdown(f"**Tinggi:** {o.height_m:.2f} m")
                    st.metric("Total baja", f"{o.total_steel_kg:.0f} kg")
                    st.metric("Defleksi", f"{o.deflection_mm:.1f} mm",
                              f"L/{o.L_over_delta:.0f}")
                    st.markdown("**✅ Kelebihan:**")
                    for p in o.pros:
                        st.markdown(f"- {p}")
                    st.markdown("**⚠️ Kekurangan:**")
                    for c in o.cons:
                        st.markdown(f"- {c}")
                    st.caption(f"Cocok: *{o.best_for}*")
            st.divider()
            import pandas as pd
            rows = [{'Opsi': f"{o.icon} {o.label}",
                     'Profil': o.profile,
                     'Tinggi': f"{o.height_m:.2f}",
                     'Baja (kg)': f"{o.total_steel_kg:.0f}",
                     'δ (mm)': f"{o.deflection_mm:.1f}",
                     'Status': o.status} for o in opts.options]
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def render_compare():
    from engine.design import compare_baja_vs_beton
    st.markdown("### ⚖️ Banding Material — Baja vs Beton")
    ci, co = st.columns([1, 2.5])
    with ci:
        cL = st.slider("Bentang (m)", 6.0, 30.0, 12.0, 1.0, key="cmp_L")
        cw = st.number_input("Beban (kN/m)", 5.0, 40.0, 15.0, 1.0, key="cmp_w")
        cg = st.selectbox("Mutu baja", ["BJ37", "BJ41", "BJ50"], index=1, key="cmp_grade")
        cfc = st.selectbox("f'c", [20, 25, 30, 35], index=1, key="cmp_fc")
    with co:
        with st.spinner("Membandingkan..."):
            try:
                cmp = compare_baja_vs_beton(cL, cw, cg, cfc)
            except Exception as e:
                st.error(f"Error: {e}")
                cmp = None
        if cmp:
            st.info(cmp.recommendation_general)
            cb, cbet = st.columns(2)
            with cb:
                st.markdown("### 🔷 BAJA")
                if cmp.baja:
                    b = cmp.baja
                    st.markdown(f"**{b.subtype}** — `{b.profile}`")
                    m1, m2 = st.columns(2)
                    m1.metric("Berat", f"{b.weight_kg:.0f} kg")
                    m2.metric("Biaya", f"Rp {b.est_cost_juta:.1f} jt")
                    m3, m4 = st.columns(2)
                    m3.metric("Defleksi", f"{b.deflection_mm:.1f} mm")
                    m4.metric("Waktu", f"{b.construction_time_days} hari")
                    st.caption(f"Estetika: {'⭐'*b.aesthetic_score}")
            with cbet:
                st.markdown("### 🔶 BETON")
                if cmp.beton:
                    b = cmp.beton
                    st.markdown(f"**{b.subtype}** — `{b.profile}`")
                    m1, m2 = st.columns(2)
                    m1.metric("Berat", f"{b.weight_kg:.0f} kg")
                    m2.metric("Biaya", f"Rp {b.est_cost_juta:.1f} jt")
                    m3, m4 = st.columns(2)
                    m3.metric("Defleksi", f"{b.deflection_mm:.1f} mm")
                    m4.metric("Waktu", f"{b.construction_time_days} hari")
                    st.caption(f"Estetika: {'⭐'*b.aesthetic_score}")

def render():
    tabs=st.tabs(["What-If","Pilihan Desain","Banding Material"])
    with tabs[0]:
        render_whatif()
    with tabs[1]:
        render_options()
    with tabs[2]:
        render_compare()
