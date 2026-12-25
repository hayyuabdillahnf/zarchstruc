"""Balok menerus (2–4 bentang) — metode Clapeyron (3 momen)."""
from dataclasses import dataclass, asdict
from typing import List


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

    M = [0.0] * (n + 1)

    if n == 2:
        L1, L2 = spans
        M[1] = -(w * (L1**3 + L2**3) / 8) / (L1 + L2)
    elif n == 3:
        L1, L2, L3 = spans
        M[1] = -(w * (L1**3 + L2**3) / 8) / (L1 + L2)
        M[2] = -(w * (L2**3 + L3**3) / 8) / (L2 + L3)
    elif n == 4:
        L1, L2, L3, L4 = spans
        M[1] = -(w * (L1**3 + L2**3) / 8) / (L1 + L2)
        M[2] = -(w * (L2**3 + L3**3) / 8) / (L2 + L3)
        M[3] = -(w * (L3**3 + L4**3) / 8) / (L3 + L4)

    V_left, V_right, M_max = [], [], []
    for i, L in enumerate(spans):
        ML = M[i]
        MR = M[i+1]
        VL = w * L / 2 + (ML - MR) / L
        VR = w * L / 2 - (ML - MR) / L
        x_max = VL / w
        M_max_span = ML + VL * x_max - w * x_max**2 / 2
        V_left.append(round(VL, 2))
        V_right.append(round(VR, 2))
        M_max.append(round(M_max_span, 2))

    return ContinuousBeamResult(
        spans, w, [round(m, 2) for m in M],
        V_left, V_right, M_max, n,
        'OK', f'Analisis balok menerus {n} bentang selesai'
    )