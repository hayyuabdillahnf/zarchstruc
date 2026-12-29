"""Helper benchmark & perbandingan."""
import numpy as np


def relative_error(value, reference):
    if abs(reference) < 1e-12:
        return 0.0 if abs(value) < 1e-9 else float('inf')
    return abs(value - reference) / abs(reference) * 100.0


def assert_close(value, reference, tol_pct=5.0, label=''):
    err = relative_error(value, reference)
    ok = err <= tol_pct
    status = 'PASS' if ok else 'FAIL'
    print(f"  [{status}] {label:<40} "
          f"value={value:14.6f}  ref={reference:14.6f}  err={err:7.3f}%")
    if not ok:
        raise AssertionError(
            f"{label}: err {err:.3f}% > {tol_pct}% "
            f"(value={value}, ref={reference})"
        )


def check_equilibrium_y(model, result):
    """ΣFy global = 0."""
    R = result['R']
    node_idx = result['node_idx']

    total_load_y = 0.0
    for el in model.elements:
        total_load_y += el.w * el._L
    for nid, (_, Fy, _) in model._nodal_loads.items():
        total_load_y += Fy

    sum_Ry = 0.0
    for sup in model.supports:
        idx = node_idx[sup.node]
        sum_Ry += R[3*idx + 1]

    imbalance = sum_Ry + total_load_y
    print(f"  ΣFy: R={sum_Ry:12.4f} kN, beban={total_load_y:12.4f} kN, "
          f"selisih={imbalance:.6e} kN")
    return abs(imbalance)


def check_equilibrium_x(model, result):
    """ΣFx global = 0."""
    R = result['R']
    node_idx = result['node_idx']

    total_load_x = 0.0
    for nid, (Fx, _, _) in model._nodal_loads.items():
        total_load_x += Fx

    sum_Rx = 0.0
    for sup in model.supports:
        idx = node_idx[sup.node]
        sum_Rx += R[3*idx + 0]

    imbalance = sum_Rx + total_load_x
    print(f"  ΣFx: R={sum_Rx:12.4f} kN, beban={total_load_x:12.4f} kN, "
          f"selisih={imbalance:.6e} kN")
    return abs(imbalance)
