"""Gravity-only model. Units: m, kN, kN/m, kN/m², kN/m³.
No default occupancy loads, density or geometry inferred by the engine.
Signed global gravity is projected into the member local coordinate system.
"""
from dataclasses import dataclass, asdict, replace
import math
from typing import Optional
from engine.design.portal_2d import solve_portal_2d

# Two strength combinations reduced to D,L only; D+L is a nominal
# service case, not a full serviceability/load-patterning check.
COMBINATIONS = {
    'D': (1.,0.), 'L': (0.,1.), 'D+L': (1.,1.),
    '1.4D': (1.4,0.), '1.2D+1.6L': (1.2,1.6),
}
STRENGTH = ('1.4D','1.2D+1.6L')

def _nonnegative(*values):
    if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<0 for x in values):
        raise ValueError('Expected finite nonnegative numeric values')

def one_way_width(left_span_m, right_span_m):
    """Use 0 for a missing adjacent slab bay. Caller defines spans."""
    _nonnegative(left_span_m,right_span_m)
    return (left_span_m+right_span_m)/2

@dataclass(frozen=True)
class FloorStrip:
    width_m: float
    slab_thickness_m: float
    slab_unit_weight_kN_m3: float
    superimposed_dead_kN_m2: float
    live_kN_m2: float

@dataclass(frozen=True)
class WallStrip:
    height_m: float
    thickness_m: float
    unit_weight_kN_m3: float
    # Uniform full-height wall; openings/concentrated loads not modeled.

@dataclass(frozen=True)
class MemberGravity:
    element_id: int
    unit_weight_kN_m3: float
    # If slab volume overlaps beam, specify net self-weight area explicitly.
    self_weight_area_m2: Optional[float] = None
    floor: Optional[FloorStrip] = None
    wall: Optional[WallStrip] = None
    extra_dead_kN_m: float = 0.
    extra_live_kN_m: float = 0.

def gravity_line_load(area_m2, inp):
    """Positive downward magnitudes, each component shown separately."""
    _nonnegative(area_m2,inp.unit_weight_kN_m3,inp.extra_dead_kN_m,inp.extra_live_kN_m)
    if area_m2<=0: raise ValueError('Section area must be positive')
    net = area_m2 if inp.self_weight_area_m2 is None else inp.self_weight_area_m2
    _nonnegative(net)
    if net>area_m2: raise ValueError('Net self-weight area exceeds gross section area')
    slab=finish=live=wall=0.
    if inp.floor is not None:
        f=inp.floor
        _nonnegative(f.width_m,f.slab_thickness_m,f.slab_unit_weight_kN_m3,
                     f.superimposed_dead_kN_m2,f.live_kN_m2)
        if f.width_m<=0: raise ValueError('Tributary width must be positive')
        if f.slab_thickness_m>0 and f.slab_unit_weight_kN_m3<=0:
            raise ValueError('Slab unit weight is required when slab thickness is positive')
        slab=f.width_m*f.slab_thickness_m*f.slab_unit_weight_kN_m3
        finish=f.width_m*f.superimposed_dead_kN_m2
        live=f.width_m*f.live_kN_m2
    if inp.wall is not None:
        w=inp.wall
        _nonnegative(w.height_m,w.thickness_m,w.unit_weight_kN_m3)
        if w.height_m>0 and (w.thickness_m<=0 or w.unit_weight_kN_m3<=0):
            raise ValueError('Wall thickness and unit weight required for positive height')
        wall=w.height_m*w.thickness_m*w.unit_weight_kN_m3
    member=net*inp.unit_weight_kN_m3
    data={'member_self_kN_m':member,'slab_kN_m':slab,'superimposed_kN_m':finish,
          'wall_kN_m':wall,'extra_dead_kN_m':inp.extra_dead_kN_m,
          'floor_live_kN_m':live,'extra_live_kN_m':inp.extra_live_kN_m,
          'D_kN_m':member+slab+finish+wall+inp.extra_dead_kN_m,
          'L_kN_m':live+inp.extra_live_kN_m}
    if not all(math.isfinite(v) for v in data.values()): raise ValueError('Load overflow')
    return data

