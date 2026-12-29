"""Shared state, sidebar, splash and exports from v2.2."""
import streamlit as st
from brand import BRAND

def initialize():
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

def splash():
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

def project_sidebar():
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
    return project, designer, export_area

def render_exports(project,designer,export_area):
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
