# DeepSeek ZSTRUCT handover — AUDIT / NOT VALIDATED

Date: 2026-12-29. Source: user-supplied DeepSeek chat (4,773 lines). This archive captures code blocks, not the entire conversation. All code is preserved from the supplied text, including known defects, with file boundaries reconstructed and a terminal newline. Never treat this as an engineering release or use it for construction, structural approval, or final academic design without independent validation.

## Verified baseline
- Existing product: ZARCHSTRUC, repository `hayyuabdillahnf/zarchstruc` (public).
- Local installation: last commit `c9dc9db3f8260420acedb44ed96cb42c03b8cca0` (v2.0), clean status at inspection.
- Remote main: `41c8ea47342119a9a3ddd2a01df752d308ef3884` (devcontainer added).
- Local `brand.py` still says 1.0; app.py is 700 lines with inline tabs; no tabs/, ui/, pages/, assets/ or .streamlit/ in inspected root.
- Existing 24 design Python files (including __init__) and 4 drawing Python files (including __init__) were observed. Local version is established by commit, not inferred from line count.
- The chat discusses ZSTRUCT R0.1–R0.3 and later ZARCHSTRUC v2.0–v5.0-A. The latter is an inventory/diagnostic proposal only. It does not contain complete v3+ implementations. No existing production modules have been overwritten.

## Code inventory

| Archive | Meaning |
|---|---|
| r01/ | Standalone HTML/JS/SVG portal prototype |
| r02-draft/ | First Python DSM proposal, kept as historical comparison |
| r02-r03/ | Later DSM package + RC beam flexure/shear proposal and tests, still unvalidated |

36 code files; source line mapping in SOURCE_INDEX.md. Original R0.2 unit correction is documented here rather than silently rewriting the archive. The alleged validation report in the chat was a template with expected numbers, not evidence of actual execution.

## Static technical findings
| ID | Severity | Finding / gate |
|---|---|---|
| A01 | Critical | R0.1 E input label GPa, default 23500, conversion multiplies by 1e6; default E is 1000x larger than intended. Separate MPa input and internal kN/m² conversion explicitly. |
| A02 | Critical | R0.2 benchmark E=23500e6 with kN,m is 1000x too large. DeepSeek explicitly corrected it to 23_500_000 kPa (23500 MPa). Apply only in tested integration branch. A benchmark using the same wrong E for reference can still pass. |
| A03 | Critical | R0.1 wall load applied transversely to vertical columns; self-weight and slab distribution incomplete; fix load mapping and validate units. |
| A04 | Critical | R0.2 _compute_summary reads end forces only; interior extrema under UDL can be missed. R0.3 integration consumes this maxM. Need internal force stations/envelope incl. positive and negative moments. |
| A05 | High | Missing OpenSeesPy returns normally from test_opensees.run(), but runner increments PASS. Distinguish SKIP from PASS; compare independently. |
| A06 | High | Model.validate lacks explicit finite/positive E,A,I checks and duplicate member checks; singularity check relies on solve exception. Validate connectivity, stability, numerical residual and finite results. |
| A07 | Critical | Flexure status depends on phiMn alone; spacing_ok/width_check_ok not included, provided As limit not enforced after bar selection; geometric depth iteration not complete. Do not report OK when detailing or ductility checks fail. |
| A08 | Critical | Shear routine lacks explicit minimum Av/s enforcement and may increase spacing to 50 mm even when allowed maximum/calculated spacing is lower; capacity limits and detailing checks need independent verification. |
| A09 | High | Source makes SNI compliance claims; actual code/reference checks not completed. Scope is preliminary gravity-only elastic analysis and simplified beam design, not complete load/seismic/design compliance. |
| A10 | High | Missing inputs/source for v3–v5 full upgrade; only file/module names supplied. Existing v2 implementations must be compared before porting. |

## Verification
- Actual: repository/local baseline inspected; HTML inline JavaScript parsed successfully (syntax only); static review and extraction completed.
- Not executed: Python suites and OpenSeesPy because no Python interpreter command was available in this local sandbox. No claim of engineering PASS, browser runtime PASS, or independent SNI compliance.
- The chat's sample outputs are illustrative/expected, not observed. No production sizing decisions should use this archive.

## Next step (ZARCHSTRUC v2.1 — Engineering Core Recovery)
1. Compare archived candidate with existing `engine/design/portal_2d.py`, beam_flexure.py and beam_shear.py. Reuse the better verified code; do not replace app.py wholesale.
2. Fix units, load direction/mapping, interior extrema, numerical and geometry checks, and test skip reporting. Use independent reference cases, then cross-check OpenSees.
3. Run actual baseline smoke tests and engineering regression suite; check SNI rules against authoritative edition before enabling design output. Mark unverified results as such.
4. Only after passing gates integrate the modules into existing Streamlit UI. Then prioritize gravity/load combinations, seismic, RC detailing, and later UI navigation in small batches.

## v3–v5 gap (chat proposals, not implemented by this handover)
- v3: load/seismic modules and reinforcement; foundation/slab/RC continuous beam modules.
- v3.1: BBS and project I/O.
- v3.2: onboarding and enhanced exports.
- v4: RC portal, steel connection, doubly-reinforced beam, rectangular column, pile, DXF, wind, load combinations.
- v5.0-A: UI/theme/navigation/pages/assets/Streamlit configuration.
