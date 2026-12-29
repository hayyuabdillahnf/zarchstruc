"""Refactored v2.2 concrete renderers; engineering functions unchanged."""
import streamlit as st
import pandas as pd
from brand import BRAND
from ui.components import add_result
from ui.pages.loads import render_gravity

def render_beton():
    from engine.design import (
        design_beam_flexure, design_beam_shear,
        ShearInput, ColumnInput, design_column,
        FlexureInputRC,
    )
    from engine.drawing.streamlit_viz import (
        draw_beam_with_load, draw_moment_diagram, draw_rc_beam_section,
    )

    st.subheader("🔶 Desain Balok & Kolom Beton (SNI 2847:2019)")
    sub1, sub2 = st.tabs(["🔹 Balok", "🔸 Kolom"])

    with sub1:
        ci, co = st.columns([1, 1.3])
        with ci:
            L_rc = st.slider("Bentang (m)", 3.0, 12.0, 6.0, 0.5, key="rc_L")
            b_rc = st.number_input("Lebar b (mm)", 150, 600, 300, 50, key="rc_b")
            h_rc = st.number_input("Tinggi h (mm)", 250, 1000, 500, 50, key="rc_h")
            fc_rc = st.selectbox("f'c (MPa)", [20, 25, 30, 35, 40], index=1, key="rc_fc")
            fy_rc = st.selectbox("fy (MPa)", [400, 420, 500], index=0, key="rc_fy")
            cover_rc = st.number_input("Selimut (mm)", 20, 60, 40, 5, key="rc_cov")
            w_rc = st.number_input("Beban ult (kN/m)", 1.0, 100.0, 25.0, 1.0, key="rc_w")
        with co:
            Mu_rc = w_rc * L_rc**2 / 8
            Vu_rc = w_rc * L_rc / 2
            with st.spinner("Mendesain..."):
                flex = design_beam_flexure(FlexureInputRC(b_rc, h_rc, fc_rc, fy_rc, Mu_rc, cover_rc, 10, 22))
                shear = design_beam_shear(ShearInput(b_rc, h_rc, fc_rc, fy_rc, Vu_rc, flex.d_mm, 10, 2)) if flex.d_mm > 0 else None
            ok = flex.status == 'OK' and shear is not None and shear.status == 'OK'
            bars_text = f"{flex.bars['n']}D{flex.bars['d']}" if ok and flex.bars else "Tidak tersedia"
            links_text = f"D10-{int(shear.s_used_mm)}" if ok else "Tidak tersedia"
            if ok:
                st.success(f"OK (preliminary) — {bars_text} + {links_text}")
            else:
                st.error(f"NG — {flex.message}; {shear.message if shear is not None else 'Geser belum dihitung'}")
            m1, m2, m3 = st.columns(3)
            m1.metric("Mu", f"{Mu_rc:.1f}")
            m2.metric("φMn", f"{flex.phiMn_kNm:.1f}")
            m3.metric("Vu", f"{Vu_rc:.1f}")
            st.markdown(draw_beam_with_load(L_rc, w_rc, f"Balok {int(b_rc)}x{int(h_rc)}"),
                        unsafe_allow_html=True)
            if ok:
                st.markdown(draw_rc_beam_section(
                    b_rc, h_rc, flex.bars['n'], flex.bars['d'],
                    flex.bars['n'], flex.bars['d'], 10, cover_rc,
                    title=f"Skema preliminary {int(b_rc)}x{int(h_rc)} — {bars_text}"),
                    unsafe_allow_html=True)
            else:
                st.caption("Skema tulangan tidak ditampilkan karena pemeriksaan belum memenuhi.")
            # Replace the current RC result instead of retaining a stale OK when dimensions change.
            st.session_state['results'] = [r for r in st.session_state['results'] if r.get('type') != 'beam_rc']
            add_result({
                'type': 'beam_rc', 'title': f'Balok Beton {int(b_rc)}×{int(h_rc)}',
                'inputs': {'Bentang': L_rc, "f'c": fc_rc, 'fy': fy_rc, 'Beban': w_rc},
                'outputs': {'Tulangan': bars_text, 'Sengkang': links_text,
                            'φMn': f'{flex.phiMn_kNm:.1f}', 'φVn': f'{shear.phiVn_kN:.1f}' if shear else 'Tidak tersedia'},
                'status': 'OK' if ok else 'NG',
                'explanation': f"{flex.message}; {shear.message if shear else 'Geser belum dihitung'}",
            })
        render_gravity(L_rc,b_rc,h_rc,fc_rc,fy_rc,cover_rc)
    with sub2:
        ci, co = st.columns([1, 1.3])
        with ci:
            bc = st.number_input("Lebar (mm)", 200, 800, 400, 50, key="col_b")
            hc = st.number_input("Tinggi (mm)", 200, 800, 400, 50, key="col_h")
            fcc = st.selectbox("f'c", [20, 25, 30, 35, 40], index=1, key="col_fc")
            fyc = st.selectbox("fy", [400, 420, 500], index=0, key="col_fy")
            nb = st.selectbox("Jumlah tulangan", [4, 6, 8, 10, 12], index=1, key="col_nb")
            db = st.selectbox("Diameter (mm)", [16, 19, 22, 25], index=1, key="col_db")
            Puc = st.number_input("Pu (kN)", 50.0, 5000.0, 500.0, 50.0, key="col_pu")
            Muc = st.number_input("Mu (kN·m)", 0.0, 500.0, 50.0, 5.0, key="col_mu")
        with co:
            with st.spinner("Mendesain..."):
                col = design_column(ColumnInput(bc, hc, fcc, fyc, nb, db, 40, 10, 'tied', Puc, Muc))
            if col.status == 'OK':
                st.success(f"✅ PASS terbatas — {nb}D{db}, ρ={col.rho_total*100:.2f}%")
            else:
                st.error(f"❌ NG — {col.message}")
            m1, m2, m3 = st.columns(3)
            m1.metric("Pu", f"{Puc:.0f}")
            m2.metric("Mu", f"{Muc:.0f}")
            m3.metric("ρ", f"{col.rho_total*100:.2f}%")
            add_result({
                'type': 'column_rc', 'title': f'Kolom {int(bc)}×{int(hc)}',
                'inputs': {'b': bc, 'h': hc, 'f\'c': fcc, 'fy': fyc,
                           'Tul': f'{nb}D{db}', 'Pu': Puc, 'Mu': Muc},
                'outputs': {'ρ': f'{col.rho_total*100:.2f}%',
                            'φPn_max': f'{col.phiPn_max_kN:.1f}',
                            'φMn @Pu': f'{col.phiMn_capacity_kNm:.1f}'},
                'status': col.status, 'explanation': col.message,
            })

def render():
    render_beton()
