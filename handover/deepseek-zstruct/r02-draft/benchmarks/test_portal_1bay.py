"""Benchmark 2: portal 1 bentang 1 lantai, jepit-jepit, UDL di balok."""
import sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close, print_equilibrium


def run():
    print("=" * 70)
    print("BENCHMARK 2 — Portal 1 bentang, jepit, UDL di balok")
    print("=" * 70)

    L = 6.0
    H = 4.0
    w = -15.0  # kN/m
    E = 23500e6
    Ab, Ib = 0.30*0.50, 0.30*0.50**3/12
    Ac, Ic = 0.40*0.40, 0.40*0.40**3/12

    model = FrameModel(
        nodes=[
            Node(0, 0, 0), Node(1, L, 0),
            Node(2, 0, H), Node(3, L, H),
        ],
        elements=[
            Element(0, 2, 3, 'beam', E, Ab, Ib, w),
            Element(1, 0, 2, 'col',  E, Ac, Ic, 0),
            Element(2, 1, 3, 'col',  E, Ac, Ic, 0),
        ],
        supports=[Support(0, 'fixed'), Support(1, 'fixed')],
    )

    result = solve(model)

    # --- Cek simetri ---
    R = result['R']
    idx = result['node_idx']
    Ry0 = R[3*idx[0]+1]   # reaksi vertikal kiri
    Ry1 = R[3*idx[1]+1]   # reaksi vertikal kanan
    print(f"\n  Reaksi vertikal kiri  = {Ry0:.4f} kN")
    print(f"  Reaksi vertikal kanan = {Ry1:.4f} kN")
    assert_close(Ry0, Ry1, tol_pct=0.01, label="Simetri reaksi vertikal")

    # Total reaksi = total beban
    total_load = w * L  # negatif
    sum_R = Ry0 + Ry1
    print(f"  ΣRy = {sum_R:.4f} kN, beban = {total_load:.4f} kN")
    assert_close(sum_R, -total_load, tol_pct=0.1, label="ΣRy = |total beban|")

    # --- Cek keseimbangan momen di joint kiri atas (node 2) ---
    # Momen ujung balok (node 2) + momen ujung kolom (node 2) harus ~0
    beam = model.elements[0]
    col_l = model.elements[1]
    # beam: node 2 = n1 → f[2]; col: node 2 = n2 → f[5]
    M_beam = beam._f_local[2]
    M_col = col_l._f_local[5]
    joint_imbalance = M_beam + M_col
    print(f"\n  M balok @node2 = {M_beam:.4f} kN·m")
    print(f"  M kolom @node2 = {M_col:.4f} kN·m")
    print(f"  Imbalance joint = {joint_imbalance:.6f} kN·m")
    assert_close(joint_imbalance, 0.0, tol_pct=0.01,
                 label="Keseimbangan momen joint")

    # --- Cek deformasi ---
    delta_top = abs(result['u'][3*idx[2]+1]) * 1000  # mm (vertikal di top kiri)
    print(f"\n  Δ vertikal top kiri = {delta_top:.4f} mm")

    # Equilibrium global
    print("\n  -- Equilibrium check --")
    imbalance = print_equilibrium(model, result)
    assert_close(imbalance, 0.0, tol_pct=0.01, label="ΣFy balance")

    print("\n  ✓ BENCHMARK 2 PASSED\n")


if __name__ == '__main__':
    run()
