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
    """Preliminary normal-weight concrete, vertical stirrups.
    Conservative minimum Av/s and spacing/capacity guards; not seismic detailing.
    """
    b,h,fc,fy=inp.b_mm,inp.h_mm,inp.fc_MPa,inp.fy_MPa
    d,Vu=inp.d_mm,abs(inp.Vu_kN)
    if not all(math.isfinite(v) for v in (b,h,fc,fy,d,Vu,inp.d_stirrup_mm,inp.n_legs)) or min(b,h,fc,fy,inp.d_stirrup_mm)<=0 or not 0<d<h:
        raise ValueError("Geometri/material geser tidak valid")
    if not 20<=fc<=55 or not 280<=fy<=500 or not isinstance(inp.n_legs,int) or inp.n_legs<2:
        raise ValueError("Di luar cakupan geser preliminary")
    # Cap transverse yield credit conservatively at 420 MPa.
    fyt=min(fy,420.)
    phi=0.75
    Vc=0.17*math.sqrt(fc)*b*d/1000
    phiVc=phi*Vc
    vs_req=max(0.,Vu/phi-Vc)
    vs_max=0.66*math.sqrt(fc)*b*d/1000
    Av=inp.n_legs*bar_area(inp.d_stirrup_mm)
    min_av_s=max(0.062*math.sqrt(fc),0.35)*b/fyt
    demand_av_s=vs_req*1000/(fyt*d)
    req_av_s=max(min_av_s,demand_av_s)
    s_req=Av/req_av_s
    threshold=0.33*math.sqrt(fc)*b*d/1000
    # Start with low-demand spacing and recheck against actual Vs provided.
    s_max=min(d/2,600.) if vs_req<=threshold else min(d/4,300.)
    def fail(reason):
        return ShearResult(b,h,fc,fy,Vu,d,Vc,phiVc,vs_req,Av,0.,s_req,s_max,0.,0.,0.,'NG',reason)
    if vs_req>vs_max:
        return fail("Kebutuhan Vs melebihi batas penampang")
    s=25*math.floor(min(s_req,s_max)/25)
    if s<50:
        return fail("Spasi yang dibutuhkan di bawah batas praktis 50 mm")
    vs=Av*fyt*d/(s*1000)
    if vs>threshold:
        s_max=min(d/4,300.)
        s=25*math.floor(min(s,s_max)/25)
        if s<50: return fail("Batas spasi geser tinggi di bawah 50 mm")
        vs=Av*fyt*d/(s*1000)
    capacity=phi*(Vc+min(vs,vs_max))
    if Av/s+1e-10<req_av_s or s>s_max+1e-10 or capacity+1e-9<Vu:
        return fail("Kombinasi sengkang tidak memenuhi kebutuhan atau batas spasi")
    return ShearResult(b,h,fc,fy,Vu,d,Vc,phiVc,vs_req,Av,Av/s,s_req,s_max,s,vs,capacity,
                       'OK','OK — preliminary shear (capacity capped)')
