# ZARCHSTRUC v2.1 — Engineering Core Recovery (candidate)

Base main: 41c8ea47342119a9a3ddd2a01df752d308ef3884. DeepSeek handover: a6cf9d92bbb320eee55ff4766f59f4a5b27d0144, separate archive branch. Existing ZARCHSTRUC v2.0 application and public API preserved; no production deployment or merge.

## Work included
- Recovered issues documented by prior R0.1.2 report: signed local transverse UDL, gravity sign, internal force and displacement extrema, coupled continuous-beam equations, signed displacement, steel span vs bracing and independent service load, same-run RC results/export.
- Additional DeepSeek audit findings: explicit solver input/DOF stability guards, equilibrium residual, all DOF fixed case, single-layer RC bar selection enforcing area/ductility/width/capacity, conservative shear minimum Av/s, no forced 50 mm when limit smaller, provided capacity capped. RC fail results do not display a reinforcement proposal or falsely export OK.
- Original model/section data and other design modules retained. References to SNI do not constitute verified conformity. Shear/RC checks are restricted preliminary normal-weight, singly-reinforced rectangular beams, not detailing, serviceability, torsion, seismic, or final design.

## Validation
- R0.1.2 candidate ZIP recovered and verified against the original SHA-256: 62ee847b7b2c1ab0a1c20deb3d31794fb88fbe71ad9a03735a0894c5fd38dfab. Preserved its continuous beam, deflection, steel flexure API, options generator, application UI and export behavior (with v2.1 label and strengthened RC UI). The new solver retains its calculation basis with additional stability and residual guards. All 25 historical engine checks are included, with only repo-relative path adaptation. Historical UI scripts preserved with path/version adaptation; tests not weakened. First run 52425558326: 27 analytical tests passed, 1 OpenSees cross-check passed; AppTest failed on relative file path, fixed in follow-up. Second run 52425857810: 53 pytest cases plus 3 subtests passed, OpenSees comparison passed, old Streamlit smoke passed (11 primary tabs + 2 sub-tabs, 37 metrics, no exceptions). Legacy export script failed due to changed multiplication symbol in RC result title; original title restored and NG output explicitly suppresses all bar/stirrup recommendations. Final follow-up results must be read from the corresponding Actions run.
- New analytical benchmarks and Streamlit runtime tests are committed under tests/. GitHub Actions Engineering Recovery QA runs Python 3.12 on Ubuntu; results must be read from the actual workflow, not inferred from this document.
- Independent OpenSees benchmark explicitly separate; missing solver/failed installation/import cannot be counted as pass. Only one comparative case is implemented.
- No native Windows validation; no SNI clause-by-clause verification, entire-product certification, or production acceptance. Linear 2D Euler–Bernoulli, prismatic member, local constant transverse UDL plus nodal loads, no member axial distributed force, automatic weight, wall/slab distribution, P-Delta, releases or nonlinear analysis. Structural engine output is educational preliminary only.
- Steel formulas remain approximate outside targeted corrections, including compactness/local buckling, LTB model and combined members. Legacy calls using no service load infer a demonstrative service UDL from Mu; not a design acceptance.
- Materials: RC candidate range fc=20–55, fy=280–500 MPa; one-layer layout with conservatively capped transverse strength credit. Additional SNI verification required before enabling real structural design.
- Existing v2.0 devcontainer unchanged; hosting/security settings need separate review.

## Run
```sh
python -m pip install -r requirements.txt
python -m compileall -q engine app.py brand.py tests
python verify_all.py
python -m pytest -vv tests/test_engine_recovery.py tests/test_app_recovery.py
python -m pip install openseespy
python -m pytest -vv tests/test_opensees_recovery.py
```
