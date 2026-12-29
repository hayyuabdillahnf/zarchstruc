"""Gravity UI reuses the verified v2.2 engine; no new design equations."""
import streamlit as st
import pandas as pd

def render_gravity(L_rc,b_rc,h_rc,fc_rc,fy_rc,cover_rc):
    with st.expander("Beban gravitasi D/L & pemeriksaan tulangan", expanded=True):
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

def render():
    st.header("Beban gravitasi")
    st.caption("Input D/L belum difaktor; hanya balok sederhana dengan beban merata.")
    L=st.number_input("Bentang (m)",3.,12.,6.,key="load_L")
    b=st.number_input("Lebar balok (mm)",150,600,300,key="load_b")
    h=st.number_input("Tinggi balok (mm)",250,1000,500,key="load_h")
    fc=st.selectbox("f'c (MPa)",[20,25,30,35,40],index=1,key="load_fc")
    fy=st.selectbox("fy (MPa)",[400,420,500],key="load_fy")
    cover=st.number_input("Selimut (mm)",20,60,40,key="load_cover")
    render_gravity(L,b,h,fc,fy,cover)
