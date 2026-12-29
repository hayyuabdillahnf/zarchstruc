"""Balok menerus (2–4 bentang) — metode Clapeyron (3 momen)."""
from dataclasses import dataclass, asdict
from typing import List
import math
import numpy as np


@dataclass
class ContinuousBeamInput:
    spans_m: List[float]
    w_kN_per_m: float


@dataclass
class ContinuousBeamResult:
    spans_m: List[float]
    w_kN_per_m: float
    M_support_kNm: List[float]
    V_left_kN: List[float]
    V_right_kN: List[float]
    M_max_span_kNm: List[float]
    n_spans: int
    status: str
    message: str

    def to_dict(self):
        return asdict(self)


def analyze_continuous_beam(inp: ContinuousBeamInput) -> ContinuousBeamResult:
    spans = inp.spans_m
    w = inp.w_kN_per_m
    n = len(spans)

    if n < 2:
        raise ValueError("Minimal 2 bentang")
    if n > 4:
        raise ValueError("Maksimal 4 bentang untuk versi ini")

    # Constant EI, simple end supports, no settlement, same downward UDL.
    if not all(math.isfinite(L) and L > 0 for L in spans):
        raise ValueError("Bentang harus positif dan finite")
    if not math.isfinite(w) or w < 0:
        raise ValueError("Beban UDL harus non-negatif (arah ke bawah)")
    A = np.zeros((n-1, n-1))
    rhs = np.zeros(n-1)
    for j in range(n-1):
        L1, L2 = spans[j:j+2]
        A[j,j] = 2*(L1+L2)
        if j > 0:
            A[j,j-1] = L1
        if j < n-2:
            A[j,j+1] = L2
        rhs[j] = -w*(L1**3+L2**3)/4
    M = [0.0, *np.linalg.solve(A, rhs).tolist(), 0.0]

    V_left, V_right, M_max = [], [], []
    for i, L in enumerate(spans):
        ML, MR = M[i:i+2]
        VL = w*L/2 + (MR-ML)/L
        VR = w*L - VL
        xs = [0.0, L]
        if w and 0 < VL/w < L:
            xs.append(VL/w)
        M_max_span = max(ML+VL*x-w*x*x/2 for x in xs)
        V_left.append(round(VL, 2))
        V_right.append(round(VR, 2))
        M_max.append(round(M_max_span, 2))

    return ContinuousBeamResult(
        spans, w, [round(m, 2) for m in M],
        V_left, V_right, M_max, n,
        'OK', f'Analisis balok menerus {n} bentang selesai'
    )