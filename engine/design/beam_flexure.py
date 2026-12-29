"""Desain lentur balok SNI 2847:2019."""
import math
from dataclasses import dataclass, asdict
from .sni_2847 import (beta1, phi_flexure, rho_min_beam,
                       rho_max_tension_controlled, effective_depth,
                       min_clear_spacing, EPS_CU)
from .rebar import REBAR_DIAMETERS, bar_area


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
    """Preliminary rectangular singly-reinforced beam; one layer only.
    Not full SNI compliance, seismic detailing or construction design.
    """
    b,h,fc,fy = inp.b_mm,inp.h_mm,inp.fc_MPa,inp.fy_MPa
    Mu = abs(inp.Mu_kNm)
    cover,ds,agg = inp.cover_mm,inp.d_stirrup_mm,inp.d_agg_mm
    vals=(b,h,fc,fy,Mu,cover,ds,agg,inp.d_main_est_mm)
    if not all(math.isfinite(v) for v in vals) or min(b,h,fc,fy,ds,agg,inp.d_main_est_mm)<=0 or cover<0:
        raise ValueError("Input lentur harus finite dan geometri/material positif")
    if not 20 <= fc <= 55 or not 280 <= fy <= 500:
        raise ValueError("Di luar cakupan material kalkulator preliminary (fc 20–55, fy 280–500 MPa)")
    rmin,rmax = rho_min_beam(fc,fy),rho_max_tension_controlled(fc,fy)
    d0=effective_depth(h,cover,ds,inp.d_main_est_mm)
    if d0<=0:
        return _fail(inp,0,rmin,rmax,0,0,"Kedalaman efektif tidak positif")
    choices=[]
    for db in REBAR_DIAMETERS:
        d=effective_depth(h,cover,ds,db)
        if d<=0: continue
        amin,amax=rmin*b*d,rmax*b*d
        term=1-2*Mu*1e6/(0.9*b*d*d*0.85*fc)
        if term<0: continue
        # Numerically stable quadratic root.
        req=max(amin, (2*Mu*1e6/(0.9*fy*d))/(1+math.sqrt(term)))
        n=max(2,math.ceil(req/bar_area(db)))
        As=n*bar_area(db)
        spacing=min_clear_spacing(db,agg)
        width=n*db+(n-1)*spacing+2*(cover+ds)
        if As>amax+1e-8 or width>b+1e-8: continue
        a=As*fy/(0.85*fc*b)
        c=a/beta1(fc)
        et=EPS_CU*(d-c)/c
        if et<0.005-1e-10: continue
        phi=phi_flexure(et,fy)
        Mn=As*fy*(d-a/2)/1e6
        if phi*Mn+1e-9<Mu: continue
        bars={'n':n,'d':db,'As':As,'excess_pct':(As-req)/req*100}
        result=FlexureResult(b,h,fc,fy,Mu,d,rmin,rmax,amin,amax,req,bars,As,
            a,c,et,phi,Mn,phi*Mn,'OK','OK — preliminary one-layer flexure',
            True,n,True)
        choices.append(result)
    if not choices:
        return _fail(inp,d0,rmin,rmax,rmin*b*d0,rmax*b*d0,
                     "Tidak ada konfigurasi satu lapis yang memenuhi kapasitas, As dan spasi")
    # Preferred diameter only if all checks pass; otherwise least valid area.
    return min(choices,key=lambda r:(r.bars['d']!=inp.d_main_est_mm,r.As_provided_mm2))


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