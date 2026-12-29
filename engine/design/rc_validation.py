"""Limited rectangular RC beam check; SI mm, MPa, kN, kNm.
Normal-weight nonprestressed, single tension layer, vertical two-leg stirrups.
No axial force, torsion, seismic detailing, serviceability or anchorage checks.
"""
from dataclasses import dataclass
import math
from engine.loads.gravity import gravity_line_load, STRENGTH, COMBINATIONS
from .beam_flexure import FlexureInput, design_beam_flexure
from .beam_shear import ShearInput, design_beam_shear

@dataclass(frozen=True)
class RCLayout:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    fyt_MPa: float
    cover_mm: float
    n_bars: int
    db_mm: float
    ds_mm: float
    s_mm: float
    aggregate_mm: float = 20.

def check_rc_layout(layout, Mu_kNm, Vu_kN):
    x=layout
    values=(x.b_mm,x.h_mm,x.fc_MPa,x.fy_MPa,x.fyt_MPa,x.cover_mm,x.db_mm,
            x.ds_mm,x.s_mm,x.aggregate_mm,Mu_kNm,Vu_kN)
    if not all(math.isfinite(v) for v in values) or min(values[:-2])<=0:
        raise ValueError("Finite positive geometry and materials required")
    if not (20<=x.fc_MPa<=55 and 280<=x.fy_MPa<=500 and 280<=x.fyt_MPa<=500):
        raise ValueError("Material outside preliminary scope")
    if not isinstance(x.n_bars,int) or isinstance(x.n_bars,bool) or x.n_bars<2:
        raise ValueError("At least two tension bars required")
    b,h,fc,fy=x.b_mm,x.h_mm,x.fc_MPa,x.fy_MPa
    d=h-x.cover_mm-x.ds_mm-x.db_mm/2
    if not 0<d<h: raise ValueError("Invalid effective depth")
    As=x.n_bars*math.pi*x.db_mm**2/4
    beta=max(.65,min(.85,.85-.05*(fc-28)/7))
    a=As*fy/(.85*fc*b)
    c=a/beta
    eps=.003*(d-c)/c
    amin=max(.25*math.sqrt(fc),1.4)*b*d/fy
    clear=(b-2*(x.cover_mm+x.ds_mm)-x.n_bars*x.db_mm)/(x.n_bars-1)
    clear_min=max(25.,x.db_mm,4*x.aggregate_mm/3)
    # Conservative tension-controlled limit, matching v2.1.
    strain_limit=max(.005,fy/200000+.003)
    phiMn=.9*As*fy*(d-a/2)/1e6 if eps>=strain_limit else 0.
    fyt=min(x.fyt_MPa,420.)
    Av=2*math.pi*x.ds_mm**2/4
    Vc=.17*math.sqrt(fc)*b*d/1000
    Vs=Av*fyt*d/(x.s_mm*1000)
    vsmax=.66*math.sqrt(fc)*b*d/1000
    smax=min(d/2,600.) if Vs<=.33*math.sqrt(fc)*b*d/1000 else min(d/4,300.)
    phiVn=.75*(Vc+min(Vs,vsmax))
    checks={'minimum_As':As>=amin,'tension_controlled':eps>=strain_limit,
            'clear_spacing':clear>=clear_min,'flexural_strength':phiMn>=abs(Mu_kNm),
            'minimum_Av_s':Av/x.s_mm>=max(.062*math.sqrt(fc),.35)*b/fyt,
            'stirrup_spacing':50<=x.s_mm<=smax,'shear_strength':phiVn>=abs(Vu_kN)}
    return dict(status='PASS_LIMITED' if all(checks.values()) else 'NG',checks=checks,
                d_mm=d,As_mm2=As,As_min_mm2=amin,clear_mm=clear,clear_min_mm=clear_min,
                eps_t=eps,eps_t_limit=strain_limit,phiMn_kNm=phiMn,Vc_kN=Vc,Vs_kN=Vs,
                phiVn_kN=phiVn,s_max_mm=smax,Mu_kNm=abs(Mu_kNm),Vu_kN=abs(Vu_kN))

def design_gravity_beam(length_m,b_mm,h_mm,fc_MPa,fy_MPa,fyt_MPa,cover_mm,loads):
    """Simply supported full-span UDL. All dead/live inputs unfactored."""
    if not all(math.isfinite(v) and v>0 for v in (length_m,b_mm,h_mm)):
        raise ValueError("Positive finite span and section required")
    q=gravity_line_load(b_mm*h_mm/1e6,loads)
    combos={}
    for name,(fd,fl) in COMBINATIONS.items():
        w=fd*q['D_kN_m']+fl*q['L_kN_m']
        combos[name]={'w_kN_m':w,'M_kNm':w*length_m**2/8,'V_kN':w*length_m/2}
    governing=max(STRENGTH,key=lambda k:combos[k]['w_kN_m'])
    demand=combos[governing]
    flex=design_beam_flexure(FlexureInput(b_mm,h_mm,fc_MPa,fy_MPa,demand['M_kNm'],cover_mm))
    shear=design_beam_shear(ShearInput(b_mm,h_mm,fc_MPa,fyt_MPa,demand['V_kN'],flex.d_mm)) if flex.d_mm>0 and flex.status=='OK' else None
    layout=check=None
    if flex.status=='OK' and shear is not None and shear.status=='OK':
        layout=RCLayout(b_mm,h_mm,fc_MPa,fy_MPa,fyt_MPa,cover_mm,flex.bars['n'],flex.bars['d'],10.,shear.s_used_mm)
        check=check_rc_layout(layout,demand['M_kNm'],demand['V_kN'])
    return dict(status=check['status'] if check else 'NG',loads=q,combinations=combos,
                governing=governing,layout=layout,check=check,flexure=flex,shear=shear)
