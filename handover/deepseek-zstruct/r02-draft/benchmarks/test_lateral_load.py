"""Benchmark 3: portal 1 bentang dengan beban lateral di top."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close


def run():
    print("=" * 70)
    print("BENCHMARK 3 — Portal dengan beban lateral di top")
    print("=" * 70)

    L, H = 5.0, 3.5
    E = 23500e6
    Ab, Ib = 0.25*0.40, 0.25*0.40**3/12
    Ac, Ic = 0.35*0.35, 0.35*0.35**3/12
    P = 100.0  # kN lateral di top kiri

    model = FrameModel(
        nodes=[
            Node(0, 0, 0), Node(1, L, 0),
            Node(2, 0, H), Node(3, L, H),
        ],
        elements=[
            Element(0, 2, 3, 'beam', E, Ab, Ib, 0),
            Element(1, 0, 2, 'col',  E, Ac, Ic, 0),
            Element(2, 1, 3, 'col',  E, Ac, Ic, 0),
        ],
        supports=[Support(0, 'fixed'), Support(1, 'fixed')],
    )

    # Tambahkan beban lateral P di node 2 (arah +x)
    # Solver kita belum punya API beban titik; tambahkan lewat F langsung.
    # Untuk benchmark, kita modifikasi solve() lokal dengan bypass:
    # -> gunakan solve_with_nodal_load()

    from engine.solver import (element_stiffness_local, transformation_matrix,
                                fixed_end_forces_udl)
    import numpy as np
    from engine.solver import compute_summary

    # --- Assembly manual dengan nodal load ---
    n_dof = len(model.nodes) * 3
    node_idx = {n.id: i for i, n in enumerate(model.nodes)}
    K = np.zeros((n_dof, n_dof))
    F = np.zeros(n_dof)

    for el in model.elements:
        n1 = model.node_by_id(el.n1); n2 = model.node_by_id(el.n2)
        dx, dy = n2.x - n1.x, n2.y - n1.y
        L_el = np.hypot(dx, dy); c, s = dx/L_el, dy/L_el
        k_loc = element_stiffness_local(el.E, el.A, el.I, L_el)
        T = transformation_matrix(c, s)
        k_glob = T.T @ k_loc @ T
        dof = [3*node_idx[el.n1]+0, 3*node_idx[el.n1]+1, 3*node_idx[el.n1]+2,
               3*node_idx[el.n2]+0, 3*node_idx[el.n2]+1, 3*node_idx[el.n2]+2]
        K[np.ix_(dof, dof)] += k_glob
        el._dof = dof; el._T = T; el._k_loc = k_loc
        el._fef_local = np.zeros(6); el._L = L_el

    # Beban lateral
    F[3*node_idx[2] + 0] += P

    # BC
    restrained = np.zeros(n_dof, dtype=bool)
    for sup in model.supports:
        i = node_idx[sup.node]
        restrained[3*i:3*i+3] = True
    free_idx = np.where(~restrained)[0]

    uf = np.linalg.solve(K[np.ix_(free_idx, free_idx)], F[free_idx])
    u = np.zeros(n_dof); u[free_idx] = uf

    # Cek: displacement lateral top kiri
    delta_lat = u[3*node_idx[2]+0] * 1000  # mm
    print(f"\n  Δ lateral top kiri = {delta_lat:.4f} mm")

    # Cek arah: harus positif (searah P)
    assert delta_lat > 0, "Arah displacement salah"
    print(f"  [PASS] Arah displacement sesuai arah beban")

    # Cek rotasi: balok harus berotasi (tidak nol)
    theta_top = u[3*node_idx[2]+2]
    print(f"  Rotasi top kiri = {theta_top:.6f} rad")
    assert abs(theta_top) > 1e-6, "Rotasi tidak nol — ada yang salah"
    print(f"  [PASS] Rotasi joint top tidak nol")

    # Cek reaksi horizontal = P
    R = K @ u - F
    Rx_total = R[3*node_idx[0]+0] + R[3*node_idx[1]+0]
    print(f"  ΣRx reaksi = {Rx_total:.4f} kN, P = {P} kN")
    assert_close(Rx_total, -P, tol_pct=0.01, label="ΣRx = -P")

    print("\n  ✓ BENCHMARK 3 PASSED\n")


if __name__ == '__main__':
    run()
