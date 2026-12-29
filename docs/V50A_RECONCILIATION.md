# v5.0-A integration — partial source recovery, not feature parity

## Evidence
- Library export "Teks yang ditempel (1)(3).txt": 4,773 lines, all read; ZSTRUCT R0.1 HTML/R0.2 Python/R0.3 RC code at indexed ranges; final section lists expected ZARCHSTRUC versions/files only. No complete v3–v5 implementation in this transcript. Earlier matching Library export has same size and overlapping diagnostic content; not independently proven byte-identical.
- Local D:/ZARCHSTRUC: tracked main at c9dc9db (v2.0), no v5 directory in root. Read only. Earlier local R012 archive contains baseline, no v5 UI. Drive filename search ZARCHSTRUC: no results.
- GitHub four preexisting branches: main 41c8ea47342119a9a3ddd2a01df752d308ef3884; handover a6cf9d92bbb320eee55ff4766f59f4a5b27d0144; v2.1 ef22f9e9e274d2eb839972d55cb122f4189c7226; v2.2 fec137301625f375c364f8d341784474449715dc. Main history: 86e3cc1 v1, c9dc9db v2, 41c8ea4 devcontainer; v2.2 ahead 4 commits; handover ahead 1. No v5 production branch discovered.
- All 38 handover blobs incorporated unchanged under handover/deepseek-zstruct; includes 36 source/fixture files plus 2 documents. See inventory. Do not import archive solver or RC design over validated active engine; historical benchmark claims are not current validation.
- Active v2.2 numerical engine preserved. Presentation-only export metadata changed. New UI is an implementation from user-provided v5 spec, not a recovered DeepSeek UI.

## Feature reconciliation
| Feature | Status | Evidence/decision |
|---|---|---|
| v2 steel, RC, portal, truss, lab, learning | Integrated | Refactored existing renderers |
| v2.2 gravity D/L, RC validation | Integrated | Same numerical engine, real loads page |
| ZSTRUCT HTML R0.1, solver R0.2 draft/final, RC R0.3 | Archived | 38 unchanged blobs; overlapping historical implementation, not activated |
| IZENTH dark/light, 8-category sidebar, blue metric style, logo | New implementation | User-provided specification; original v5 code unavailable |
| Modular UI | New implementation | ui/pages to avoid implicit Streamlit page discovery, preview.py entry; app.py compatibility |
| Detailing | Partial | Existing RC section drawing only |
| Foundation, continuous_beam_rc, slab_oneway/twoway, bbs, project_io, portal_2d_rc, steel_connection, beam_doubly, column_rect, pile_foundation, dxf_export, wind_load, srpmk_column/beam/checks | Missing | No recovered v3/v4 source; not fabricated |
| gempa, seismic, seismic_import, seismic_rsa_pu, combinations_full, related tabs | Missing | D/L subset only; no seismic/wind claims |
| landing, FAQ, onboarding, enhanced exports, v5 original pages | Missing/partial | Existing PDF/XLSX and new dashboard only |
| Deployment | Pending | Streamlit Preview not modified or provisioned; main untouched |

## Verification
CI runs all prior regression suites (75 tests at v2.2), new preview interaction test and actual Streamlit health endpoint. Consult the linked run for actual outcomes.
No full SNI or construction suitability claim. Release blocked on source parity, UAT and deployment; preliminary educational preview only.

## Local preview
Python 3.12; install requirements; `python -m streamlit run preview.py`.
The older `app.py` remains available as compatibility UI.
For Streamlit Community Cloud use branch integration/zarchstruc-v5.0-a and entry point preview.py, not production.
