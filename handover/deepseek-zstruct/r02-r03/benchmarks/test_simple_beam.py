"""Benchmark 1: balok sederhana pin-roller vs rumus tertutup."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close, check_equilibrium_y


def run():
    print("=" * 72)
    print("BENCHMARK 1 — Balok sederhana (pin-roller), L=6m, UDL=10 kN/m")
    print("=" * 72)

    L, w = 6.0, -10.0
    E = 23500e6
    b, h = 0.30, 0.50
    A = b * h
    I = b * h**3 / 12

    # -- 2 elemen (node tengah) untuk cek M_max & Δ_max --
    model = FrameModel(
        nodes=[Node(0, 0.0, 0.0), Node(1, L/2, 0.0), Node(2, L, 0.0)],
        elements=[
            Element(0, 0, 1, 'beam', E, A, I, w),
            Element(1, 1, 2, 'beam', E, A, I, w),
        ],
        supports=[Support(0, 'pin'), Support(2, 'roller')],
    )

    result = solve(model)

    # Nilai referensi
    M_ref = w * L**2 / 8               # 45 kN·m (negatif, tanda tergantung konvensi)
    V_ref = abs(w) * L / 2             # 30 kN
    delta_ref = 5 * abs(w) * L**4 / (384 * E * I) * 1000  # mm

    print(f"\n  Referensi: M_mid={abs(M_ref):.2f} kN·m, "
          f"V={V_ref:.2f} kN, Δ={delta_ref:.4f} mm")

    # End forces elemen 0 (node 0→1)
    f0 = model.elements[0]._f_local
    # End forces elemen 1 (node 1→2)
    f1 = model.elements[1]._f_local

    # Momen ujung tumpuan harus ~0
    assert_close(abs(f0[2]), 0.0, 1.0, "M ujung kiri ≈ 0")
    assert_close(abs(f1[5]), 0.0, 1.0, "M ujung kanan ≈ 0")

    # Momen di tengah = momen ujung kanan elemen 0 (node 1)
    M_mid = abs(f0[5])
    assert_close(M_mid, abs(M_ref), 0.5, "M tengah vs wL²/8")

    # Geser di tumpuan
    V_left = abs(f0[1])
    assert_close(V_left, V_ref, 0.1, "V tumpuan kiri vs wL/2")

    # Defleksi tengah
    idx_mid = result['node_idx'][1]
    delta_mid = abs(result['u'][3*idx_mid + 1]) * 1000
    assert_close(delta_mid, delta_ref, 0.5, "Δ tengah vs 5wL⁴/(384EI)")

    # Equilibrium
    print("\n  -- Equilibrium --")
    imb = check_equilibrium_y(model, result)
    assert_close(imb, 0.0, 0.01, "ΣFy = 0")

    print("\n  ✓ BENCHMARK 1 PASSED\n")
