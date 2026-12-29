"""Test desain lentur balok SNI 2847:2019."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.design.beam_flexure import FlexureInput, design_beam_flexure
from engine.validation import assert_close


def test_case_1():
    print("=" * 72)
    print("TEST 1 — Balok 300×500, f'c=25, fy=400, Mu=150 kN·m")
    print("=" * 72)

    inp = FlexureInput(
        b_mm=300, h_mm=500,
        fc_MPa=25, fy_MPa=400,
        Mu_kNm=150,
        cover_mm=40, d_stirrup_mm=10, d_main_est_mm=22,
    )
    res = design_beam_flexure(inp)

    print(f"\n  d efektif       = {res.d_mm:.1f} mm")
    print(f"  ρmin            = {res.rho_min:.6f} → As_min = {res.As_min_mm2:.0f} mm²")
    print(f"  ρmax            = {res.rho_max:.6f} → As_max = {res.As_max_mm2:.0f} mm²")
    print(f"  As_required     = {res.As_required_mm2:.0f} mm²")
    print(f"  Bars            = {res.bars['n']}D{res.bars['d']} = {res.bars['As']:.0f} mm²")
    print(f"  a               = {res.a_mm:.1f} mm")
    print(f"  c               = {res.c_mm:.1f} mm")
    print(f"  εt              = {res.eps_t:.5f}")
    print(f"  φ               = {res.phi:.3f}")
    print(f"  Mn              = {res.Mn_kNm:.1f} kN·m")
    print(f"  φMn             = {res.phiMn_kNm:.1f} kN·m")
    print(f"  Status          = {res.status} — {res.message}")
    print(f"  Spasi OK        = {res.spacing_ok}")
    print(f"  Lebar OK        = {res.width_check_ok}")

    # --- Asersi terhadap hitungan manual ---
    assert_close(res.rho_min, 0.0035, 0.1, "ρmin = 0.0035")
    assert_close(res.rho_max, 0.01693, 0.5, "ρmax = 0.01693")
    assert_close(res.As_required_mm2, 1026, 2.0, "As_req ≈ 1026 mm²")
    assert_close(res.eps_t, 0.01266, 5.0, "εt ≈ 0.01266")
    assert_close(res.phi, 0.90, 0.1, "φ = 0.90 (tension-controlled)")
    assert_close(res.phiMn_kNm, 165.4, 2.0, "φMn ≈ 165.4 kN·m")

    assert res.status == 'OK', f"Harus OK, dapat {res.status}"
    assert res.phiMn_kNm >= 150, "φMn harus >= Mu"
    print("\n  ✓ TEST 1 PASSED\n")


def test_case_2_mu_kecil():
    """Mu kecil — harus pakai As_min."""
    print("=" * 72)
    print("TEST 2 — Balok 300×500, f'c=25, fy=400, Mu=50 kN·m (kecil)")
    print("=" * 72)

    inp = FlexureInput(
        b_mm=300, h_mm=500, fc_MPa=25, fy_MPa=400,
        Mu_kNm=50, cover_mm=40, d_stirrup_mm=10, d_main_est_mm=22,
    )
    res = design_beam_flexure(inp)

    print(f"\n  As_required     = {res.As_required_mm2:.0f} mm²")
    print(f"  As_min          = {res.As_min_mm2:.0f} mm²")
    print(f"  Bars            = {res.bars['n']}D{res.bars['d']} = {res.bars['As']:.0f} mm²")
    print(f"  φMn             = {res.phiMn_kNm:.1f} kN·m")
    print(f"  Status          = {res.status}")

    # Harus pakai As_min
    assert_close(res.As_required_mm2, res.As_min_mm2, 0.1,
                 "As_req = As_min (Mu kecil)")
    assert res.status == 'OK'
    print("\n  ✓ TEST 2 PASSED\n")


def test_case_3_mu_besar():
    """Mu besar — harus NG atau butuh tulangan rangkap."""
    print("=" * 72)
    print("TEST 3 — Balok 300×500, f'c=25, fy=400, Mu=400 kN·m (besar)")
    print("=" * 72)

    inp = FlexureInput(
        b_mm=300, h_mm=500, fc_MPa=25, fy_MPa=400,
        Mu_kNm=400, cover_mm=40, d_stirrup_mm=10, d_main_est_mm=22,
    )
    res = design_beam_flexure(inp)

    print(f"\n  As_required     = {res.As_required_mm2:.0f} mm²")
    print(f"  As_max          = {res.As_max_mm2:.0f} mm²")
    print(f"  Status          = {res.status}")
    print(f"  Message         = {res.message}")

    # Harus NG (tidak cukup dengan tulangan tunggal)
    assert res.status == 'NG', "Mu besar harus NG"
    print("\n  ✓ TEST 3 PASSED\n")


def test_case_4_fc_tinggi():
    """f'c > 28 MPa — β1 berkurang sesuai SNI."""
    print("=" * 72)
    print("TEST 4 — Balok 400×600, f'c=35, fy=400, Mu=300 kN·m")
    print("=" * 72)

    inp = FlexureInput(
        b_mm=400, h_mm=600, fc_MPa=35, fy_MPa=400,
        Mu_kNm=300, cover_mm=40, d_stirrup_mm=10, d_main_est_mm=25,
    )
    res = design_beam_flexure(inp)

    print(f"\n  β1              = {0.85 - 0.05*(35-28)/7:.4f} (SNI: 0.85 untuk f'c>28)")
    print(f"  d efektif       = {res.d_mm:.1f} mm")
    print(f"  ρmin            = {res.rho_min:.6f}")
    print(f"  ρmax            = {res.rho_max:.6f}")
    print(f"  As_required     = {res.As_required_mm2:.0f} mm²")
    print(f"  Bars            = {res.bars['n']}D{res.bars['d']} = {res.bars['As']:.0f} mm²")
    print(f"  a               = {res.a_mm:.1f} mm")
    print(f"  c               = {res.c_mm:.1f} mm")
    print(f"  εt              = {res.eps_t:.5f}")
    print(f"  φ               = {res.phi:.3f}")
    print(f"  φMn             = {res.phiMn_kNm:.1f} kN·m")
    print(f"  Status          = {res.status}")

    assert res.status == 'OK'
    assert res.bars['n'] >= 2
    print("\n  ✓ TEST 4 PASSED\n")


if __name__ == '__main__':
    test_case_1()
    test_case_2_mu_kecil()
    test_case_3_mu_besar()
    test_case_4_fc_tinggi()
    print("=" * 72)
    print("  SEMUA TEST FLEXURE PASSED")
    print("=" * 72)
