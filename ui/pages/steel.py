"""Refactored v2.2 steel renderers; engineering functions unchanged."""
import streamlit as st
import pandas as pd
from brand import BRAND
from ui.components import add_result

def render_beam():
    from engine.design import (
        design_flexure, FlexureInput,
        find_lightest_beam_flexure, list_profiles,
    )
    from engine.design.steel_profiles_ext import ALL_EXTRA_PROFILES
    from engine.drawing.streamlit_viz import draw_beam_with_load, draw_moment_diagram

    pb = st.session_state.get('preset_beam', None)
    dL = pb['L'] if pb else 24.0
    dw = pb['w'] if pb else 15.0
    dg = pb['grade'] if pb else 'BJ37'
    db = pb['bracing'] if pb else 24.0

    col_in, col_out = st.columns([1, 1.3])
    with col_in:
        st.subheader("🔧 Input Desain")
        L = st.slider("Bentang (m)", 6.0, 40.0, float(dL), 0.5, key="beam_L")
        w = st.number_input("Beban merata ultimit (kN/m)", 1.0, 50.0, float(dw), 0.5, key="beam_w")
        w_service = st.number_input("Beban merata layan (kN/m)", 0.0, 100.0, float(dw), 0.5, key="beam_w_service")
        st.caption("Isi beban layan independen; default hanya contoh.")
        grade = st.selectbox("Mutu baja", ["BJ37", "BJ41", "BJ50", "A992"],
                             index=["BJ37", "BJ41", "BJ50", "A992"].index(dg),
                             key="beam_grade")
        bracing = st.slider("Jarak bracing (m)", 1.0, 40.0, float(db), 0.5, key="beam_bracing")
        Cb = st.slider("Cb", 1.0, 2.0, 1.0, 0.05, key="beam_cb")
        st.divider()
        mode = st.radio("Mode", ["🤖 Auto", "🔍 Cek profil tertentu"],
                        horizontal=True, key="beam_mode")
        profile_manual = None
        if mode == "🔍 Cek profil tertentu":
            all_names = list_profiles() + list(ALL_EXTRA_PROFILES.keys())
            profile_manual = st.selectbox("Pilih profil", all_names, key="beam_profile")

    with col_out:
        st.subheader("📊 Hasil")
        Mu = w * L**2 / 8
        if bracing > L:
            name, res = None, None
            st.error("Jarak bracing tidak boleh melebihi bentang.")
        elif mode.startswith("🤖"):
            with st.spinner("Mencari profil..."):
                name, res = find_lightest_beam_flexure(Mu, grade, bracing * 1000, 'WF', span_mm=L*1000, w_service_kN_per_m=w_service, Cb=Cb)
        else:
            res = design_flexure(FlexureInput(profile_manual, grade, Mu, bracing * 1000, Cb, span_mm=L*1000, w_service_kN_per_m=w_service))
            name = profile_manual

        if res is None:
            st.error("Tidak ada profil yang memenuhi.")
        else:
            if res.status == "OK":
                st.success(f"✅ **PASS terbatas** — pakai **{name}**")
            else:
                st.error(f"❌ **NG** — {res.message}")
            m1, m2, m3 = st.columns(3)
            m1.metric("Mu", f"{Mu:.1f} kN·m")
            m2.metric("φMn", f"{res.phi_Mn_kNm:.1f} kN·m")
            m3.metric("Defleksi", f"{res.delta_mm:.1f} mm",
                      f"L/{res.L_over_delta:.0f} {'✓' if res.delta_ok else '✗'}")
            st.divider()
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(draw_beam_with_load(L, w, name), unsafe_allow_html=True)
            with c2:
                st.markdown(draw_moment_diagram(L, Mu), unsafe_allow_html=True)
            st.code(res.explanation, language=None)
            add_result({
                'type': 'beam', 'title': f'Balok Baja — {name}',
                'inputs': {'Bentang': L, 'Beban ultimit': w, 'Beban layan': w_service, 'Bracing': bracing, 'Mutu': grade},
                'outputs': {'Profil': name, 'Mu': f'{Mu:.1f}',
                            'φMn': f'{res.phi_Mn_kNm:.1f}',
                            'Defleksi': f'{res.delta_mm:.1f} mm'},
                'status': res.status, 'explanation': res.explanation,
            })


