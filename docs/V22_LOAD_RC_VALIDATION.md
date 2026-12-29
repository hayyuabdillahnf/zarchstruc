# ZARCHSTRUC v2.2 — Load & RC Design Validation

Baseline: ef22f9e9e274d2eb839972d55cb122f4189c7226 (v2.1).

## Scope
- Unfactored gravity load ledger in kN/m: member self-weight, slab, superimposed dead, wall, live, explicitly supplied additional line loads. One-way tributary width; users supply actual occupancy loads and densities. Where slab overlaps beam, specify net self-weight area; no implicit deduction.
- SNI 1727:2020 §2.3.1 reduced to D and L only: 1.4D and 1.2D+1.6L. D+L is nominal service case only. No live-load patterning, wind, seismic, roof, rain, load reduction, 2-way slab transfer, concentrated or nodal loads.
- Global downward gravity resolved into local axial/transverse UDL, signed sectional N (tension positive), V, M extrema and controlling combination for each element. Global force and moment equilibrium must close. Linear elastic prismatic 2D frame only; no P-Delta, releases, stiffness cracking, dynamic or nonlinear effects.
- RC simply supported rectangular singly reinforced normal-weight beam under uniform full-span gravity. Existing v2.1 manual mode retained. Explicit one-layer check uses actual effective depth, minimum As, clear spacing, tension-controlled strain, flexural and shear capacity, minimum Av/s, two-leg stirrup spacing. Conservative phi and fyt cap; excludes anchorage, development, fire, durability, deflection, crack width, compression steel, axial load, torsion and seismic detailing. Does not validate RC columns or multi-span member design.
- Educational preliminary only; no construction-ready certification. Verify actual loads, geometry, relevant standards and design with a qualified engineer.
## References
SNI 1727:2020 §2.3.1; SNI 2847:2019 §9.6.1.2 (minimum reinforcement), §9.6.3 (minimum shear reinforcement), §9.7.6.2.2 (stirrup spacing), §21.2 (strength reduction), §22.5.5.1 (Vc), §22.5.10.5.3 (Vs), §25.2.1 (bar spacing). The implementation intentionally uses conservative constraints and does not reproduce full standard provisions.
## Reproducible QA
GitHub Actions Engineering Recovery QA runs legacy tests, imports, Streamlit exports, new analytical ledger/RC/portal tests, and OpenSees comparisons for vertical, inclined, asymmetric portals. Independent solver compares all nodal DOFs, restrained reactions and local end forces for three combinations. No benchmark results asserted here; consult actual workflow run for this commit.
