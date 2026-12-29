# ZARCHSTRUC — v5.0-A Public Preview
**IZENTH LAB** · Making Structural Engineering Simpler.

**Version:** `5.0-A-preview` · **Engineering baseline:** v2.2

> Public Preview untuk pembelajaran, bukan untuk konstruksi. Hasil PASS hanya mencakup pemeriksaan terbatas; aplikasi belum memiliki cakupan SNI lengkap atau sertifikasi desain konstruksi.

## Available
- Dashboard dan delapan kategori navigasi: Dashboard, Analysis, Steel, Concrete, Loads, Detailing, Lab, Learning.
- Portal elastis linier 2D; analisis balok dan gaya dalam pada engine.
- Desain preliminary balok baja, truss, kolom baja; lentur/geser balok beton dan pemeriksaan kolom beton terbatas.
- Ledger beban gravitasi D/L, kombinasi D/L terbatas, dan validasi layout tulangan balok sederhana.
- Skema penampang beton, PDF/XLSX, What-If, pilihan desain, perbandingan material, aturan praktis dan tutorial.
- Tema gelap/terang.

## Not available or incomplete
- Gempa/SNI, RSA PU, angin dan kombinasi beban lengkap.
- Pelat satu/dua arah, balok menerus RC dan portal RC khusus, fondasi/tiang.
- SRPMK, BBS, detailing lengkap, sambungan baja, DXF dan save/load proyek.
- Interaksi diagram dan navigasi mobile khusus belum diimplementasikan; tampilan mobile belum tervalidasi penuh.
- Tidak ada klaim kesesuaian menyeluruh dengan SNI. Hasil smoke test bukan validasi numerik seluruh fitur.

## Run locally
Use Python 3.12 (the tested CI version).

```sh
python -m pip install -r requirements.txt
python -m streamlit run preview.py
```

`preview.py` is the separate modular preview entrypoint; `app.py` remains for compatibility. See [deployment instructions](DEPLOY.md), [reconciliation](docs/V50A_RECONCILIATION.md), and [source inventory](docs/V50A_SOURCE_INVENTORY.tsv).

## Verification
Original baseline commit: `6beca032a58552ddade9ebff217e876492f78200`. [Baseline CI](https://github.com/hayyuabdillahnf/zarchstruc/actions/runs/52428412974): 72 core tests plus 3 subtests and 4 OpenSeesPy tests passed; legacy smoke/export and Streamlit runtime checks passed. Consult the most recent release-branch CI for the candidate being deployed. Deployment and live verification require separate evidence and owner approval.
