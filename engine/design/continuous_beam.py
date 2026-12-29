"""Balok menerus (2–4 bentang) — metode Clapeyron (3 momen)."""
from dataclasses import dataclass, asdict
from typing import List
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
    """Constant EI, simple end supports, identical downward UDL per span."""
    spans, w = list(inp.spans_m), inp.w_kN_per_m
    n = len(spans)
    if not 2 <= n <= 4 or not np.all(np.isfinite(spans+[w])) or min(spans) <= 0 or w < 0:
        raise ValueError("Perlu 2–4 bentang positif dan beban gravitasi finite >= 0")
    # Coupled three-moment equations; M0=Mn=0.
    A = np.zeros((n-1,n-1))
    rhs = np.zeros(n-1)
    for j in range(n-1):
        l,r = spans[j:j+2]
        A[j,j] = 2*(l+r)
        if j: A[j,j-1] = l
        if j<n-2: A[j,j+1] = r
        rhs[j] = -w*(l**3+r**3)/4
    M = [0., *np.linalg.solve(A,rhs), 0.]
    V_left, V_right, M_max = [], [], []
    for i,L in enumerate(spans):
        ml,mr = M[i:i+2]
        vl = w*L/2 + (mr-ml)/L
        vr = w*L-vl
        x = [0.,L]
        if w and 0<vl/w<L: x.append(vl/w)
        V_left.append(round(float(vl),2))
        V_right.append(round(float(vr),2))
        M_max.append(round(float(max(ml+vl*z-w*z*z/2 for z in x)),2))
    return ContinuousBeamResult(spans,w,[round(float(m),2) for m in M],
        V_left,V_right,M_max,n,'OK',f'Analisis balok menerus {n} bentang selesai')
