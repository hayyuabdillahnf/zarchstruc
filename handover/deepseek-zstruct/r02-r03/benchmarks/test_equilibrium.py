"""Benchmark 6: keseimbangan global ΣF=0, ΣM=0 pada berbagai model."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close, check_equilibrium_x, check_equilibrium_y


def run():
    print("=" * 72)
    print("BENCHMARK 6 — Keseimbangan global (ΣFx=0, ΣFy=0)")
    print("=" * 72)

    E = 23500e6
    Ab, Ib = 0.30*0.50, 0.30*0.50**3/12
    Ac, Ic = 0.40*0.40, 0.40*0.40**3/12

    # -- Kasus 6a: portal 2 bentang 2 lantai, UDL + lateral --
    L, H = 6.0, 3.5
    w = -15.0
    P = 80.0

    model = FrameModel(
        nodes=[
            Node(0, 0, 0), Node(1, L, 0), Node(2, 2*L, 0),
            Node(3, 0, H), Node(4, L, H), Node(5, 2*L, H),
            Node(6, 0, 2*H), Node(7, L, 2*H), Node(8, 2*L, 2*H),
        ],
        elements=[
            Element(0, 3, 4, 'beam', E, Ab, Ib, w),
            Element(1, 4, 5, 'beam', E, Ab, Ib, w),
            Element(2, 6, 7, 'beam', E, Ab, Ib, w),
            Element(3, 7, 8, 'beam', E, Ab, Ib, w),
            Element(4, 0, 3, 'col',  E, Ac, Ic, 0),
            Element(5, 1, 4, 'col',  E, Ac, Ic, 0),
            Element(6, 2, 5, 'col',  E, Ac, Ic, 0),
            Element(7, 3, 6, 'col',  E, Ac, Ic, 0),
            Element(8, 4, 7, 'col',  E, Ac, Ic, 0),
            Element(9, 5, 8, 'col',  E, Ac, Ic, 0),
        ],
        supports=[Support(0, 'fixed'), Support(1, 'fixed'), Support(2, 'fixed')],
    )
    model.add_nodal_load(6, Fx=P)
    model.add_nodal_load(7, Fx=P)

    result = solve(model)

    print("\n  -- Kasus 6a: portal 2 bentang 2 lantai + lateral --")
    imb_y = check_equilibrium_y(model, result)
    assert_close(imb_y, 0.0, 0.01, "ΣFy = 0")
    imb_x = check_equilibrium_x(model, result)
    assert_close(imb_x, 0.0, 0.01, "ΣFx = 0")

    # -- Cek ΣM terhadap origin (0,0) --
    R = result['R']
    idx = result['node_idx']
    sum_M_origin = 0.0
    for sup in model.supports:
        i = idx[sup.node]
        n = model.node_by_id(sup.node)
        Rx = R[3*i + 0]
        Ry = R[3*i + 1]
        Mz = R[3*i + 2]
        # Momen reaksi + momen dari gaya reaksi
        sum_M_origin += Mz + (n.x * Ry - n.y * Rx)

    # Momen dari beban terdistribusi
    for el in model.elements:
        if el.w == 0:
            continue
        n1 = model.node_by_id(el.n1)
        n2 = model.node_by_id(el.n2)
        xm = (n1.x + n2.x) / 2
        Fy = el.w * el._L
        sum_M_origin += xm * Fy  # r × F = xm * Fy (karena lengan vertikal)

    # Momen dari beban titik
    for nid, (Fx, Fy, Mz) in model._nodal_loads.items():
        n = model.node_by_id(nid)
        sum_M_origin += Mz + (n.x * Fy - n.y * Fx)

    print(f"  ΣM @origin = {sum_M_origin:.6e} kN·m")
    assert_close(sum_M_origin, 0.0, 0.01, "ΣM @origin = 0")

    print("\n  ✓ BENCHMARK 6 PASSED\n")
