"""Benchmark 1: balok sederhana vs rumus tertutup."""
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close, print_equilibrium


def run():
    print("=" * 70)
    print("BENCHMARK 1 — Balok sederhana (pin-roller), L=6m, UDL=10 kN/m")
    print("=" * 70)

    L = 6.0
    w = -10.0  # kN/m ke bawah
    E = 23500e6  # kPa
    b, h = 0.30, 0.50
    A = b * h
    I = b * h**3 / 12

    model = FrameModel(
        nodes=[Node(0, 0.0, 0.0), Node(1, L, 0.0)],
        elements=[Element(0, 0, 1, 'beam', E, A, I, w)],
        supports=[Support(0, 'pin'), Support(1, 'roller')],
    )

    result = solve(model)
    f = model.elements[0]._f_local  # [N1, V1, M1, N2, V2, M2]

    # --- Nilai referensi (closed-form) ---
    M_ref = w * L**2 / 8          # 45 kN·m
    V_ref = abs(w) * L / 2         # 30 kN
    # Defleksi midspan via rumus; pakai displacement node tengah
    # (tapi model kita 2 node — perlu node tengah untuk cek Δ)
    # Solusi: cek Δ di node 1 (ujung) = 0 harusnya; Δ_max di tengah ≈ 5wL⁴/384EI
    delta_ref = 5 * abs(w) * L**4 / (384 * E * I) * 1000  # mm

    print(f"\n  Referensi: M={M_ref:.2f} kN·m, V={V_ref:.2f} kN, "
          f"Δ={delta_ref:.3f} mm")

    # End forces — untuk pin-roller, momen ujung harus ~0
    M1 = abs(f[2]); M2 = abs(f[5])
    V1 = abs(f[1]); V2 = abs(f[4])

    print(f"  Hasil:     M1={M1:.4f}, M2={M2:.4f}, V1={V1:.4f}, V2={V2:.4f}")

    assert_close(M1, 0.0, tol_pct=1.0, label="M ujung 1 (harus ≈ 0)")
    assert_close(M2, 0.0, tol_pct=1.0, label="M ujung 2 (harus ≈ 0)")
    assert_close(V1, V_ref, tol_pct=0.1, label="V ujung 1 (reaksi)")
    assert_close(V2, V_ref, tol_pct=0.1, label="V ujung 2 (reaksi)")

    # Untuk M_max di tengah, kita perlu interpolasi karena
    # end force saja tidak cukup — tetapi kita bisa cek M di tengah
    # dengan menambah node tengah.
    # Solusi: gunakan 2 elemen (node tengah di L/2).
    print("\n  -- Sub-test: 2 elemen (node tengah) untuk cek M_max --")
    model2 = FrameModel(
        nodes=[Node(0, 0, 0), Node(1, L/2, 0), Node(2, L, 0)],
        elements=[
            Element(0, 0, 1, 'beam', E, A, I, w),
            Element(1, 1, 2, 'beam', E, A, I, w),
        ],
        supports=[Support(0, 'pin'), Support(2, 'roller')],
    )
    result2 = solve(model2)
    # M di tengah = M ujung elemen 0 (node 2) = f[2]
    M_mid = abs(model2.elements[0]._f_local[2])
    print(f"  M tengah (dari 2 elemen) = {M_mid:.4f} kN·m")
    assert_close(M_mid, M_ref, tol_pct=0.5, label="M tengah vs wL²/8")

    # Cek Δ tengah
    idx_mid = result2['node_idx'][1]
    delta_mid = abs(result2['u'][3*idx_mid+1]) * 1000  # mm
    print(f"  Δ tengah (dari 2 elemen) = {delta_mid:.4f} mm")
    assert_close(delta_mid, delta_ref, tol_pct=0.5, label="Δ tengah vs 5wL⁴/384EI")

    # Equilibrium
    print("\n  -- Equilibrium check --")
    imbalance = print_equilibrium(model, result)
    assert_close(imbalance, 0.0, tol_pct=0.01, label="ΣFy balance")

    print("\n  ✓ BENCHMARK 1 PASSED\n")


if __name__ == '__main__':
    run()
