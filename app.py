"""ZARCHSTRUC — Making Structural Engineering Simpler.

Product     : ZARCHSTRUC
Developer   : IZENTH LAB
Creator     : Hayyu Abdillah Nurfaiz
Contact     : hayyuabdillahnf@gmail.com
AI Partner  : DeepSeek
Version     : 2.1 candidate
Copyright   : © 2026 IZENTH LAB. All rights reserved.
"""
import streamlit as st
from brand import BRAND

st.set_page_config(
    page_title="ZARCHSTRUC — Making Structural Engineering Simpler",
    page_icon="🏗️",
    layout="wide",
)

if 'results' not in st.session_state:
    st.session_state['results'] = []
if 'preset_beam' not in st.session_state:
    st.session_state['preset_beam'] = None
if 'preset_truss' not in st.session_state:
    st.session_state['preset_truss'] = None
if 'splash_shown' not in st.session_state:
    st.session_state['splash_shown'] = False


def add_result(result_dict):
    title = result_dict.get('title', '')
    for i, existing in enumerate(st.session_state['results']):
        if existing.get('title') == title:
            st.session_state['results'][i] = result_dict
            return
    st.session_state['results'].append(result_dict)


# === SPLASH ===
if not st.session_state['splash_shown']:
    st.markdown(f"""
    <div style="text-align:center; padding: 60px 20px;">
        <h1 style="color:#1a3a5c; font-size:48px; margin-bottom:8px;">
            🏗️ {BRAND.product_name}
        </h1>
        <p style="font-size:18px; color:#4a9eff; margin-bottom:4px;">
            <b>{BRAND.subtitle}</b>
        </p>
        <p style="font-size:14px; color:#666; margin-bottom:40px;">
            {BRAND.category}
        </p>
        <p style="font-size:16px; margin-bottom:8px;">
            <b>{BRAND.product_tagline}</b>
        </p>
        <p style="font-size:14px; color:#666;">
            {BRAND.brand_tagline}
        </p>
        <hr style="margin:40px auto; max-width:400px; border:none;
                   border-top:1px solid #ddd;">
        <p style="font-size:13px; color:#666;">
            Created & Directed by <b>{BRAND.creator}</b><br>
            Founder & Product Owner<br>
            {BRAND.contact}
        </p>
        <p style="font-size:12px; color:#999; margin-top:30px;">
            Developed under <b>{BRAND.developer}</b><br>
            AI-Assisted Development with {BRAND.ai_partner}<br>
            Version {BRAND.version}
        </p>
        <p style="font-size:11px; color:#aaa; margin-top:30px;">
            {BRAND.copyright}
        </p>
    </div>
    """, unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🚀 Mulai", width="stretch", type="primary", key="btn_start"):
            st.session_state['splash_shown'] = True
            st.rerun()
    st.stop()


# === SIDEBAR ===
with st.sidebar:
    st.header(f"📋 {BRAND.product_name}")
    st.caption(f"*{BRAND.product_tagline}*")
    st.divider()
    project = st.text_input("Nama proyek", "Auditorium Kampus", key="sb_project")
    designer = st.text_input("Perancang", "Mahasiswa Arsitektur", key="sb_designer")
    st.divider()
    st.subheader("⚡ Preset Cepat")
    from presets import PRESETS
    preset_key = st.selectbox(
        "Template", ['---'] + list(PRESETS.keys()),
        format_func=lambda k: '--- Pilih preset ---' if k == '---' else PRESETS[k]['name'],
        key="sb_preset",
    )
    if preset_key != '---':
        preset = PRESETS[preset_key]
        st.info(f"**{preset['name']}**\n\n{preset['description']}")
        if st.button("✅ Terapkan preset", width="stretch", key="sb_apply_preset"):
            st.session_state['preset_beam'] = preset['beam']
            st.session_state['preset_truss'] = preset['truss']
            st.success("Preset diterapkan!")

    st.divider()
    st.subheader("📤 Export Hasil")
    export_area = st.container()
    st.divider()
    st.caption(f"**{BRAND.product_name}** v{BRAND.version}")
    st.caption(BRAND.footer_text())
    if st.button("🔄 Reset sesi", width="stretch", key="sb_reset"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()


# === HEADER ===
st.title(f"🏗️ {BRAND.product_name}")
st.warning("v2.1 · Kandidat edukasi. Hasil OK hanya cek terbatas, bukan bukti kelayakan desain konstruksi.")
st.markdown(f"*{BRAND.subtitle}*  \n**{BRAND.product_tagline}**")

tab_bangunan, tab_beam, tab_truss, tab_beton, tab_kolom_baja, tab_whatif, tab_intuition, tab_options, tab_compare, tab_tutorial, tab_about = st.tabs([
    "🏢 Bangunan", "🔷 Baja — Balok", "🔺 Baja — Truss", "🔶 Beton",
    "🏛️ Kolom Baja", "🧪 What-If", "💡 Aturan Praktis",
    "🎯 Pilihan Desain", "⚖️ Banding Material",
    "📚 Tutorial", "ℹ️ Tentang"
])


# === TAB BANGUNAN (PORTAL 2D) ===
with tab_bangunan:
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
                    f"**Gunakan M max** untuk desain balok, "
                    f"**N max** untuk desain kolom."
                )
                with st.expander("🔬 Reaksi tumpuan"):
                    st.json(result.reactions)
            except Exception as e:
                st.error(f"Error: {e}")


# === TAB 1: BAJA BALOK ===
with tab_beam:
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
                st.success(f"✅ **AMAN** — pakai **{name}**")
            else:
                st.error(f"❌ **TIDAK AMAN** — {res.message}")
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


# === TAB 2: BAJA TRUSS ===
with tab_truss:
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
                    st.success(f"✅ **AMAN** — pakai **{tr.final_profile}**")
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


# === TAB 3: BETON ===
with tab_beton:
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
        with st.expander("v2.2 — Beban gravitasi D/L & pemeriksaan tulangan"):
            from engine.loads.gravity import FloorStrip, WallStrip, MemberGravity
            from engine.design.rc_validation import design_gravity_beam
            st.caption("Contoh input dapat diubah. Balok sederhana, UDL penuh; bukan desain konstruksi atau pemeriksaan SNI menyeluruh.")
            if st.checkbox("Hitung beban D/L", key="rc_gravity_enabled"):
                bw = st.number_input("Lebar tributari (m)", .1, 30., 3., key="rc_g_bw")
                ts = st.number_input("Tebal pelat (m)", .0, .5, .12, key="rc_g_ts")
                gamma = st.number_input("Berat jenis beton (kN/m³)", 15., 30., 24., key="rc_g_gamma")
                finish = st.number_input("Beban mati tambahan (kN/m²)", .0, 20., 1., key="rc_g_finish")
                live = st.number_input("Beban hidup (kN/m²)", .0, 20., 2., key="rc_g_live")
                wh = st.number_input("Tinggi dinding (m; 0 jika tidak ada)", .0, 8., 0., key="rc_g_wh")
                wt = st.number_input("Tebal dinding (m)", .05, .5, .10, key="rc_g_wt")
                wg = st.number_input("Berat jenis dinding (kN/m³)", 1., 30., 10., key="rc_g_wg")
                overlap = st.checkbox("Kurangi volume pelat yang bertumpuk dengan balok (tinggi h termasuk pelat)", value=True, key="rc_g_overlap")
                fyt = st.selectbox("fyt sengkang (MPa)", [280,400,420,500], index=2, key="rc_g_fyt")
                try:
                    net = b_rc/1000*(h_rc/1000-ts) if overlap else b_rc*h_rc/1e6
                    if net <= 0: raise ValueError("Tebal pelat harus kurang dari tinggi balok")
                    g = design_gravity_beam(L_rc,b_rc,h_rc,fc_rc,fy_rc,fyt,cover_rc,
                        MemberGravity(0,gamma,net,FloorStrip(bw,ts,gamma,finish,live),WallStrip(wh,wt,wg)))
                    st.dataframe(pd.DataFrame([g["loads"]]), hide_index=True)
                    st.dataframe(pd.DataFrame(g["combinations"]).T)
                    st.write("Kombinasi pengendali:", g["governing"])
                    if g["status"]=="PASS_LIMITED":
                        layout=g["layout"]
                        st.success(f"PASS terbatas — {layout.n_bars}D{layout.db_mm}, 2 kaki D{layout.ds_mm}-{layout.s_mm}")
                    else:
                        st.error("NG — tidak ada rekomendasi tulangan yang lolos.")
                    if g["check"]: st.json(g["check"])
                except ValueError as exc:
                    st.error(str(exc))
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
                st.success(f"✅ AMAN — {nb}D{db}, ρ={col.rho_total*100:.2f}%")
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


# === TAB KOLOM BAJA ===
with tab_kolom_baja:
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


# === TAB 4: WHAT-IF ===
with tab_whatif:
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


# === TAB 5: ATURAN PRAKTIS ===
with tab_intuition:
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


# === TAB 6: PILIHAN DESAIN ===
with tab_options:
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


# === TAB 7: BANDING MATERIAL ===
with tab_compare:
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


# === TAB TUTORIAL ===
with tab_tutorial:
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


# === TAB 8: TENTANG ===
with tab_about:
    st.markdown("### Tentang ZARCHSTRUC")
    st.code(BRAND.splash_text(), language=None)
    st.divider()
    st.markdown(f"""
    **Filosofi:**
    - 📖 Bahasa manusiawi — bukan rumus mentah
    - 🎯 Sesuai SNI — bisa dipertanggungjawabkan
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


st.divider()
st.caption(f"Proyek: **{project}** · Perancang: **{designer}** · {BRAND.product_name} v{BRAND.version}")

# Export current results after all tab calculations.
with export_area:
    n = len(st.session_state.get('results', []))
    if n > 0:
        st.caption(f"**{n}** hasil tersimpan")
        if st.button("🗑️ Hapus semua", width="stretch", key="sb_clear"):
            st.session_state['results'] = []
            st.rerun()
        from engine.drawing.export import export_to_pdf, export_to_excel
        try:
            pdf_bytes = export_to_pdf(project, designer, st.session_state['results'])
            st.download_button("📄 Download PDF", data=pdf_bytes,
                               file_name=f"zarchstruc_{project.replace(' ','_')}.pdf",
                               mime="application/pdf", width="stretch",
                               key="sb_dl_pdf")
        except Exception as e:
            st.error(f"PDF error: {e}")
        try:
            xlsx_bytes = export_to_excel(project, designer, st.session_state['results'])
            st.download_button("📊 Download Excel", data=xlsx_bytes,
                               file_name=f"zarchstruc_{project.replace(' ','_')}.xlsx",
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               width="stretch", key="sb_dl_xlsx")
        except Exception as e:
            st.error(f"Excel error: {e}")
    else:
        st.caption("Belum ada hasil. Jalankan analisa dulu.")