@dataclass
class GravityResult:
    breakdown: dict
    combinations: dict
    strength_envelope: dict
    # Each combo includes total vertical force, support reaction, residual and full solver object.

def analyze_gravity(nodes,elements,loads):
    """One record per member; missing or duplicate loads rejected.
    Existing element UDLs must be zero to avoid double counting. No nodal
    loads here, and floor/wall/other line loads only on horizontal beams.
    """
    nodes,elements,loads=list(nodes),list(elements),list(loads)
    lookup={n.id:n for n in nodes}
    es={e.id:e for e in elements}
    by={l.element_id:l for l in loads}
    if len(lookup)!=len(nodes) or len(es)!=len(elements) or len(by)!=len(loads) or set(es)!=set(by) or not es:
        raise ValueError('Exactly one unique gravity record is required per element')
    breakdown={}
    for eid,e in es.items():
        if e.n1 not in lookup or e.n2 not in lookup: raise ValueError('Unknown node')
        n1,n2=lookup[e.n1],lookup[e.n2]
        dx,dy=n2.x-n1.x,n2.y-n1.y
        length=math.hypot(dx,dy)
        if not math.isfinite(length) or length<=0: raise ValueError('Invalid length')
        if e.w_kN_per_m!=0 or e.wx_kN_per_m!=0:
            raise ValueError('Clear existing element loads before gravity assembly')
        l=by[eid]
        if abs(dy)>1e-9*length and (l.floor is not None or l.wall is not None or l.extra_dead_kN_m or l.extra_live_kN_m):
            raise ValueError('Floor/wall/extra line loads must be on horizontal members; columns receive self-weight')
        data=gravity_line_load(e.A_m2,l)
        data.update(length_m=length,cos_x=dx/length,sin_x=dy/length,
                    D_kN=data['D_kN_m']*length,L_kN=data['L_kN_m']*length)
        breakdown[eid]=data
    combos={}
    for name,(fd,fl) in COMBINATIONS.items():
        model=[]
        total=0.
        total_m=0.
        for eid,e in es.items():
            row=breakdown[eid]
            q=fd*row['D_kN_m']+fl*row['L_kN_m']
            # T transforms (0,-q) into (-q*sin,-q*cos).
            model.append(replace(e,w_kN_per_m=-q*row['cos_x'],wx_kN_per_m=-q*row['sin_x']))
            force=q*row['length_m']
            total+=force
            total_m-=force*(lookup[e.n1].x+lookup[e.n2].x)/2
        result=solve_portal_2d(nodes,model)
        R=result.reactions_raw
        rx=sum(x['Rx_kN'] for x in R.values())
        ry=sum(x['Ry_kN'] for x in R.values())
        rm=sum(x['Mz_kNm']+lookup[i].x*x['Ry_kN']-lookup[i].y*x['Rx_kN'] for i,x in R.items())
        scale=max(1.,total)
        mscale=max(1.,abs(total_m),scale*max((abs(n.x)+abs(n.y) for n in nodes),default=1.))
        if abs(rx)>1e-6*scale or abs(ry-total)>1e-6*scale or abs(rm+total_m)>1e-6*mscale:
            raise ValueError('Global equilibrium failed')
        combos[name]={'fD':fd,'fL':fl,'total_down_kN':total,'sum_Ry_kN':ry,
                      'imbalance_kN':ry-total,'moment_imbalance_kNm':rm+total_m,'result':result}
    env={}
    for eid in es:
        item={}
        for k in ('M_min_kNm','M_max_kNm','V_min_kN','V_max_kN','N_min_kN','N_max_kN'):
            choose=min if '_min_' in k else max
            governing=choose(STRENGTH,key=lambda name:combos[name]['result'].member_results[eid][k])
            item[k]=combos[governing]['result'].member_results[eid][k]
            item[k+'_combo']=governing
        env[eid]=item
    return GravityResult(breakdown,combos,env)
