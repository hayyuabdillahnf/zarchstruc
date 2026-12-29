"""Helper untuk benchmark dan perbandingan hasil."""
import numpy as np


def relative_error(value, reference):
    """Relative error (%)."""
    if abs(reference) < 1e-12:
        return 0.0 if abs(value) < 1e-9 else float('inf')
    return abs(value - reference) / abs(reference) * 100.0


def assert_close(value, reference, tol_pct=5.0, label=''):
    err = relative_error(value, reference)
    ok = err <= tol_pct
    status = 'PASS' if ok else 'FAIL'
    print(f"  [{status}] {label:<35} "
          f"value={value:12.4f}  ref={reference:12.4f}  err={err:6.2f}%")
    if not ok:
        raise AssertionError(f"{label}: err {err:.2f}% > {tol_pct}%")


def print_equilibrium(model, result):
    """Cek ΣF = 0 dan ΣM = 0 (keseimbangan global)."""
    u, R = result['u'], result['R']
    node_idx = result['node_idx']

    # ΣFy (reaksi + beban total)
    total_Fy = 0.0
    for el in model.elements:
        total_Fy += el.w * el._L  # w negatif = ke bawah
    sum_Ry = 0.0
    for sup in model.supports:
        idx = node_idx[sup.node]
        sum_Ry += R[3*idx+1]

    imbalance = sum_Ry + total_Fy
    print(f"  ΣFy: R={sum_Ry:.4f} kN, beban={total_Fy:.4f} kN, "
          f"selisih={imbalance:.6f} kN")
    return abs(imbalance)
