"""Benchmark 2: portal 1 bentang 1 lantai, jepit, UDL di balok."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close, check_equilibrium_y


def run():
    print("=" * 72)
    print("BENCHMARK 2 — Portal 1 bentang, jepit-jepit, UDL di balok")
    print("=" * 72)

    L, H, w = 6.0, 4.0, -15.0
    E = 23500e6
    Ab, Ib = 0.30*0.50, 0.30*0.50**3/12
    Ac, Ic = 0.40*0.40, 0.40*0.40**3/12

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
    R = result['R']
    idx = result['node_idx']

    # -- Simetri reaksi vertikal --
    Ry_left  = R[3*idx[0] + 1]
    Ry_right = R[3*idx[1] + 1]
    print(f"\n  Reaksi vertikal kiri  = {Ry_left:12.4f} kN")
    print(f"  Reaksi vertikal kanan = {Ry_right:12.4f} kN")
    assert_close(Ry_left, Ry_right, 0.01, "Simetri reaksi vertikal")

    # -- Total reaksi = total beban --
    total_load = w * L  # kN (negatif)
    assert_close(Ry_left + Ry_right, -total_load, 0.1,
                 "ΣRy = |total beban|")

    # -- Keseimbangan momen joint kiri atas (node 2) --
    beam  = model.elements[0]
    col_l = model.elements[1]
    M_beam = beam._f_local[2]   # node 2 = n1 → index 2
    M_col  = col_l._f_local[5]  # node 2 = n2 → index 5
    imbalance = M_beam + M_col
    print(f"\n  M balok @node2  = {M_beam:12.4f} kN·m")
    print(f"  M kolom @node2  = {M_col:12.4f} kN·m")
    print(f"  Imbalance joint = {imbalance:.6e} kN·m")
    assert_close(imbalance, 0.0, 0.01, "Keseimbangan momen joint")

    # -- Keseimbangan momen joint kanan atas (node 3) --
    M_beam_r = beam._f_local[5]  # node 3 = n2 → index 5
    M_col_r  = model.elements[2]._f_local[5]
    imbalance_r = M_beam_r + M_col_r
    assert_close(imbalance_r, 0.0, 0.01, "Keseimbangan momen joint kanan")

    # -- Equilibrium global --
    print("\n  -- Equilibrium --")
    imb = check_equilibrium_y(model, result)
    assert_close(imb, 0.0, 0.01, "ΣFy = 0")

    print("\n  ✓ BENCHMARK 2 PASSED\n")
