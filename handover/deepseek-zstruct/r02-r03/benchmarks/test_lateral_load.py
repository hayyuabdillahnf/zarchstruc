"""Benchmark 3: portal dengan beban lateral di top."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close, check_equilibrium_x


def run():
    print("=" * 72)
    print("BENCHMARK 3 — Portal 1 bentang, beban lateral di top")
    print("=" * 72)

    L, H = 5.0, 3.5
    E = 23500e6
    Ab, Ib = 0.25*0.40, 0.25*0.40**3/12
    Ac, Ic = 0.35*0.35, 0.35*0.35**3/12
    P = 100.0  # kN, arah +x di node 2 (top kiri)

    model = FrameModel(
        nodes=[Node(0, 0, 0), Node(1, L, 0),
               Node(2, 0, H), Node(3, L, H)],
        elements=[
            Element(0, 2, 3, 'beam', E, Ab, Ib, 0),
            Element(1, 0, 2, 'col',  E, Ac, Ic, 0),
            Element(2, 1, 3, 'col',  E, Ac, Ic, 0),
        ],
        supports=[Support(0, 'fixed'), Support(1, 'fixed')],
    )
    model.add_nodal_load(2, Fx=P)

    result = solve(model)
    idx = result['node_idx']

    # -- Displacement lateral top kiri harus searah P (positif) --
    delta_lat = result['u'][3*idx[2] + 0] * 1000  # mm
    print(f"\n  Δ lateral top kiri = {delta_lat:12.4f} mm")
    assert delta_lat > 0, "Arah displacement salah (harus searah P)"
    print("  [PASS] Arah displacement searah P")

    # -- Rotasi joint top tidak nol --
    theta_top = result['u'][3*idx[2] + 2]
    print(f"  Rotasi top kiri    = {theta_top:12.6e} rad")
    assert abs(theta_top) > 1e-6, "Rotasi joint nol — mencurigakan"
    print("  [PASS] Rotasi joint top tidak nol")

    # -- ΣRx = -P --
    R = result['R']
    sum_Rx = R[3*idx[0] + 0] + R[3*idx[1] + 0]
    print(f"\n  ΣRx reaksi = {sum_Rx:12.4f} kN, P = {P} kN")
    assert_close(sum_Rx, -P, 0.01, "ΣRx = -P")

    # -- Equilibrium x --
    print("\n  -- Equilibrium --")
    imb = check_equilibrium_x(model, result)
    assert_close(imb, 0.0, 0.01, "ΣFx = 0")

    print("\n  ✓ BENCHMARK 3 PASSED\n")
