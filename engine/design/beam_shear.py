"""Desain geser balok SNI 2847:2019."""
import math
from dataclasses import dataclass, asdict
from .rebar import bar_area


@dataclass
class ShearInput:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    Vu_kN: float
    d_mm: float
    d_stirrup_mm: float = 10.0
    n_legs: int = 2


@dataclass
class ShearResult:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    Vu_kN: float
    d_mm: float
    Vc_kN: float
    phiVc_kN: float
    Vs_required_kN: float
    Av_mm2: float
    Av_s_required_mm2_per_mm: float
    s_required_mm: float
    s_max_mm: float
    s_used_mm: float
    Vs_provided_kN: float
    phiVn_kN: float
    status: str
    message: str

    def to_dict(self):
        return asdict(self)


def design_beam_shear(inp: ShearInput) -> ShearResult:
    b, h, fc, fy = inp.b_mm, inp.h_mm, inp.fc_MPa, inp.fy_MPa
    d, Vu = inp.d_mm, abs(inp.Vu_kN)
    phi = 0.75
    lam = 1.0

    Vc = 0.17 * lam * math.sqrt(fc) * b * d / 1000.0
    phiVc = phi * Vc
    Vs_req = max(0.0, (Vu / phi) - Vc)
    Vs_max = 0.66 * math.sqrt(fc) * b * d / 1000.0

    if Vs_req > Vs_max:
        return ShearResult(
            b, h, fc, fy, Vu, d, Vc, phiVc, Vs_req,
            0, 0, 0, 0, 0, 0, 0, 'NG',
            f"Vs_req({Vs_req:.1f}) > Vs_max({Vs_max:.1f})"
        )

    Av = inp.n_legs * bar_area(inp.d_stirrup_mm)
    s_req = Av * fy * d / (Vs_req * 1000.0) if Vs_req > 0 else 1e9

    Vs_thresh = 0.33 * math.sqrt(fc) * b * d / 1000.0
    if Vs_req <= Vs_thresh:
        s_max = min(d / 2, 600.0)
    else:
        s_max = min(d / 4, 300.0)

    s_used = max(min(s_req, s_max), 50.0)
    s_used = math.floor(s_used / 25.0) * 25.0
    s_used = max(s_used, 50.0)

    Vs_prov = Av * fy * d / s_used / 1000.0
    phiVn = phi * (Vc + Vs_prov)
    status = 'OK' if phiVn >= Vu else 'NG'
    message = 'OK' if status == 'OK' else f"φVn({phiVn:.1f}) < Vu({Vu:.1f})"

    return ShearResult(
        b, h, fc, fy, Vu, d, Vc, phiVc, Vs_req,
        Av, Av / s_used, s_req, s_max, s_used, Vs_prov, phiVn,
        status, message,
    )