def render_truss():
    from engine.design import design_truss, TrussInput, generate_truss
    from engine.design.steel_truss import (
        distribute_load_top_chord, solve_truss_2d, _get_profile_any,
    )
    from engine.drawing.streamlit_viz import draw_truss_diagram

    pt = st.session_state.get('preset_truss', None)
    dtt = pt['type'] if pt else 'pratt'
    dLt = pt['L'] if pt else 24.0
    dHt = pt['H'] if pt else 3.0
    dnp = pt['n_panels'] if pt else 8
    dwt = pt['w'] if pt else 15.0
    dgt = pt['grade'] if pt else 'BJ37'
    dpt = pt['profile'] if pt else 'SHS'

    col_in, col_out = st.columns([1, 1.5])
    with col_in:
        st.subheader("🔧 Input Truss")
        ttypes = ["pratt", "howe", "warren"]
        tt = st.selectbox("Tipe", ttypes, index=ttypes.index(dtt),
                          format_func=lambda x: {
                              'pratt': 'Pratt — efisien',
                              'howe': 'Howe — diagonal tekan',
                              'warren': 'Warren — zigzag'}[x],
                          key="truss_type")
        L_t = st.slider("Bentang (m)", 8.0, 60.0, float(dLt), 1.0, key="truss_L")
        H_t = st.slider("Tinggi (m)", 1.5, 10.0, float(dHt), 0.25, key="truss_H")
        n_panels = st.slider("Panel", 4, 20, int(dnp), 1, key="truss_panels")
        w_t = st.number_input("Beban (kN/m)", 1.0, 100.0, float(dwt), 0.5, key="truss_w")
        grades_list = ["BJ37", "BJ41", "BJ50", "A992"]
        grade_t = st.selectbox("Mutu", grades_list, index=grades_list.index(dgt),
                               key="truss_grade")
        prof_list = ["SHS", "RHS", "WF", "H"]
        ptype = st.selectbox("Tipe profil", prof_list, index=prof_list.index(dpt),
                             key="truss_profile_type")
        st.divider()
        compare_mode = st.checkbox("📊 Bandingkan semua tipe", value=False,
                                   key="truss_compare")

    with col_out:
        st.subheader("📊 Hasil")
        if not compare_mode:
            with st.spinner("Mendesain..."):
                try:
                    tr = design_truss(TrussInput(L_t, H_t, n_panels, tt, grade_t, w_t, ptype))
                except Exception as e:
                    st.error(f"Error: {e}")
                    tr = None
            if tr:
                if tr.status == 'OK':
                    st.success(f"✅ **PASS terbatas** — pakai **{tr.final_profile}**")
                else:
                    st.error(f"❌ **NG** — {tr.message}")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Tarik", f"{tr.max_tension_kN:.1f} kN")
                m2.metric("Tekan", f"{tr.max_compression_kN:.1f} kN")
                m3.metric("Defleksi", f"{tr.max_deflection_mm:.1f} mm",
                          f"L/{tr.L_over_delta:.0f}")
                m4.metric("Total baja", f"{tr.total_steel_kg:.0f} kg")

                try:
                    geom = generate_truss(tt, L_t * 1000, H_t * 1000, n_panels)
                    loads = distribute_load_top_chord(geom, w_t)
                    A = _get_profile_any(tr.final_profile).A_mm2
                    u, forces = solve_truss_2d(geom, 200000, A, loads)
                    st.markdown(draw_truss_diagram(geom, forces,
                                title=f"Truss {tt.upper()} — {tr.final_profile}"),
                                unsafe_allow_html=True)
                except Exception as e:
                    st.warning(f"Diagram error: {e}")
                st.code(tr.explanation, language=None)
                add_result({
                    'type': 'truss', 'title': f'Truss {tt.upper()} — {tr.final_profile}',
                    'inputs': {'Tipe': tt, 'Bentang': L_t, 'Tinggi': H_t,
                               'Panel': n_panels, 'Beban': w_t, 'Mutu': grade_t},
                    'outputs': {'Profil': tr.final_profile,
                                'Tarik': f'{tr.max_tension_kN:.1f}',
                                'Tekan': f'{tr.max_compression_kN:.1f}',
                                'Defleksi': f'{tr.max_deflection_mm:.1f} mm',
                                'Baja': f'{tr.total_steel_kg:.0f} kg'},
                    'status': tr.status, 'explanation': tr.explanation,
                })
        else:
            with st.spinner("Menghitung 3 tipe..."):
                results = {}
                for tt_i in ['pratt', 'howe', 'warren']:
                    try:
                        results[tt_i] = design_truss(TrussInput(
                            L_t, H_t, n_panels, tt_i, grade_t, w_t, ptype))
                    except Exception:
                        pass
            if results:
                import pandas as pd
                rows = []
                for tt_i, r in results.items():
                    rows.append({'Tipe': tt_i.upper(), 'Profil': r.final_profile,
                                 'Tarik': f"{r.max_tension_kN:.1f}",
                                 'Tekan': f"{r.max_compression_kN:.1f}",
                                 'δ (mm)': f"{r.max_deflection_mm:.1f}",
                                 'Baja (kg)': f"{r.total_steel_kg:.0f}",
                                 'Status': r.status})
                st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def render_kolom_baja():
    from engine.design import SteelColumnInput, design_steel_column
    from engine.design.steel_profiles_ext import ALL_EXTRA_PROFILES
    from engine.design.steel_profiles import list_profiles

    st.markdown("### 🏛️ Kolom Baja (Tekan + Momen)")
    col_in, col_out = st.columns([1, 1.5])
    with col_in:
        all_cols = list_profiles('H') + [
            k for k, v in ALL_EXTRA_PROFILES.items()
            if v.profile_type in ('H', 'SHS')
        ]
        col_prof = st.selectbox("Profil kolom", all_cols, key="colb_profile")
        grade = st.selectbox("Mutu baja", ["BJ37", "BJ41", "BJ50"], index=1, key="colb_grade")
        Pu = st.number_input("Beban aksial Pu (kN)", 50.0, 5000.0, 500.0, 50.0, key="colb_pu")
        Mu = st.number_input("Momen Mu (kN·m)", 0.0, 500.0, 50.0, 5.0, key="colb_mu")
        L = st.number_input("Tinggi kolom (m)", 2.0, 12.0, 4.0, 0.5, key="colb_L")
        K = st.slider("K (faktor panjang efektif)", 0.5, 2.0, 1.0, 0.1, key="colb_K")
    with col_out:
        with st.spinner("Menghitung kolom..."):
            try:
                res = design_steel_column(SteelColumnInput(
                    profile_name=col_prof,
                    material_grade=grade,
                    Pu_kN=Pu, Mu_kNm=Mu, K=K, L_mm=L*1000,
                ))
                if res.status == 'OK':
                    st.success(f"✅ {res.message}")
                else:
                    st.error(f"❌ {res.message}")
                m1, m2, m3 = st.columns(3)
                m1.metric("Pu", f"{Pu:.0f} kN")
                m2.metric("Mu", f"{Mu:.0f} kN·m")
                m3.metric("KL/r", f"{res.KL_r:.1f}")
                m4, m5, m6 = st.columns(3)
                m4.metric("φPn", f"{res.phi_Pn_kN:.0f} kN")
                m5.metric("φMn", f"{res.phi_Mn_kNm:.0f} kN·m")
                m6.metric("Interaksi", f"{res.interaction:.2f}")
                st.code(res.explanation, language=None)
                add_result({
                    'type': 'column_steel',
                    'title': f'Kolom Baja — {col_prof}',
                    'inputs': {'Profil': col_prof, 'Mutu': grade,
                               'Pu': Pu, 'Mu': Mu, 'L': L},
                    'outputs': {'KL/r': f'{res.KL_r:.1f}',
                                'φPn': f'{res.phi_Pn_kN:.0f}',
                                'Interaksi': f'{res.interaction:.2f}'},
                    'status': res.status,
                    'explanation': res.explanation,
                })
            except Exception as e:
                st.error(f"Error: {e}")

def render():
    tabs=st.tabs(["Baja — Balok","Baja — Truss","Kolom Baja"])
    with tabs[0]:
        render_beam()
    with tabs[1]:
        render_truss()
    with tabs[2]:
        render_kolom_baja()
