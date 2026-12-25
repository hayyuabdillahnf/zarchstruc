"""Desain lentur balok SNI 2847:2019."""
import math
from dataclasses import dataclass, asdict
from .sni_2847 import (beta1, phi_flexure, rho_min_beam,
                       rho_max_tension_controlled, effective_depth,
                       min_clear_spacing, EPS_CU)
from .rebar import select_bars, bar_area


@dataclass
class FlexureInput:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    Mu_kNm: float
    cover_mm: float = 40.0
    d_stirrup_mm: float = 10.0
    d_main_est_mm: float = 22.0
    d_agg_mm: float = 20.0


@dataclass
class FlexureResult:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    Mu_kNm: float
    d_mm: float
    rho_min: float
    rho_max: float
    As_min_mm2: float
    As_max_mm2: float
    As_required_mm2: float
    bars: dict
    As_provided_mm2: float
    a_mm: float
    c_mm: float
    eps_t: float
    phi: float
    Mn_kNm: float
    phiMn_kNm: float
    status: str
    message: str
    spacing_ok: bool
    n_bars_per_layer: int
    width_check_ok: bool

    def to_dict(self):
        return asdict(self)


def design_beam_flexure(inp: FlexureInput) -> FlexureResult:
    b, h, fc, fy = inp.b_mm, inp.h_mm, inp.fc_MPa, inp.fy_MPa
    Mu = abs(inp.Mu_kNm)
    d = effective_depth(h, inp.cover_mm, inp.d_stirrup_mm, inp.d_main_est_mm)

    rmin = rho_min_beam(fc, fy)
    rmax = rho_max_tension_controlled(fc, fy)
    As_min = rmin * b * d
    As_max = rmax * b * d

    phi_a = 0.90
    Rn = Mu * 1e6 / (phi_a * b * d**2)
    term = 1.0 - 2.0 * Rn / (0.85 * fc)
    if term < 0:
        return _fail(inp, d, rmin, rmax, As_min, As_max,
                     "Penampang terlalu kecil untuk Mu")
    rho_req = (0.85 * fc / fy) * (1.0 - math.sqrt(term))
    As_req = max(rho_req * b * d, As_min)

    if As_req > As_max:
        return _fail(inp, d, rmin, rmax, As_min, As_max,
                     f"As_req({As_req:.0f}) > As_max({As_max:.0f})")

    bars = select_bars(As_req, min_n=2, prefer_d=inp.d_main_est_mm)
    if bars is None:
        return _fail(inp, d, rmin, rmax, As_min, As_max, "Tidak ada batang cocok")
    As_prov = bars['As']
    d = effective_depth(h, inp.cover_mm, inp.d_stirrup_mm, bars['d'])

    a = As_prov * fy / (0.85 * fc * b)
    c = a / beta1(fc)
    eps_t = EPS_CU * (d - c) / c
    phi = phi_flexure(eps_t, fy)
    Mn = As_prov * fy * (d - a / 2) / 1e6
    phiMn = phi * Mn

    status = 'OK' if phiMn >= Mu else 'NG'
    message = "OK" if status == 'OK' else f"φMn({phiMn:.1f}) < Mu({Mu:.1f})"

    n_bars = bars['n']
    d_bar = bars['d']
    min_sp = min_clear_spacing(d_bar, inp.d_agg_mm)
    max_layer = max(1, int((b - 2*inp.cover_mm - 2*inp.d_stirrup_mm + min_sp) / (d_bar + min_sp)))
    n_layers = math.ceil(n_bars / max_layer)
    spacing_ok = n_layers == 1
    width_ok = (n_bars * d_bar + max(n_bars-1, 0) * min_sp + 2*inp.cover_mm + 2*inp.d_stirrup_mm) <= b

    return FlexureResult(
        b_mm=b, h_mm=h, fc_MPa=fc, fy_MPa=fy, Mu_kNm=Mu, d_mm=d,
        rho_min=rmin, rho_max=rmax, As_min_mm2=As_min, As_max_mm2=As_max,
        As_required_mm2=As_req, bars=bars, As_provided_mm2=As_prov,
        a_mm=a, c_mm=c, eps_t=eps_t, phi=phi, Mn_kNm=Mn, phiMn_kNm=phiMn,
        status=status, message=message, spacing_ok=spacing_ok,
        n_bars_per_layer=n_bars if n_layers == 1 else -1,
        width_check_ok=width_ok,
    )


def _fail(inp, d, rmin, rmax, As_min, As_max, msg):
    return FlexureResult(
        b_mm=inp.b_mm, h_mm=inp.h_mm, fc_MPa=inp.fc_MPa,
        fy_MPa=inp.fy_MPa, Mu_kNm=abs(inp.Mu_kNm), d_mm=d,
        rho_min=rmin, rho_max=rmax, As_min_mm2=As_min, As_max_mm2=As_max,
        As_required_mm2=0.0, bars={}, As_provided_mm2=0.0,
        a_mm=0.0, c_mm=0.0, eps_t=0.0, phi=0.65,
        Mn_kNm=0.0, phiMn_kNm=0.0, status='NG', message=msg,
        spacing_ok=False, n_bars_per_layer=-1, width_check_ok=False,
    )