"""Test integrasi: analisis R0.2 → desain R0.3."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.design import (
    FlexureInput, design_beam_flexure,
    ShearInput, design_beam_shear,
)


def run():
    print("=" * 72)
    print("INTEGRATION — Analisis portal R0.2 → Desain balok R0.3")
    print("=" * 72)

    # --- Analisis (R0.2) ---
    L, H = 6.0, 3.5
    E = 23_500_000  # kPa (23500 MPa — sudah dikoreksi)
    b, h = 0.30, 0.50
    Ab, Ib = b*h, b*h**3/12
    Ac, Ic = 0.40*0.40, 0.40*0.40**3/12
    w = -25.0  # kN/m (1.2D + 1.6L)

    model = FrameModel(
        nodes=[Node(0, 0, 0), Node(1, L, 0),
               Node(2, 0, H), Node(3, L, H)],
        elements=[
            Element(0, 2, 3, 'beam', E, Ab, Ib, w),
            Element(1, 0, 2, 'col',  E, Ac, Ic, 0),
            Element(2, 1, 3, 'col',  E, Ac, Ic, 0),
        ],
        supports=[Support(0, 'fixed'), Support(1, 'fixed')],
    )
    result = solve(model)
    summary = result['summary']

    Mu = summary['maxM_kNm']
    Vu = summary['maxV_kN']
    print(f"\n  Dari analisis R0.2:")
    print(f"    Mu_max = {Mu:.2f} kN·m")
    print(f"    Vu_max = {Vu:.2f} kN")

    # --- Desain lentur (R0.3) ---
    print("\n  Desain lentur balok (SNI 2847:2019):")
    flex = design_beam_flexure(FlexureInput(
        b_mm=300, h_mm=500, fc_MPa=25, fy_MPa=400,
        Mu_kNm=Mu, cover_mm=40, d_stirrup_mm=10, d_main_est_mm=22,
    ))
    print(f"    As_required = {flex.As_required_mm2:.0f} mm²")
    print(f"    Tulangan    = {flex.bars['n']}D{flex.bars['d']} "
          f"({flex.bars['As']:.0f} mm²)")
    print(f"    a           = {flex.a_mm:.1f} mm")
    print(f"    c           = {flex.c_mm:.1f} mm")
    print(f"    εt          = {flex.eps_t:.5f}")
    print(f"    φ           = {flex.phi:.3f}")
    print(f"    φMn         = {flex.phiMn_kNm:.1f} kN·m")
    print(f"    Status      = {flex.status}")

    # --- Desain geser (R0.3) ---
    print("\n  Desain geser balok (SNI 2847:2019):")
    shear = design_beam_shear(ShearInput(
        b_mm=300, h_mm=500, fc_MPa=25, fy_MPa=400,
        Vu_kN=Vu, d_mm=flex.d_mm,
        d_stirrup_mm=10, n_legs=2,
    ))
    print(f"    Vc          = {shear.Vc_kN:.1f} kN")
    print(f"    Vs_req      = {shear.Vs_required_kN:.1f} kN")
    print(f"    Av/s        = {shear.Av_mm2:.0f}/{shear.s_used_mm:.0f} mm")
    print(f"    φVn         = {shear.phiVn_kN:.1f} kN")
    print(f"    Status      = {shear.status}")

    # --- Asersi ---
    assert flex.status == 'OK', f"Lentur NG: {flex.message}"
    assert shear.status == 'OK', f"Geser NG: {shear.message}"
    assert flex.phiMn_kNm >= Mu
    assert shear.phiVn_kN >= Vu

    print("\n  ✓ INTEGRATION TEST PASSED\n")


if __name__ == '__main__':
    run()
