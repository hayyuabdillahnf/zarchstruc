"""Test desain geser balok SNI 2847:2019."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.design.beam_shear import ShearInput, design_beam_shear
from engine.validation import assert_close


def test_case_1():
    print("=" * 72)
    print("TEST 1 — Balok 300×500, f'c=25, fy=400, Vu=100 kN, d=439")
    print("=" * 72)

    inp = ShearInput(
        b_mm=300, h_mm=500, fc_MPa=25, fy_MPa=400,
        Vu_kN=100, d_mm=439,
        d_stirrup_mm=10, n_legs=2,
    )
    res = design_beam_shear(inp)

    print(f"\n  Vc              = {res.Vc_kN:.1f} kN")
    print(f"  φVc             = {res.phiVc_kN:.1f} kN")
    print(f"  Vs_required     = {res.Vs_required_kN:.1f} kN")
    print(f"  Av              = {res.Av_mm2:.1f} mm² (2 kaki D10)")
    print(f"  s_required      = {res.s_required_mm:.0f} mm")
    print(f"  s_max           = {res.s_max_mm:.0f} mm")
    print(f"  s_used          = {res.s_used_mm:.0f} mm")
    print(f"  Vs_provided     = {res.Vs_provided_kN:.1f} kN")
    print(f"  φVn             = {res.phiVn_kN:.1f} kN")
    print(f"  Status          = {res.status}")

    # Cek manual
    Vc_manual = 0.17 * (25**0.5) * 300 * 439 / 1000  # = 111.9 kN
    assert_close(res.Vc_kN, Vc_manual, 0.1, "Vc ≈ 111.9 kN")

    # φVc = 0.75 * 111.9 = 83.9 kN
    # Vu = 100 > φVc/2 = 42 → perlu tulangan geser
    # Vs_req = 100/0.75 - 111.9 = 133.3 - 111.9 = 21.4 kN
    assert_close(res.Vs_required_kN, 21.4, 2.0, "Vs_req ≈ 21.4 kN")

    assert res.status == 'OK'
    print("\n  ✓ TEST 1 PASSED\n")


def test_case_2_tanpa_sengkang():
    """Vu kecil — tidak butuh sengkang secara teori (tapi tetap minimum)."""
    print("=" * 72)
    print("TEST 2 — Balok 300×500, Vu=30 kN (kecil)")
    print("=" * 72)

    inp = ShearInput(
        b_mm=300, h_mm=500, fc_MPa=25, fy_MPa=400,
        Vu_kN=30, d_mm=439, d_stirrup_mm=10, n_legs=2,
    )
    res = design_beam_shear(inp)

    print(f"\n  Vc              = {res.Vc_kN:.1f} kN")
    print(f"  φVc             = {res.phiVc_kN:.1f} kN")
    print(f"  Vu              = {res.Vu_kN:.1f} kN")
    print(f"  Vs_required     = {res.Vs_required_kN:.1f} kN")
    print(f"  s_used          = {res.s_used_mm:.0f} mm")
    print(f"  Status          = {res.status}")

    assert res.Vs_required_kN == 0, "Vu < φVc → Vs_req = 0"
    assert res.status == 'OK'
    print("\n  ✓ TEST 2 PASSED\n")


def test_case_3_vu_besar():
    """Vu sangat besar — harus NG."""
    print("=" * 72)
    print("TEST 3 — Balok 300×500, Vu=300 kN (besar)")
    print("=" * 72)

    inp = ShearInput(
        b_mm=300, h_mm=500, fc_MPa=25, fy_MPa=400,
        Vu_kN=300, d_mm=439, d_stirrup_mm=10, n_legs=2,
    )
    res = design_beam_shear(inp)

    print(f"\n  Vs_required     = {res.Vs_required_kN:.1f} kN")
    print(f"  Vs_max          = {0.66*25**0.5*300*439/1000:.1f} kN")
    print(f"  Status          = {res.status}")
    print(f"  Message         = {res.message}")

    assert res.status == 'NG', "Vu besar harus NG"
    print("\n  ✓ TEST 3 PASSED\n")


if __name__ == '__main__':
    test_case_1()
    test_case_2_tanpa_sengkang()
    test_case_3_vu_besar()
    print("=" * 72)
    print("  SEMUA TEST SHEAR PASSED")
    print("=" * 72)
